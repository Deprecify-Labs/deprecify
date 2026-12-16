import { Sun, Moon, Monitor } from 'lucide-react';
import { useTheme } from '../hooks/useTheme';
import { themeLabel } from '../utils/theme';

export function ThemeToggle() {
  const { preference, cycleTheme } = useTheme();
  const label = themeLabel(preference);

  return (
    <span className="group relative inline-flex">
      <button
        type="button"
        onClick={cycleTheme}
        aria-label={label}
        title={label}
        className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] text-[var(--muted)] transition-colors hover:bg-[var(--surface-2)] hover:text-[var(--text)] cursor-pointer"
      >
        {preference === 'light' && <Sun className="h-[18px] w-[18px]" aria-hidden="true" />}
        {preference === 'dark' && <Moon className="h-[18px] w-[18px]" aria-hidden="true" />}
        {preference === 'system' && <Monitor className="h-[18px] w-[18px]" aria-hidden="true" />}
      </button>
      <span
        role="tooltip"
        className="pointer-events-none absolute top-full left-1/2 z-40 mt-2 -translate-x-1/2 whitespace-nowrap rounded-lg border border-[var(--line)] bg-[var(--surface)] px-2.5 py-1.5 text-[12px] font-medium text-[var(--text)] opacity-0 shadow-md transition-opacity duration-150 group-hover:opacity-100"
      >
        {preference === 'light' ? 'Light' : preference === 'dark' ? 'Dark' : 'System'}
      </span>
    </span>
  );
}
