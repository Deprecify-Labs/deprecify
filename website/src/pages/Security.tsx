import { useState, useEffect } from 'react';
import { Box, EyeOff, FileCode2, KeyRound, ShieldCheck, type LucideIcon } from 'lucide-react';
import { SECURITY_REPORT_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import {
  SECURITY_SECTIONS,
  SECURITY_SUMMARY_CARDS,
  WHAT_RUNS_WHERE_ROWS,
} from '../content/security';
import { Button } from '../components/Button';
import { IconTile, type IconTone } from '../components/IconTile';
import { PageHero } from '../components/PageHero';
import { Reveal } from '../components/Reveal';

const CARD_ICONS: [LucideIcon, IconTone][] = [[FileCode2, 'blue'], [EyeOff, 'sky'], [Box, 'green'], [KeyRound, 'amber']];

export default function Security() {
  usePageMeta(
    'Security and privacy · Deprecify',
    'How Deprecify protects your code, tests, API keys, and local dashboard. No telemetry, no cookies, no trackers.',
  );

  const [activeId, setActiveId] = useState<string>('summary');

  useEffect(() => {
    const elements = SECURITY_SECTIONS.map((s) => document.getElementById(s.id)).filter(
      (el): el is HTMLElement => el !== null,
    );
    if (elements.length === 0) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length > 0 && visible[0].target.id) {
          setActiveId(visible[0].target.id);
        }
      },
      {
        rootMargin: '-96px 0px -65% 0px',
        threshold: 0,
      },
    );

    elements.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  return (
    <div>
      <PageHero icon={ShieldCheck} tone="green" title="Your code stays yours" text="Deprecify runs on your machine or inside your CI. Nothing is ever sent to us." />
      <div className="container-page reading flex flex-col gap-12 pt-6 pb-24 lg:flex-row lg:items-start lg:justify-between">
        {/* Main text column */}
        <div className="min-w-0 flex-1 max-w-[780px]">
          <div className="space-y-14 text-[16px] leading-[1.7] text-[var(--muted)]">
            {/* 1. Summary */}
            <section id="summary" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">Summary</h2>
              <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
                {SECURITY_SUMMARY_CARDS.map((card, idx) => (
                  <Reveal key={card.title} delay={idx * 0.05} className="h-full">
                    <div className="surface-card surface-card-hover flex h-full flex-col p-6">
                      <IconTile icon={CARD_ICONS[idx][0]} tone={CARD_ICONS[idx][1]} small className="mb-4" />
                      <h3 className="text-[17px] font-semibold text-[var(--text)]">{card.title}</h3>
                      <p className="mt-2 text-[14px] leading-[1.6] text-[var(--muted)]">
                        {card.description}
                      </p>
                    </div>
                  </Reveal>
                ))}
              </div>
            </section>

            {/* 2. What runs where */}
            <section id="what-runs-where" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">What runs where</h2>
              <div className="mt-6 overflow-x-auto rounded-[22px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[580px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3.5 font-semibold text-[var(--text)]">
                        Feature
                      </th>
                      <th scope="col" className="px-4 py-3.5 font-semibold text-[var(--text)]">
                        Network
                      </th>
                      <th scope="col" className="px-4 py-3.5 font-semibold text-[var(--text)]">
                        What leaves your machine
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {WHAT_RUNS_WHERE_ROWS.map((row) => (
                      <tr key={row.feature}>
                        <td className="px-4 py-3.5 align-top font-mono text-[13px] text-[var(--text)]">
                          {row.feature}
                        </td>
                        <td className="px-4 py-3.5 align-top text-[var(--muted)]">{row.network}</td>
                        <td className="px-4 py-3.5 align-top text-[var(--muted)]">
                          {row.leavesMachine}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* 3. The test sandbox */}
            <section id="test-sandbox" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">The test sandbox</h2>
              <p className="mt-4">
                When you pass <code className="inline-code">--verify</code>, Deprecify runs your
                project&apos;s test suite inside a Docker container configured with a read-only root
                filesystem, no added Linux privileges, a non-root user, no host environment
                variables, and no network access while tests execute. Local secrets files (such as{' '}
                <code className="inline-code">.env</code> files) are not copied into the container.
              </p>
            </section>

            {/* 4. The dashboard */}
            <section id="dashboard" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">The dashboard</h2>
              <p className="mt-4">
                <code className="inline-code">deprecify ui</code> binds to{' '}
                <code className="inline-code">127.0.0.1</code> only. Every run generates a fresh
                random session token sent as a request header and never stored in a cookie. Requests
                with unexpected <code className="inline-code">Host</code> headers are refused to
                prevent DNS rebinding, and responses ship with a strict Content Security Policy. If
                you explicitly expose the dashboard to a team network with{' '}
                <code className="inline-code">--host</code>, you must set{' '}
                <code className="inline-code">--password</code> of at least 12 characters.
              </p>
            </section>

            {/* 5. Keys */}
            <section id="keys" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">Keys</h2>
              <p className="mt-4">
                Optional AI features read your Anthropic credentials from the OS keychain (via{' '}
                <code className="inline-code">deprecify key set</code>), from{' '}
                <code className="inline-code">ANTHROPIC_API_KEY</code>, or from{' '}
                <code className="inline-code">ant auth login</code>. Keys are never written to your
                repository, never printed to stdout or logs, and never sent to Deprecify.
              </p>
            </section>

            {/* 6. This website */}
            <section id="this-website" className="scroll-mt-24">
              <h2 className="type-h2 text-[var(--text)]">This website</h2>
              <p className="mt-4">
                This static site sets no cookies, runs no analytics or trackers, and loads no
                third-party assets. Its fonts are self-hosted
                inside the static bundle. The only browser storage used is{' '}
                <code className="inline-code">localStorage</code> for your theme preference (Light,
                Dark, or System).
              </p>
            </section>

            {/* 7. Report a vulnerability */}
            <section id="report-vulnerability" className="scroll-mt-24">
              <div className="surface-card p-6 sm:p-8">
                <div className="flex items-start gap-3.5">
                  <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
                    <ShieldCheck className="h-5 w-5" aria-hidden="true" />
                  </span>
                  <div>
                    <h2 className="type-h3 text-[var(--text)]">Report a vulnerability</h2>
                    <p className="mt-2 text-[15px] leading-[1.6] text-[var(--muted)]">
                      Please report privately through GitHub.
                    </p>
                    <div className="mt-5">
                      <Button href={SECURITY_REPORT_URL} variant="primary">
                        Report a vulnerability
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            </section>
          </div>
        </div>

        {/* Sticky "On this page" sidebar on desktop */}
        <aside className="hidden lg:block w-[220px] shrink-0">
          <div className="sticky top-24">
            <div className="text-[12px] font-semibold tracking-wide text-[var(--muted)]">
              On this page
            </div>
            <nav aria-label="Security page sections" className="mt-3">
              <ul className="space-y-1 border-l border-[var(--line)]">
                {SECURITY_SECTIONS.map((sec) => {
                  const isActive = sec.id === activeId;
                  return (
                    <li key={sec.id}>
                      <a
                        href={`#${sec.id}`}
                        onClick={(e) => {
                          e.preventDefault();
                          setActiveId(sec.id);
                          window.history.replaceState(null, '', `#${sec.id}`);
                          document
                            .getElementById(sec.id)
                            ?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        }}
                        aria-current={isActive ? 'location' : undefined}
                        className={`-ml-px block border-l-2 py-1.5 pl-3.5 text-[14px] transition-colors ${
                          isActive
                            ? 'border-[var(--accent)] font-medium text-[var(--accent)]'
                            : 'border-transparent text-[var(--muted)] hover:border-[var(--line)] hover:text-[var(--text)]'
                        }`}
                      >
                        {sec.title}
                      </a>
                    </li>
                  );
                })}
              </ul>
            </nav>
          </div>
        </aside>
      </div>
    </div>
  );
}
