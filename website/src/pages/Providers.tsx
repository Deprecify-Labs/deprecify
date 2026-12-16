import { Link } from 'react-router';
import { ArrowRight } from 'lucide-react';
import { ISSUES_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import {
  AGENT_CHECK_FEATURES,
  AGENT_CHECK_STEPS,
  AGENT_CHECK_TERMINAL_LINES,
  KIT_WORKFLOW_STEPS,
  MIGRATION_KIT_TOML,
} from '../content/providers';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';
import { StepCard } from '../components/StepCard';
import { Terminal } from '../components/Terminal';
import { CodeBlock } from '../components/CodeBlock';
import { Callout } from '../components/Callout';
import { WaitlistButton } from '../components/WaitlistButton';
import { SectionHeading } from '../components/SectionHeading';
import { Reveal } from '../components/Reveal';

export default function Providers() {
  usePageMeta(
    'For API providers · Deprecify',
    'Know whether AI coding agents still integrate your API correctly, and hand customers a migration kit that opens verified pull requests.',
  );

  return (
    <div>
      {/* 1. Hero (single column, centred, no terminal) */}
      <section className="pt-16 pb-16 sm:pt-24 sm:pb-20">
        <div className="container-page">
          <div className="mx-auto max-w-3xl text-center">
            <Badge tone="accent" className="mb-6">
              For API companies
            </Badge>
            <h1 className="type-h1 text-[var(--text)]">
              Deprecate your API without breaking your customers.
            </h1>
            <p className="mx-auto mt-6 max-w-2xl text-[18px] sm:text-[20px] leading-[1.55] text-[var(--muted)]">
              Know whether AI agents still integrate your API correctly, and hand your customers the
              fix, as a pull request their own tests have checked.
            </p>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
              <Button to="/docs#agent-check" variant="primary">
                Run an agent check
              </Button>
              <Button href={ISSUES_URL} variant="secondary">
                Talk to us
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Can AI agents still integrate your API? */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <SectionHeading title="Can AI agents still integrate your API?" />

          <div className="mt-10 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {AGENT_CHECK_STEPS.map((step, idx) => (
              <StepCard
                key={step.number}
                number={step.number}
                title={step.title}
                description={step.description}
                delay={idx * 0.06}
              />
            ))}
          </div>

          <Reveal delay={0.12} className="mt-10">
            <Terminal title="agent-check report" lines={AGENT_CHECK_TERMINAL_LINES} />
          </Reveal>

          <Reveal delay={0.18} className="mt-6 flex flex-wrap items-center gap-2.5">
            {AGENT_CHECK_FEATURES.map((feat) => (
              <Badge key={feat} tone="neutral">
                {feat}
              </Badge>
            ))}
          </Reveal>
        </div>
      </section>

      {/* 3. Migration kits */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <Reveal>
            <div className="flex flex-wrap items-center gap-3">
              <h2 className="type-h2 text-[var(--text)]">Migration kits</h2>
              <Badge tone="soon">Prototype</Badge>
            </div>
          </Reveal>

          <div className="mt-8 grid grid-cols-1 items-start gap-8 lg:grid-cols-2 lg:gap-12">
            <Reveal>
              <p className="text-[17px] leading-[1.65] text-[var(--muted)]">
                A kit is one TOML file: your deprecations, plus renames that fix the code.{' '}
                <code className="inline-code">kit init</code> drafts it from two versions of your
                OpenAPI spec. Customers run <code className="inline-code">check</code> and{' '}
                <code className="inline-code">migrate</code> with{' '}
                <code className="inline-code">--kit</code>, or add one workflow that opens the fix
                as a pull request.
              </p>
            </Reveal>

            <Reveal delay={0.08} className="min-w-0">
              <CodeBlock code={MIGRATION_KIT_TOML} language="toml" />
              <p className="mt-3 text-[13px] leading-relaxed text-[var(--muted)]">
                Illustrative structure only. Replace the example host, paths, and source with your
                API&apos;s real notice and specification before using a kit.
              </p>
            </Reveal>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-5 md:grid-cols-3">
            {KIT_WORKFLOW_STEPS.map((step, idx) => (
              <StepCard
                key={step.number}
                number={step.number}
                title={step.title}
                code={step.command}
                description={step.description}
                delay={idx * 0.06}
              />
            ))}
          </div>
        </div>
      </section>

      {/* 4. Honest status */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page space-y-10">
          <Reveal>
            <Callout
              tone="info"
              action={
                <Button href={ISSUES_URL} variant="secondary" size="sm">
                  Become a design partner
                </Button>
              }
            >
              <strong className="font-semibold text-[var(--text)]">Honest status:</strong> Agent
              checks are tested with recorded runs; migration kits are a prototype. We&apos;re
              looking for design partners: API companies with a deprecation coming up.
            </Callout>
          </Reveal>

          {/* 5. Mini hosted plan card for providers */}
          <Reveal delay={0.08}>
            <div className="surface-card flex flex-col items-start justify-between gap-6 p-6 sm:p-8 md:flex-row md:items-center">
              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h2 className="type-h3 text-[var(--text)]">Business and API providers</h2>
                  <Badge tone="neutral">Coming soon</Badge>
                </div>
                <p className="mt-2 text-[16px] text-[var(--muted)]">
                  From about $1,000 / month. Coming soon.
                </p>
                <div className="mt-3">
                  <Link
                    to="/pricing"
                    className="inline-flex items-center gap-1.5 text-[14px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
                  >
                    See all plans
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </div>
              </div>

              <WaitlistButton variant="primary" label="Join the waitlist" />
            </div>
          </Reveal>
        </div>
      </section>
    </div>
  );
}
