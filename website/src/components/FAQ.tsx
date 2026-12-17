import { useState } from 'react';
import { Link } from 'react-router';
import { ChevronDown } from 'lucide-react';
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import type { FaqItem } from '../content/pricing';

interface FAQProps {
  items: readonly FaqItem[];
}

export function FAQ({ items }: FAQProps) {
  const [openIndex, setOpenIndex] = useState<number | null>(0);
  const prefersReducedMotion = useReducedMotion();

  const toggle = (index: number) => {
    setOpenIndex((prev) => (prev === index ? null : index));
  };

  return (
    <div className="divide-y divide-[var(--line)] rounded-[26px] shadow-[var(--lift)] border border-[var(--line)] bg-[var(--surface)]">
      {items.map((item, idx) => {
        const isOpen = openIndex === idx;
        const panelId = `faq-panel-${idx}`;
        const buttonId = `faq-button-${idx}`;

        return (
          <div key={item.question}>
            <h3 className="m-0">
              <button
                id={buttonId}
                type="button"
                aria-expanded={isOpen}
                aria-controls={panelId}
                onClick={() => toggle(idx)}
                className="flex w-full items-center justify-between gap-4 px-6 py-5 text-left text-[17px] font-medium text-[var(--text)] transition-colors hover:text-[var(--accent)] cursor-pointer"
              >
                <span>{item.question}</span>
                <ChevronDown
                  className={`h-5 w-5 shrink-0 text-[var(--muted)] transition-transform duration-200 ${
                    isOpen ? 'rotate-180 text-[var(--accent)]' : ''
                  }`}
                  aria-hidden="true"
                />
              </button>
            </h3>

            <AnimatePresence initial={false}>
              {isOpen && (
                <motion.div
                  id={panelId}
                  role="region"
                  aria-labelledby={buttonId}
                  initial={prefersReducedMotion ? { opacity: 1 } : { height: 0, opacity: 0 }}
                  animate={prefersReducedMotion ? { opacity: 1 } : { height: 'auto', opacity: 1 }}
                  exit={prefersReducedMotion ? { opacity: 0 } : { height: 0, opacity: 0 }}
                  transition={{ duration: prefersReducedMotion ? 0 : 0.2, ease: 'easeOut' }}
                  className="overflow-hidden"
                >
                  <div className="px-6 pb-5 text-[16px] leading-[1.6] text-[var(--muted)]">
                    <p>{item.answer}</p>
                    {item.linkTo && item.linkText && (
                      <p className="mt-2.5">
                        {item.linkTo.startsWith('https://') ? (
                          <a
                            href={item.linkTo}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-medium text-[var(--accent)] hover:underline underline-offset-4"
                          >
                            {item.linkText} →
                          </a>
                        ) : (
                          <Link
                            to={item.linkTo}
                            className="font-medium text-[var(--accent)] hover:underline underline-offset-4"
                          >
                            {item.linkText} →
                          </Link>
                        )}
                      </p>
                    )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        );
      })}
    </div>
  );
}
