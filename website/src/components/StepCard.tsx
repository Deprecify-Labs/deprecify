import { Reveal } from './Reveal';

interface StepCardProps {
  number: string;
  title: string;
  description: string;
  code?: string;
  delay?: number;
}

export function StepCard({ number, title, description, code, delay = 0 }: StepCardProps) {
  return (
    <Reveal delay={delay} className="h-full">
      <div className="surface-card surface-card-hover flex h-full flex-col p-6">
        <div className="mb-4 flex items-center justify-between gap-2">
          <span className="inline-flex h-7 w-7 items-center justify-center !h-10 !w-10 icon-tile icon-blue icon-tile-sm !inline-grid text-[17px] font-semibold tabular-nums">
            {number}
          </span>
          {code && <code className="inline-code text-[12px]">{code}</code>}
        </div>
        <h3 className="type-h3 text-[var(--text)]">{title}</h3>
        <p className="mt-2.5 text-[15px] leading-[1.6] text-[var(--muted)]">{description}</p>
      </div>
    </Reveal>
  );
}
