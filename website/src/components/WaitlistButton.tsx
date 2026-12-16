import { WAITLIST_URL } from '../config';
import { Button, type ButtonSize, type ButtonVariant } from './Button';

interface WaitlistButtonProps {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
  label?: string;
  className?: string;
}

const DISABLED_TOOLTIP =
  'The waitlist for hosted plans opens soon. Star the repository to hear first.';

export function WaitlistButton({
  variant = 'secondary',
  size = 'md',
  fullWidth = false,
  label = 'Join the waitlist',
  className = '',
}: WaitlistButtonProps) {
  if (WAITLIST_URL) {
    return (
      <Button
        href={WAITLIST_URL}
        variant={variant}
        size={size}
        fullWidth={fullWidth}
        className={className}
      >
        {label}
      </Button>
    );
  }

  return (
    <span className={`group relative inline-flex ${fullWidth ? 'w-full' : ''}`}>
      <Button
        variant={variant}
        size={size}
        fullWidth={fullWidth}
        disabled
        tooltip={DISABLED_TOOLTIP}
        aria-label={`Waitlist opens soon. ${DISABLED_TOOLTIP}`}
        className={className}
      >
        Waitlist opens soon
      </Button>
      <span
        role="tooltip"
        className="pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 w-64 -translate-x-1/2 rounded-lg border border-[var(--line)] bg-[var(--surface)] px-3 py-2 text-center text-[12px] leading-snug text-[var(--text)] opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100"
      >
        {DISABLED_TOOLTIP}
      </span>
    </span>
  );
}
