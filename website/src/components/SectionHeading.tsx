import type { ReactNode } from 'react';
import { Reveal } from './Reveal';

interface SectionHeadingProps {
  eyebrow?: ReactNode;
  title: ReactNode;
  subtext?: ReactNode;
  align?: 'left' | 'center';
  className?: string;
}

export function SectionHeading({
  eyebrow,
  title,
  subtext,
  align = 'left',
  className = '',
}: SectionHeadingProps) {
  const alignClasses = align === 'center' ? 'text-center mx-auto max-w-2xl' : 'max-w-2xl';

  return (
    <Reveal className={`${alignClasses} ${className}`}>
      {eyebrow && <div className="mb-3">{eyebrow}</div>}
      <h2 className="type-h2 text-[var(--text)]">{title}</h2>
      {subtext && (
        <p className="mt-4 text-[17px] leading-[1.6] text-[var(--muted)]">{subtext}</p>
      )}
    </Reveal>
  );
}
