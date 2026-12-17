export function LogoMark({ size = 24, decorative = false }: { size?: number; decorative?: boolean }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 32 32"
      width={size}
      height={size}
      role={decorative ? undefined : 'img'}
      aria-label={decorative ? undefined : 'Deprecify'}
      aria-hidden={decorative ? 'true' : undefined}
      className="shrink-0"
    >
      <rect width="32" height="32" rx="7" fill="#2b59ff" />
      <path
        d="M9 16a7 7 0 0 1 12.2-4.7M23 16a7 7 0 0 1-12.2 4.7"
        fill="none"
        stroke="#fff"
        strokeWidth="2.6"
        strokeLinecap="round"
      />
      <path
        d="M21.6 7.6v4.2h-4.2M10.4 24.4v-4.2h4.2"
        fill="none"
        stroke="#fff"
        strokeWidth="2.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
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
