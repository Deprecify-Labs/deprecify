import { useEffect, useImperativeHandle, useRef, useState, type Ref } from 'react';
import { useReducedMotion } from 'motion/react';
import type { HoverInfo, Tower } from '../three/tower';

export interface TowerHandle {
  fixNext: () => void;
  reset: () => void;
  setProgress: (progress: number) => void;
}

interface TowerCanvasProps {
  mode: 'hero' | 'story';
  label: string;
  ref?: Ref<TowerHandle>;
  onHover?: (info: HoverInfo | null) => void;
  onCount?: (waiting: number) => void;
  className?: string;
}

/** The 3D tower. three.js loads on its own, after the page; a still picture stands in until then. */
export function TowerCanvas({ mode, label, ref, onHover, onCount, className = '' }: TowerCanvasProps) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const tower = useRef<Tower | null>(null);
  const progress = useRef(0);
  const callbacks = useRef({ onHover, onCount });
  callbacks.current = { onHover, onCount };
  const still = Boolean(useReducedMotion());
  const [ready, setReady] = useState(false);

  useImperativeHandle(ref, () => ({
    fixNext: () => tower.current?.fixNext(),
    reset: () => tower.current?.reset(),
    setProgress: (value) => {
      progress.current = value;
      tower.current?.setProgress(value);
    },
  }), []);

  useEffect(() => {
    let left = false;
    import('../three/tower')
      .then(({ Tower: Scene }) => {
        if (left || !canvas.current) return;
        tower.current = new Scene(canvas.current, {
          mode,
          still,
          onHover: (info) => callbacks.current.onHover?.(info),
          onCount: (waiting) => callbacks.current.onCount?.(waiting),
        });
        tower.current.setProgress(progress.current);
        setReady(true);
      })
      .catch(() => {
        // No WebGL here: the still picture stays.
      });
    return () => {
      left = true;
      tower.current?.dispose();
      tower.current = null;
      setReady(false);
    };
  }, [mode, still]);

  return (
    <div className={`relative ${className}`}>
      <img
        src="/tower.webp"
        alt=""
        aria-hidden="true"
        className={`tower-still ${ready ? 'opacity-0' : 'opacity-100'}`}
      />
      <canvas
        ref={canvas}
        role="img"
        aria-label={label}
        className={`tower-view absolute inset-0 h-full w-full touch-pan-y transition-opacity duration-500 ${ready ? 'opacity-100' : 'opacity-0'} ${mode === 'hero' ? 'cursor-grab active:cursor-grabbing' : 'pointer-events-none'}`}
      />
    </div>
  );
}
