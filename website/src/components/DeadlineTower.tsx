import { useRef, type PointerEvent } from 'react';
import '../styles/tower-blocks.css';

export interface TowerBlock {
  name: string;
  when: string;
  bucket: string;
  title: string;
  href?: string;
}

const CLASS: Record<string, string> = {
  overdue: 'overdue',
  'within 30 days': 'd30',
  'within 90 days': 'd90',
  later: 'later',
};

/** A project's deadlines as a stack of blocks, the most urgent on top, as in the dashboard. */
export function DeadlineTower({ blocks, label }: { blocks: TowerBlock[]; label: string }) {
  const tower = useRef<HTMLDivElement>(null);
  const tilt = (event: PointerEvent<HTMLDivElement>) => {
    if (event.pointerType !== 'mouse' || !tower.current) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const box = event.currentTarget.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    tower.current.style.transform = `rotateX(${-22 + y * 14}deg) rotateY(${-32 + x * 34}deg)`;
  };
  const rest = () => {
    if (tower.current) tower.current.style.transform = '';
  };
  return (
    <div className="tb-stage" onPointerMove={tilt} onPointerLeave={rest} role="img" aria-label={label}>
      <div className="tb-tower" ref={tower}>
        {blocks.map((block, i) => {
          const y = (i - (blocks.length - 1) / 2) * 45;
          const turn = i % 2 ? 3 : -3;
          return (
            <div
              key={`${block.name}-${i}`}
              className={`tb-block ${CLASS[block.bucket] ?? ''}`}
              style={{
                transform: `translate3d(0, ${y}px, 0) rotateY(${turn}deg)`,
                animationDelay: `${(blocks.length - i) * 70}ms`,
              }}
              title={block.title}
              aria-hidden="true"
            >
              <i className="tb-front">
                {block.name}
                <small>{block.when}</small>
              </i>
              <i className="tb-side" />
              <i className="tb-top" />
            </div>
          );
        })}
      </div>
    </div>
  );
}
