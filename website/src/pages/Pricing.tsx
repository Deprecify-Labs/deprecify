import { Check } from 'lucide-react';
import { INSTALL_COMMAND, ISSUES_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import { HOSTED_PLANS, PRICING_FAQ, SELF_HOSTED_BULLETS } from '../content/pricing';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';
import { CopyCommand } from '../components/CopyCommand';
import { PricingCard } from '../components/PricingCard';
import { FAQ } from '../components/FAQ';
import { Reveal } from '../components/Reveal';

export default function Pricing() {
  usePageMeta(
    'Pricing · Deprecify',
    'The open-source Deprecify tool is free forever under Apache 2.0. Hosted plans are coming soon.',
  );

  return (
    <div>
      {/* 1. Header */}
      <section className="pt-16 pb-12 sm:pt-24 sm:pb-16">
        <div className="container-page">
          <div className="max-w-2xl">
            <h1 className="type-h1 text-[var(--text)]">Pricing</h1>
            <p className="mt-5 text-[18px] sm:text-[20px] leading-[1.55] text-[var(--muted)]">
              The open-source tool is free, forever. Hosted plans are coming; prices below are
              starting points, not final.
            </p>
          </div>
        </div>
      </section>

      {/* 2. Self-hosted banner */}
      <section className="pb-16 sm:pb-24">
        <div className="container-page">
          <Reveal>
            <div className="surface-card p-6 sm:p-8 lg:p-10">
              <div className="grid grid-cols-1 items-center gap-8 lg:grid-cols-[1.2fr_1fr] lg:gap-12">
                <div>
                  <Badge tone="ok" dot className="mb-4">
                    Available now
                  </Badge>
                  <h2 className="type-h2 text-[var(--text)]">Self-hosted: free, forever</h2>
                  <ul className="mt-5 space-y-3 text-[16px] text-[var(--muted)]">
                    {SELF_HOSTED_BULLETS.map((bullet) => (
                      <li key={bullet} className="flex items-start gap-2.5">
                        <Check
                          className="mt-1 h-4 w-4 shrink-0 text-[var(--ok)]"
                          aria-hidden="true"
                        />
                        <span>{bullet}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="flex flex-col gap-4">
                  <CopyCommand command={INSTALL_COMMAND} />
                  <div>
                    <Button to="/docs#install" variant="primary" fullWidth>
                      Get started
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* 3. Hosted plans */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <Reveal>
            <div className="flex flex-wrap items-center gap-3">
              <h2 className="type-h2 text-[var(--text)]">Hosted plans</h2>
              <Badge tone="neutral">Coming soon</Badge>
            </div>
          </Reveal>

          <div className="mt-10 grid grid-cols-1 gap-6 lg:grid-cols-3">
            {HOSTED_PLANS.map((plan, idx) => (
              <PricingCard key={plan.name} plan={plan} delay={idx * 0.06} />
            ))}
          </div>
        </div>
      </section>

      {/* 4. FAQ */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <div className="mx-auto max-w-3xl">
            <Reveal>
              <h2 className="type-h2 text-[var(--text)]">Frequently asked questions</h2>
            </Reveal>
            <Reveal delay={0.06} className="mt-8">
              <FAQ items={PRICING_FAQ} />
            </Reveal>

            {/* 5. Bottom CTA */}
            <Reveal delay={0.12}>
              <div className="mt-12 flex flex-col items-start justify-between gap-4 rounded-[12px] border border-[var(--line)] bg-[var(--surface)] p-6 sm:flex-row sm:items-center">
                <p className="text-[17px] font-medium text-[var(--text)]">
                  Questions about pricing?
                </p>
                <Button href={ISSUES_URL} variant="secondary">
                  Get in touch
                </Button>
              </div>
            </Reveal>
          </div>
        </div>
      </section>
    </div>
  );
}
