import { useState, useEffect, useRef } from 'react';
import { motion, useReducedMotion } from 'motion/react';
import { classifyTerminalLine, type TerminalLineKind } from '../utils/terminalHighlight';
import type { TerminalTabItem } from '../content/home';

interface TerminalProps {
  title: string;
  lines?: string[];
  tabs?: TerminalTabItem[];
  autoAdvanceMs?: number;
  compact?: boolean;
  className?: string;
}

function lineColor(kind: TerminalLineKind): string {
  switch (kind) {
    case 'overdue':
    case 'diff-remove':
      return 'var(--term-overdue)';
    case 'soon':
      return 'var(--term-soon)';
    case 'ok':
    case 'diff-add':
      return 'var(--term-ok)';
    case 'diff-header':
      return 'var(--term-info)';
    case 'comment':
      return 'var(--term-muted)';
    case 'command':
      return '#ffffff';
    default:
      return 'var(--code-text)';
  }
}

export function Terminal({
  title,
  lines,
  tabs,
  autoAdvanceMs,
  compact = false,
  className = '',
}: TerminalProps) {
  const prefersReducedMotion = useReducedMotion();
  const [activeIndex, setActiveIndex] = useState(0);
  const [autoAdvanceActive, setAutoAdvanceActive] = useState(Boolean(autoAdvanceMs && tabs && tabs.length > 1));

  const currentLines = tabs ? tabs[activeIndex]?.lines ?? [] : lines ?? [];
  const firstLine = currentLines[0] ?? '';
  const outputLines = currentLines.slice(1);

  const [typedCount, setTypedCount] = useState(prefersReducedMotion ? firstLine.length : 0);
  const tabRefs = useRef<(HTMLButtonElement | null)[]>([]);

  // Typing animation for first command line only
  useEffect(() => {
    if (prefersReducedMotion) {
      setTypedCount(firstLine.length);
      return;
    }

    setTypedCount(0);
    let idx = 0;
    const interval = window.setInterval(() => {
      idx += 2;
      if (idx >= firstLine.length) {
        setTypedCount(firstLine.length);
        window.clearInterval(interval);
      } else {
        setTypedCount(idx);
      }
    }, 18);

    return () => window.clearInterval(interval);
  }, [firstLine, activeIndex, prefersReducedMotion]);

  // Auto-advance tabs every autoAdvanceMs until user clicks a tab
  useEffect(() => {
    if (!autoAdvanceActive || !autoAdvanceMs || !tabs || tabs.length <= 1) return;
    const timer = window.setInterval(() => {
      setActiveIndex((prev) => (prev + 1) % tabs.length);
    }, autoAdvanceMs);
    return () => window.clearInterval(timer);
  }, [autoAdvanceActive, autoAdvanceMs, tabs]);

  const handleTabSelect = (index: number) => {
    setAutoAdvanceActive(false);
    setActiveIndex(index);
  };

  const handleTabKeyDown = (e: React.KeyboardEvent, index: number) => {
    if (!tabs) return;
    if (e.key === 'ArrowRight') {
      e.preventDefault();
      const next = (index + 1) % tabs.length;
      handleTabSelect(next);
      tabRefs.current[next]?.focus();
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      const prev = (index - 1 + tabs.length) % tabs.length;
      handleTabSelect(prev);
      tabRefs.current[prev]?.focus();
    } else if (e.key === 'Home') {
      e.preventDefault();
      handleTabSelect(0);
      tabRefs.current[0]?.focus();
    } else if (e.key === 'End') {
      e.preventDefault();
      const last = tabs.length - 1;
      handleTabSelect(last);
      tabRefs.current[last]?.focus();
    }
  };

  const renderCommandText = (text: string) => {
    if (text.startsWith('$ ')) {
      return (
        <>
          <span className="select-none text-[var(--term-muted)]">$ </span>
          <span>{text.slice(2)}</span>
        </>
      );
    }
    return text;
  };

  const activeTabId = tabs ? tabs[activeIndex]?.id : undefined;
  const typingDone = typedCount >= firstLine.length;

  return (
    <div
      className={`overflow-hidden rounded-[12px] border border-[var(--term-line)] bg-[var(--code-bg)] text-[var(--code-text)] shadow-sm dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.04)] ${className}`}
    >
      {/* Window chrome top bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--term-line)] bg-[var(--term-bar)] px-4 py-2.5">
        <div className="flex items-center gap-3 min-w-0">
          <div className="flex items-center gap-1.5" aria-hidden="true">
            <span className="h-2.5 w-2.5 rounded-full bg-[#363b47]" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#363b47]" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#363b47]" />
          </div>
          <span className="truncate font-mono text-[12px] text-[var(--term-muted)]">{title}</span>
        </div>

        {tabs && tabs.length > 0 && (
          <div role="tablist" aria-label="Terminal command examples" className="flex items-center gap-1">
            {tabs.map((tab, idx) => {
              const selected = idx === activeIndex;
              return (
                <button
                  key={tab.id}
                  ref={(el) => {
                    tabRefs.current[idx] = el;
                  }}
                  type="button"
                  role="tab"
                  id={`terminal-tab-${tab.id}`}
                  aria-selected={selected}
                  aria-controls={`terminal-panel-${tab.id}`}
                  tabIndex={selected ? 0 : -1}
                  onClick={() => handleTabSelect(idx)}
                  onKeyDown={(e) => handleTabKeyDown(e, idx)}
                  className={`rounded-md px-2.5 py-1 font-mono text-[12px] transition-colors cursor-pointer whitespace-nowrap ${
                    selected
                      ? 'bg-[#252a36] text-white'
                      : 'text-[var(--term-muted)] hover:text-[var(--code-text)]'
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>
        )}
      </div>

      {/* Scrollable terminal body */}
      <div
        role={tabs ? 'tabpanel' : undefined}
        id={activeTabId ? `terminal-panel-${activeTabId}` : undefined}
        aria-labelledby={activeTabId ? `terminal-tab-${activeTabId}` : undefined}
        className={`overflow-x-auto leading-[1.6] ${
          compact
            ? 'p-4 font-mono text-[12px] sm:text-[12.5px]'
            : 'p-4 sm:p-5 font-mono-code'
        }`}
      >
        <pre className="m-0 whitespace-pre">
          <code>
            {/* Command line */}
            <span
              className="block font-medium"
              style={{ color: lineColor(classifyTerminalLine(firstLine, 0)) }}
            >
              {renderCommandText(firstLine.slice(0, typedCount))}
              {!typingDone && !prefersReducedMotion && (
                <span className="ml-0.5 inline-block h-[1em] w-[7px] translate-y-[2px] bg-[var(--term-info)]" aria-hidden="true" />
              )}
            </span>

            {/* Output lines */}
            {outputLines.map((line, i) => {
              const kind = classifyTerminalLine(line, i + 1);
              const isDiffAdd = kind === 'diff-add';
              const isDiffRemove = kind === 'diff-remove';
              const bgStyle = isDiffAdd
                ? 'rgba(95, 211, 154, 0.08)'
                : isDiffRemove
                  ? 'rgba(255, 138, 128, 0.08)'
                  : undefined;

              if (prefersReducedMotion) {
                return (
                  <span
                    key={`${activeIndex}-${i}`}
                    className="block"
                    style={{ color: lineColor(kind), backgroundColor: bgStyle }}
                  >
                    {line === '' ? '\u00A0' : line}
                  </span>
                );
              }

              return (
                <motion.span
                  key={`${activeIndex}-${i}`}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: typingDone ? 1 : 0 }}
                  transition={{ duration: 0.14, delay: typingDone ? i * 0.04 : 0 }}
                  className="block"
                  style={{ color: lineColor(kind), backgroundColor: bgStyle }}
                >
                  {line === '' ? '\u00A0' : line}
                </motion.span>
              );
            })}
          </code>
        </pre>
      </div>
    </div>
  );
}
