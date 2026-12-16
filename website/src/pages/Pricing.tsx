import { ArrowRight, Check, Github, MessageSquareText } from 'lucide-react';
import { INSTALL_COMMAND, ISSUES_URL, REPO_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import { PRICING_FAQ, SELF_HOSTED_BULLETS } from '../content/pricing';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';
import { CopyCommand } from '../components/CopyCommand';
import { FAQ } from '../components/FAQ';
import { Reveal } from '../components/Reveal';

export default function Pricing() {
  usePageMeta(
    'Pricing · Deprecify',
    'The Deprecify CLI is free and open source. Hosted plans are not available; pricing will be published if and when a hosted product launches.',
  );

  return (
    <div>
      <section className="relative overflow-hidden pt-16 pb-14 sm:pt-24 sm:pb-16">
        <div className="hero-glow pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="container-page relative">
          <div className="mx-auto max-w-3xl text-center">
            <Badge tone="ok" dot className="mb-5">Available now · Apache 2.0</Badge>
            <h1 className="type-h1 text-[var(--text)]">Useful today. Free to run.</h1>
            <p className="mx-auto mt-5 max-w-2xl text-[18px] leading-[1.6] text-[var(--muted)]">
              Deprecify is an open-source CLI that runs in your repository or CI. There is no hosted subscription to buy today.
            </p>
            <div className="mx-auto mt-8 max-w-xl text-left">
              <CopyCommand command={INSTALL_COMMAND} />
              <p className="mt-2 text-center text-[13px] text-[var(--muted)]">Install from the repository while the PyPI release is in progress.</p>
            </div>
            <div className="mt-6 flex flex-wrap justify-center gap-3">
              <Button to="/docs#install" variant="primary">Read install guide <ArrowRight className="h-4 w-4" aria-hidden="true" /></Button>
              <Button href={REPO_URL} variant="secondary"><Github className="h-4 w-4" aria-hidden="true" /> View source</Button>
            </div>
          </div>
        </div>
      </section>

      <section className="pb-16 sm:pb-24">
        <div className="container-page">
          <Reveal>
            <div className="surface-card overflow-hidden">
              <div className="grid grid-cols-1 lg:grid-cols-[1fr_0.75fr]">
                <div className="p-6 sm:p-9 lg:p-11">
                  <span className="inline-flex h-11 w-11 items-center justify-center rounded-xl bg-[color-mix(in_srgb,var(--ok)_11%,var(--surface))] text-[var(--ok)]"><Check size={21} aria-hidden="true" /></span>
                  <h2 className="type-h2 mt-5 text-[var(--text)]">Open source, available now</h2>
                  <p className="mt-3 max-w-xl text-[16px] leading-[1.65] text-[var(--muted)]">
                    Use the CLI locally or in CI. It scans source and dependency files, checks findings against its bundled knowledge base, and lets you review suggested changes before they ship.
                  </p>
                  <ul className="mt-6 grid gap-3 sm:grid-cols-2">
                    {SELF_HOSTED_BULLETS.map((bullet) => (
                      <li key={bullet} className="flex items-start gap-2.5 text-[14px] leading-[1.5] text-[var(--muted)]">
                        <Check className="mt-0.5 h-4 w-4 shrink-0 text-[var(--ok)]" aria-hidden="true" />
                        <span>{bullet}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="flex flex-col justify-center border-t border-[var(--line)] bg-[var(--surface-2)] p-6 sm:p-9 lg:border-t-0 lg:border-l lg:p-10">
                  <Badge tone="neutral" className="w-fit">Hosted service</Badge>
                  <h3 className="type-h3 mt-4 text-[var(--text)]">Still being explored</h3>
                  <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">
                    Hosted features and pricing are not available yet. We are speaking with teams to learn what would be useful before setting plans or a launch date.
                  </p>
                  <Button href={ISSUES_URL} variant="secondary" className="mt-6 w-fit">
                    <MessageSquareText className="h-4 w-4" aria-hidden="true" /> Share feedback
                  </Button>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <div className="mx-auto max-w-3xl">
            <Reveal><h2 className="type-h2 text-center text-[var(--text)]">Pricing questions</h2></Reveal>
            <Reveal delay={0.06} className="mt-8"><FAQ items={PRICING_FAQ} /></Reveal>
          </div>
        </div>
      </section>
    </div>
  );
}
