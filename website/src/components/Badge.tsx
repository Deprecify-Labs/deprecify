import type { ReactNode } from 'react';

export type BadgeTone = 'neutral' | 'accent' | 'ok' | 'soon' | 'soon-light' | 'overdue' | 'info';

interface BadgeProps {
  tone?: BadgeTone;
  dot?: boolean;
  children: ReactNode;
  className?: string;
}

const TONE_DOT_COLOURS: Record<BadgeTone, string> = {
  neutral: 'var(--muted)',
  accent: 'var(--accent)',
  ok: 'var(--ok)',
  soon: 'var(--soon)',
  'soon-light': 'color-mix(in srgb, var(--soon) 68%, var(--bg))',
  overdue: 'var(--overdue)',
  info: 'var(--info)',
};

const TONE_STYLES: Record<BadgeTone, string> = {
  neutral: 'border-[var(--line)] bg-[var(--surface-2)] text-[var(--muted)]',
  accent: 'border-[color-mix(in_srgb,var(--accent)_35%,var(--line))] bg-[color-mix(in_srgb,var(--accent)_10%,var(--surface))] text-[var(--accent)]',
  ok: 'border-[color-mix(in_srgb,var(--ok)_35%,var(--line))] bg-[color-mix(in_srgb,var(--ok)_10%,var(--surface))] text-[var(--ok)]',
  soon: 'border-[color-mix(in_srgb,var(--soon)_35%,var(--line))] bg-[color-mix(in_srgb,var(--soon)_10%,var(--surface))] text-[var(--soon)]',
  'soon-light': 'border-[color-mix(in_srgb,var(--soon)_25%,var(--line))] bg-[color-mix(in_srgb,var(--soon)_6%,var(--surface))] text-[var(--soon)]',
  overdue: 'border-[color-mix(in_srgb,var(--overdue)_35%,var(--line))] bg-[color-mix(in_srgb,var(--overdue)_10%,var(--surface))] text-[var(--overdue)]',
  info: 'border-[color-mix(in_srgb,var(--info)_35%,var(--line))] bg-[color-mix(in_srgb,var(--info)_10%,var(--surface))] text-[var(--info)]',
};

export function Badge({ tone = 'neutral', dot = false, children, className = '' }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-[13px] font-medium leading-none whitespace-nowrap ${TONE_STYLES[tone]} ${className}`}
    >
      {dot && (
        <span
          className="h-1.5 w-1.5 rounded-full shrink-0"
          style={{ backgroundColor: TONE_DOT_COLOURS[tone] }}
          aria-hidden="true"
        />
      )}
      {children}
    </span>
  );
}
