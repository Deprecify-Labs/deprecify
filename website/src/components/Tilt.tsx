import { useRef, type PointerEvent, type ReactNode } from 'react';
import { useReducedMotion } from 'motion/react';

interface TiltProps {
  children: ReactNode;
  /** The most it leans, in degrees. */
  lean?: number;
  className?: string;
}

/** A card that leans towards the pointer. Children with the class `pop` stand out from it. */
export function Tilt({ children, lean = 6, className = '' }: TiltProps) {
  const card = useRef<HTMLDivElement>(null);
  const still = useReducedMotion();

  const onMove = (event: PointerEvent) => {
    if (still || event.pointerType !== 'mouse' || !card.current) return;
    const box = card.current.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    card.current.style.transform = `rotateX(${-y * lean}deg) rotateY(${x * lean}deg)`;
  };
  const onLeave = () => {
    if (card.current) card.current.style.transform = '';
  };

  return (
    <div className="h-full [perspective:1100px]" onPointerMove={onMove} onPointerLeave={onLeave}>
      <div ref={card} className={`tilt h-full ${className}`}>
        {children}
      </div>
    </div>
  );
}
