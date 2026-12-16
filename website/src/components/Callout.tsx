import type { ReactNode } from 'react';
import { Info } from 'lucide-react';

interface CalloutProps {
  tone?: 'info' | 'neutral';
  children: ReactNode;
  action?: ReactNode;
  className?: string;
}

export function Callout({ tone = 'info', children, action, className = '' }: CalloutProps) {
  const toneClasses =
    tone === 'info'
      ? 'border-[color-mix(in_srgb,var(--info)_35%,var(--line))] bg-[color-mix(in_srgb,var(--info)_7%,var(--surface))]'
      : 'border-[var(--line)] bg-[var(--surface-2)]';

  return (
    <div
      className={`rounded-[12px] border p-5 sm:p-6 ${toneClasses} ${className}`}
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3.5 text-[15px] leading-[1.6] text-[var(--text)]">
          <Info
            className="mt-0.5 h-5 w-5 shrink-0 text-[var(--info)]"
            aria-hidden="true"
          />
          <div>{children}</div>
        </div>
        {action && <div className="shrink-0">{action}</div>}
      </div>
    </div>
  );
}
