import { useState, useRef, useEffect } from 'react';
import { Check, Copy } from 'lucide-react';
import { stripPrompt } from '../utils/terminalHighlight';

interface CopyCommandProps {
  command: string;
  compact?: boolean;
  className?: string;
}

export function CopyCommand({ command, compact = false, className = '' }: CopyCommandProps) {
  const [copied, setCopied] = useState(false);
  const timerRef = useRef<number | null>(null);
  const cleanCommand = stripPrompt(command);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
      }
    };
  }, []);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(cleanCommand);
    } catch {
      const textarea = document.createElement('textarea');
      textarea.value = cleanCommand;
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand('copy');
      document.body.removeChild(textarea);
    }

    setCopied(true);
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
    }
    timerRef.current = window.setTimeout(() => {
      setCopied(false);
    }, 2000);
  };

  return (
    <div
      className={`flex items-center justify-between gap-3 rounded-full border border-[var(--line)] bg-white text-[var(--code-text)] shadow-[var(--lift)] ${
        compact ? 'px-3.5 py-2' : 'px-4 py-2.5'
      } ${className}`}
    >
      <div className="flex min-w-0 flex-1 items-center gap-2 overflow-x-auto py-0.5">
        <span className="select-none font-mono-code text-[var(--term-muted)]" aria-hidden="true">
          $
        </span>
        <code className={`whitespace-nowrap font-mono ${compact ? 'text-[11.5px]' : 'text-[13.5px] sm:text-[14.5px]'}`}>
          {cleanCommand}
        </code>
      </div>

      <button
        type="button"
        onClick={handleCopy}
        aria-label={copied ? 'Copied command to clipboard' : `Copy command: ${cleanCommand}`}
        className="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-[var(--term-line)] bg-[var(--term-bar)] px-2.5 py-1.5 text-[12px] font-medium text-[var(--code-text)] transition-colors hover:border-[var(--accent)] hover:text-[var(--accent)] cursor-pointer"
      >
        {copied ? (
          <>
            <Check className="h-3.5 w-3.5 text-[var(--term-ok)]" aria-hidden="true" />
            <span className="text-[var(--term-ok)]">Copied</span>
          </>
        ) : (
          <>
            <Copy className="h-3.5 w-3.5 text-[var(--term-muted)]" aria-hidden="true" />
            <span className="sr-only">Copy</span>
          </>
        )}
      </button>
      <span className="sr-only" aria-live="polite">
        {copied ? 'Copied' : ''}
      </span>
    </div>
  );
}
