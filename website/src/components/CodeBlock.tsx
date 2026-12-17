import { useState, useRef, useEffect } from 'react';
import { Check, Copy } from 'lucide-react';

interface CodeBlockProps {
  code: string;
  language?: string;
  className?: string;
}

export function CodeBlock({ code, language = 'bash', className = '' }: CodeBlockProps) {
  const [copied, setCopied] = useState(false);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
      }
    };
  }, []);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
    } catch {
      const textarea = document.createElement('textarea');
      textarea.value = code;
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
    timerRef.current = window.setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={`overflow-hidden rounded-[18px] border border-[var(--term-line)] bg-[var(--code-bg)] text-[var(--code-text)] ${className}`}
    >
      <div className="flex items-center justify-between border-b border-[var(--term-line)] bg-[var(--term-bar)] px-3.5 py-2">
        <span className="font-mono text-[12px] text-[var(--term-muted)]">{language}</span>
        <button
          type="button"
          onClick={handleCopy}
          aria-label={copied ? 'Copied code block' : `Copy ${language} snippet`}
          className="inline-flex items-center gap-1.5 rounded-md px-2 py-1 text-[12px] font-medium text-[var(--term-muted)] transition-colors hover:bg-white hover:text-[var(--text)] cursor-pointer"
        >
          {copied ? (
            <>
              <Check className="h-3.5 w-3.5 text-[var(--term-ok)]" aria-hidden="true" />
              <span className="text-[var(--term-ok)]">Copied</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copy</span>
            </>
          )}
        </button>
      </div>
      <div className="overflow-x-auto p-4 font-mono-code leading-[1.6]">
        <pre className="m-0 whitespace-pre">
          <code>{code}</code>
        </pre>
      </div>
      <span className="sr-only" aria-live="polite">
        {copied ? 'Copied' : ''}
      </span>
    </div>
  );
}
