/**
 * A tower of API calls. Expired blocks are drawn out, turned into their replacement and put
 * back, and the tower stays up: what Deprecify does to a codebase, as one object.
 *
 * Every pose is a function of progress, so the hero can play it and the scroll story can
 * scrub it. Nothing here knows about React.
 */
import {
  CanvasTexture,
  Color,
  DirectionalLight,
  Group,
  HemisphereLight,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  NeutralToneMapping,
  PCFShadowMap,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  Raycaster,
  Scene,
  ShadowMaterial,
  SRGBColorSpace,
  Vector2,
  Vector3,
  WebGLRenderer,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { BACK_CALLS, FRONT_CALLS, statusOn, type BlockCall, type BlockStatus } from './blocks';

const LENGTH = 3;
const HEIGHT = 0.62;
const DEPTH = 0.95;
const LEVELS = FRONT_CALLS.length;
const TOP = LEVELS * HEIGHT;

const PAINT: Record<BlockStatus | 'unseen' | 'proved', string> = {
  unseen: '#eef2fa',
  ok: '#ffffff',
  overdue: '#f0323b',
  soon: '#ffa51f',
  fixed: '#1f4df5',
  proved: '#079463',
};
const PLAIN = ['#ffffff', '#e8effe', '#d3e0ff', '#f6f9ff'];
const FLOATERS = ['#ff8a5c', '#2b59ff', '#ffb02e', '#9dbbff', '#ff4b45', '#ffffff'];

export interface HoverInfo {
  call: BlockCall;
  status: BlockStatus;
  x: number;
  y: number;
}

export interface TowerOptions {
  mode: 'hero' | 'story';
  still: boolean;
  onHover?: (info: HoverInfo | null) => void;
  onCount?: (waiting: number) => void;
}

interface Block {
  group: Group;
  mesh: Mesh<RoundedBoxGeometry, MeshPhysicalMaterial>;
  label?: Mesh<PlaneGeometry, MeshBasicMaterial>;
  call?: BlockCall;
  status: BlockStatus;
  plain: Color;
  home: Vector3;
  out: Vector3;
  level: number;
  order: number;
  fix: number;
  fixing: boolean;
  lift: number;
  written: string;
}

const clamp = (n: number, low = 0, high = 1) => Math.min(high, Math.max(low, n));
const ease = (n: number) => (n < 0.5 ? 4 * n ** 3 : 1 - (-2 * n + 2) ** 3 / 2);
const span = (n: number, from: number, to: number) => ease(clamp((n - from) / (to - from)));

export class Tower {
  private renderer: WebGLRenderer;
  private scene = new Scene();
  private camera = new PerspectiveCamera(27, 1, 0.1, 60);
  private tower = new Group();
  private blocks: Block[] = [];
  private floaters: Mesh[] = [];
  private beam: Mesh<PlaneGeometry, MeshBasicMaterial>;
  private sun: DirectionalLight;
  private raycaster = new Raycaster();
  private pointer = new Vector2();
  private inside = false;
  private look = new Vector2();
  private turn = 0;
  private spin = 0;
  private drag: { x: number; turn: number; moved: boolean } | null = null;
  private hovered: Block | null = null;
  private progress = 0;
  private shown = 0;
  private frame = 0;
  private last = 0;
  private visible = false;
  private started = performance.now();
  private watchSize: ResizeObserver;
  private watchView: IntersectionObserver;
  private listeners = new AbortController();
  private tint = new Color();

  constructor(
    private canvas: HTMLCanvasElement,
    private options: TowerOptions,
  ) {
    this.renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.renderer.outputColorSpace = SRGBColorSpace;
    this.renderer.toneMapping = NeutralToneMapping;
    this.renderer.toneMappingExposure = 1.08;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;

    const pmrem = new PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.05).texture;
    this.scene.environmentIntensity = 0.7;
    pmrem.dispose();

    this.scene.add(new HemisphereLight('#f1f5ff', '#ffe0c8', 1.1));
    this.sun = new DirectionalLight('#fff4e8', 1.7);
    this.sun.position.set(-2.2, 11, 5.2);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    this.sun.shadow.radius = 7;
    this.sun.shadow.bias = -0.0006;
    Object.assign(this.sun.shadow.camera, { left: -6, right: 6, top: 7, bottom: -4, far: 26 });
    this.scene.add(this.sun);
    const fill = new DirectionalLight('#ffe9da', 0.95); // the side the sun doesn't reach
    fill.position.set(9, 4, 3);
    this.scene.add(fill);

    const ground = new Mesh(
      new PlaneGeometry(40, 40),
      new ShadowMaterial({ color: '#33406e', opacity: 0.2 }),
    );
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this.scene.add(ground);

    this.beam = new Mesh(
      new PlaneGeometry(5.2, 5.2),
      new MeshBasicMaterial({ map: beamTexture(), transparent: true, depthWrite: false }),
    );
    this.beam.rotation.x = -Math.PI / 2;
    this.beam.visible = false;
    this.tower.add(this.beam);

    this.build();
    this.scene.add(this.tower);
    if (options.mode === 'hero') this.addFloaters();

    this.listen();
    this.watchSize = new ResizeObserver(() => this.resize());
    this.watchSize.observe(canvas);
    this.watchView = new IntersectionObserver(([entry]) => {
      this.visible = entry.isIntersecting;
      if (this.visible) this.wake();
    });
    this.watchView.observe(canvas);
    this.resize();
    document.fonts?.load('600 40px "JetBrains Mono Variable"').then(() => {
      for (const block of this.blocks) block.written = '';
      this.wake();
    });
  }

  /** Where the scroll story is, from 0 to 5: scan, check, migrate, verify, pull request. */
  setProgress(progress: number) {
    this.progress = progress;
    this.wake();
  }

  /** Fix the next expired block, for the button and the keyboard. */
  fixNext() {
    const next = this.waiting().sort((a, b) => a.order - b.order)[0];
    if (next) this.fix(next);
  }

  reset() {
    for (const block of this.blocks) Object.assign(block, { fix: 0, fixing: false });
    this.count();
    this.wake();
  }

  dispose() {
    cancelAnimationFrame(this.frame);
    this.listeners.abort();
    this.watchSize.disconnect();
    this.watchView.disconnect();
    this.scene.environment?.dispose();
    this.scene.traverse((node) => {
      if (!(node instanceof Mesh)) return;
      node.geometry.dispose();
      const material = node.material as MeshBasicMaterial;
      material.map?.dispose();
      material.dispose();
    });
    this.renderer.dispose();
  }

  // ---- Building ------------------------------------------------------------------

  private build() {
    const shape = new RoundedBoxGeometry(LENGTH, HEIGHT - 0.03, DEPTH, 5, 0.1);
    const today = new Date();
    let order = 0;
    for (let level = 0; level < LEVELS; level += 1) {
      const turned = level % 2 === 1;
      for (let row = -1; row <= 1; row += 1) {
        const call = row === 1 ? FRONT_CALLS[level] : row === -1 ? BACK_CALLS[level] : undefined;
        const plain = new Color(PLAIN[(level * 2 + row + 1) % PLAIN.length]);
        const material = new MeshPhysicalMaterial({
          color: plain,
          roughness: 0.34,
          clearcoat: 0.55,
          clearcoatRoughness: 0.3,
        });
        const mesh = new Mesh(shape, material);
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        const group = new Group();
        group.add(mesh);
        const outward = row === 0 ? 1 : row;
        const home = turned
          ? new Vector3(row, (level + 0.5) * HEIGHT, 0)
          : new Vector3(0, (level + 0.5) * HEIGHT, row);
        group.position.copy(home);
        group.rotation.y = turned ? Math.PI / 2 : 0;
        const status = call ? statusOn(call, today) : 'ok';
        const block: Block = {
          group, mesh, call, status, plain, home, level,
          out: turned ? new Vector3(outward * 1.6, 0, 0) : new Vector3(0, 0, outward * 1.6),
          order: status === 'ok' ? -1 : row === 1 ? order++ : 10 + order++,
          fix: 0, fixing: false, lift: 0, written: '',
        };
        if (call) {
          const label = new Mesh(
            new PlaneGeometry(LENGTH - 0.24, HEIGHT - 0.16),
            new MeshBasicMaterial({ transparent: true, toneMapped: false }),
          );
          label.position.z = row * (DEPTH / 2 + 0.004);
          if (row === -1) label.rotation.y = Math.PI;
          mesh.add(label);
          block.label = label;
        }
        mesh.userData.block = block;
        this.blocks.push(block);
        this.tower.add(group);
      }
    }
    this.count();
  }

  private addFloaters() {
    const spots: [number, number, number, number][] = [
      [-2.6, 4.7, 1.9, 0.32], [1.9, 4.9, -2.6, 0.25], [-3.1, 1.1, 1.6, 0.2],
      [1.4, 2.9, -3.3, 0.3], [-3.3, 2.9, 0.5, 0.15], [0.5, 5.3, 0.4, 0.14],
    ];
    spots.forEach(([x, y, z, size], i) => {
      const mesh = new Mesh(
        new RoundedBoxGeometry(size * 2, size * 2, size * 2, 4, size * 0.4),
        new MeshPhysicalMaterial({ color: FLOATERS[i], roughness: 0.25, clearcoat: 0.8 }),
      );
      mesh.position.set(x, y, z);
      mesh.userData.y = y;
      mesh.castShadow = true;
      this.floaters.push(mesh);
      this.scene.add(mesh);
    });
  }

  // ---- Interaction ---------------------------------------------------------------

  private listen() {
    const { signal } = this.listeners;
    const { canvas } = this;
    if (this.options.mode === 'story') return;
    canvas.addEventListener('pointermove', (event) => {
      const box = canvas.getBoundingClientRect();
      this.pointer.set(
        ((event.clientX - box.left) / box.width) * 2 - 1,
        -((event.clientY - box.top) / box.height) * 2 + 1,
      );
      this.inside = event.pointerType === 'mouse';
      if (this.drag) {
        const moved = event.clientX - this.drag.x;
        if (Math.abs(moved) > 5) this.drag.moved = true;
        this.turn = this.drag.turn + moved * 0.008;
      }
      this.hover();
      this.wake();
    }, { signal });
    canvas.addEventListener('pointerdown', (event) => {
      this.drag = { x: event.clientX, turn: this.turn, moved: false };
      if (event.pointerType === 'mouse') canvas.setPointerCapture(event.pointerId);
    }, { signal });
    canvas.addEventListener('pointerup', (event) => {
      const click = this.drag && !this.drag.moved;
      this.drag = null;
      if (!click) return;
      const box = canvas.getBoundingClientRect();
      this.pointer.set(
        ((event.clientX - box.left) / box.width) * 2 - 1,
        -((event.clientY - box.top) / box.height) * 2 + 1,
      );
      const block = this.pick();
      if (block && block.status !== 'ok') this.fix(block);
    }, { signal });
    canvas.addEventListener('pointercancel', () => { this.drag = null; }, { signal });
    canvas.addEventListener('pointerleave', () => {
      this.inside = false;
      this.pointer.set(0, 0);
      this.setHovered(null);
      this.wake();
    }, { signal });
  }

  private pick(): Block | null {
    this.raycaster.setFromCamera(this.pointer, this.camera);
    const [hit] = this.raycaster.intersectObjects(this.blocks.map((b) => b.mesh), false);
    return (hit?.object.userData.block as Block) ?? null;
  }

  private hover() {
    if (!this.inside || this.drag?.moved) return this.setHovered(null);
    const block = this.pick();
    this.setHovered(block?.call ? block : null);
  }

  private setHovered(block: Block | null) {
    this.hovered = block;
    this.canvas.style.cursor = block && this.canFix(block) ? 'pointer' : 'grab';
    if (!block?.call) return this.options.onHover?.(null);
    const at = block.group.getWorldPosition(new Vector3()).project(this.camera);
    this.options.onHover?.({
      call: block.call,
      status: block.fix > 0.5 ? 'fixed' : block.status,
      x: (at.x * 0.5 + 0.5) * this.canvas.clientWidth,
      y: (-at.y * 0.5 + 0.5) * this.canvas.clientHeight,
    });
  }

  private canFix = (block: Block) => block.status !== 'ok' && !block.fixing && block.fix === 0;
  private waiting = () => this.blocks.filter(this.canFix);
  private count = () => this.options.onCount?.(this.waiting().length);

  private fix(block: Block) {
    if (!this.canFix(block)) return;
    block.fixing = true;
    if (this.options.still) block.fix = 1;
    this.count();
    this.setHovered(null);
    this.wake();
  }

  // ---- Drawing -------------------------------------------------------------------

  private resize() {
    const { clientWidth: width, clientHeight: height } = this.canvas;
    if (!width || !height) return;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(width, height, false);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.wake();
  }

  private wake() {
    if (!this.frame) this.frame = requestAnimationFrame(this.tick);
  }

  private tick = (now: number) => {
    this.frame = 0;
    const step = Math.min((now - this.last) / 1000, 0.05);
    this.last = now;
    const moving = this.update(step, (now - this.started) / 1000);
    this.renderer.render(this.scene, this.camera);
    if (this.visible && (moving || !this.options.still)) this.wake();
  };

  private update(step: number, time: number): boolean {
    const { still, mode } = this.options;
    const soft = still ? 1 : 1 - Math.exp(-step * 7);
    this.look.lerp(this.pointer, soft * 0.6);
    this.shown += (this.progress - this.shown) * (still ? 1 : 1 - Math.exp(-step * 9));
    let moving = Math.abs(this.progress - this.shown) > 0.001;

    for (const block of this.blocks) {
      if (block.fixing) {
        block.fix = Math.min(1, block.fix + step / 1.9);
        if (block.fix === 1) block.fixing = false;
        moving = true;
      }
      this.pose(block, soft, time);
    }

    const story = mode === 'story';
    const p = this.shown;
    this.beam.visible = story && p > 0.02 && p < 1.02;
    this.beam.position.y = clamp(p / 0.92) * (TOP + 0.35) - 0.1;
    const shake = story ? Math.sin(clamp((p - 3.05) / 0.85) * Math.PI) : 0;
    this.tower.rotation.z = still ? 0 : Math.sin(time * 17) * 0.016 * shake;
    this.tower.rotation.x = still ? 0 : Math.cos(time * 13) * 0.012 * shake;

    this.spin += (this.turn - this.spin) * soft;
    const sway = still ? 0 : Math.sin(time * 0.35) * 0.05;
    this.tower.rotation.y = story ? (p - 2.5) * 0.13 + sway * 0.5 : this.spin + sway;

    for (const [i, cube] of this.floaters.entries()) {
      const t = still ? i : time * (0.5 + i * 0.07) + i;
      cube.position.y = cube.userData.y + Math.sin(t) * 0.16;
      cube.rotation.set(t * 0.3, t * 0.4, i);
    }

    const far = this.camera.aspect < 0.8 ? 18 : 15.6;
    const angle = Math.PI / 4 + this.look.x * 0.1;
    this.camera.position.set(
      Math.sin(angle) * far,
      6.4 - this.look.y * 0.9,
      Math.cos(angle) * far,
    );
    this.camera.lookAt(0, TOP / 2 + (story ? 0.05 : 0.2), 0);
    return moving;
  }

  /** Put a block where it belongs, in the colour and with the words it should have now. */
  private pose(block: Block, soft: number, time: number) {
    const story = this.options.mode === 'story';
    const p = this.shown;
    const late = block.status !== 'ok';
    const turn = story ? (late ? clamp((p - 2.02 - (block.order % 10) * 0.09) / 0.55) : 0) : block.fix;
    const outward = span(turn, 0, 0.34) - span(turn, 0.66, 1);
    const flip = span(turn, 0.3, 0.7);

    const lifted = !story && block === this.hovered && this.canFix(block) ? 0.22 : 0;
    block.lift += (lifted - block.lift) * soft;
    block.group.position.copy(block.home).addScaledVector(block.out, outward + block.lift);
    block.mesh.rotation.x = flip * Math.PI * 2;

    let paint = late ? PAINT[block.status] : null;
    let seen = 1;
    if (story) {
      seen = clamp((p / 0.92) * (TOP + 0.35) - 0.1 - block.level * HEIGHT, 0, 0.4) / 0.4;
      const marked = clamp((p - 1.05 - (LEVELS - block.level) * 0.06) / 0.25);
      if (marked < 0.5) paint = null;
    }
    if (flip > 0.5) paint = PAINT.fixed;
    if (story && late && p > 3.25 + block.level * 0.07 && p < 4.35) paint = PAINT.proved;

    this.tint.set(paint ?? block.plain);
    if (seen < 1 && !paint) this.tint.lerp(new Color(PAINT.unseen), 1 - seen);
    block.mesh.material.color.lerp(this.tint, flip > 0.4 && flip < 0.6 ? 1 : soft); // no purple between red and blue
    const glow = !story && late && flip < 0.5 && !this.options.still ? (Math.sin(time * 2.4 + block.level) + 1) * 0.09 : 0;
    block.mesh.material.emissive.set(paint ?? '#000000');
    block.mesh.material.emissiveIntensity = paint ? 0.03 + glow : 0;

    if (block.label && block.call) {
      const text = flip > 0.5 && block.call.fix ? block.call.fix.code : block.call.code;
      const ink = paint === PAINT.soon ? '#3a2200' : paint ? '#ffffff' : '#1b2a55';
      this.write(block, text, ink);
      block.label.material.opacity = story ? seen : 1;
    }
  }

  private write(block: Block, text: string, ink: string) {
    const key = `${text}|${ink}`;
    if (block.written === key || !block.label) return;
    block.written = key;
    const { material } = block.label;
    material.map?.dispose();
    material.map = labelTexture(text, ink);
    material.needsUpdate = true;
  }
}

function labelTexture(text: string, ink: string): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 170;
  const pen = canvas.getContext('2d')!;
  let size = 62;
  const face = (px: number) => `600 ${px}px "JetBrains Mono Variable", ui-monospace, monospace`;
  pen.font = face(size);
  while (pen.measureText(text).width > 950 && size > 30) pen.font = face((size -= 2));
  pen.fillStyle = ink;
  pen.textAlign = 'center';
  pen.textBaseline = 'middle';
  pen.fillText(text, 512, 90);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

function beamTexture(): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const pen = canvas.getContext('2d')!;
  const fill = pen.createRadialGradient(128, 128, 20, 128, 128, 128);
  fill.addColorStop(0, 'rgba(43, 89, 255, 0.34)');
  fill.addColorStop(0.72, 'rgba(43, 89, 255, 0.2)');
  fill.addColorStop(1, 'rgba(43, 89, 255, 0)');
  pen.fillStyle = fill;
  pen.fillRect(0, 0, 256, 256);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}
