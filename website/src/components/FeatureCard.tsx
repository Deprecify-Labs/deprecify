import type { ReactNode } from 'react';
import { Reveal } from './Reveal';

interface FeatureCardProps {
  icon?: ReactNode;
  title: string;
  description: ReactNode;
  delay?: number;
  className?: string;
}

export function FeatureCard({
  icon,
  title,
  description,
  delay = 0,
  className = '',
}: FeatureCardProps) {
  return (
    <Reveal delay={delay} className="h-full">
      <div className={`surface-card surface-card-hover flex h-full flex-col p-6 ${className}`}>
        {icon && (
          <div className="mb-4 inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
            {icon}
          </div>
        )}
        <h3 className="type-h3 text-[var(--text)]">{title}</h3>
        <div className="mt-2.5 text-[15px] leading-[1.6] text-[var(--muted)]">{description}</div>
      </div>
    </Reveal>
  );
}
