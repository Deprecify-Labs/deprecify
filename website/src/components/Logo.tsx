import { useId } from 'react';

/** The Sunset D: a D whose opening ends at a horizon, with the sun half set on it. */
export function LogoMark({ size = 24, decorative = false }: { size?: number; decorative?: boolean }) {
  const id = useId().replace(/:/g, '');
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 64 64"
      width={size}
      height={size}
      role={decorative ? undefined : 'img'}
      aria-label={decorative ? undefined : 'Deprecify'}
      aria-hidden={decorative ? 'true' : undefined}
      className="shrink-0"
    >
      <defs>
        <linearGradient id={`${id}t`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#4a76ff" />
          <stop offset=".55" stopColor="#2b59ff" />
          <stop offset="1" stopColor="#1d44dc" />
        </linearGradient>
        <clipPath id={`${id}k`}>
          <path d="M24.5 21h4.5a11 11 0 0 1 10.247 15H24.5z" />
        </clipPath>
      </defs>
      <rect width="64" height="64" rx="14.5" fill={`url(#${id}t)`} />
      <path
        d="M14 10h15a22 22 0 0 1 0 44H14z M24.5 21h4.5a11 11 0 0 1 10.247 15H24.5z"
        fill="#fff"
        fillRule="evenodd"
      />
      <circle clipPath={`url(#${id}k)`} cx="32" cy="36" r="6.8" fill="#ff8a45" />
    </svg>
  );
}

export function Logo({ className = '' }: { className?: string }) {
  return (
    <span className={`inline-flex items-center gap-2 select-none whitespace-nowrap shrink-0 ${className}`}>
      <LogoMark size={24} decorative />
      <span
        className="font-[family-name:var(--font-display)] text-[21px] leading-none tracking-[-0.02em] text-[var(--text)]"
        style={{ fontWeight: 650 }}
      >
        Deprecify
      </span>
    </span>
  );
}
