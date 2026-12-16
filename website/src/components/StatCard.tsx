import { Reveal } from './Reveal';

interface StatCardProps {
  value: string;
  description: string;
  delay?: number;
}

export function StatCard({ value, description, delay = 0 }: StatCardProps) {
  return (
    <Reveal delay={delay} className="h-full">
      <div className="surface-card surface-card-hover flex h-full flex-col p-6">
        <div
          className="text-[28px] sm:text-[32px] leading-tight tracking-[-0.02em] text-[var(--text)] tabular-nums"
          style={{ fontWeight: 650 }}
        >
          {value}
        </div>
        <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">{description}</p>
      </div>
    </Reveal>
  );
}
