import { ArrowRight, GitPullRequest, Megaphone, PackageCheck } from 'lucide-react';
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
import { IconTile } from '../components/IconTile';
import { PageHero } from '../components/PageHero';
import { StepCard } from '../components/StepCard';
import { Terminal } from '../components/Terminal';
import { CodeBlock } from '../components/CodeBlock';
import { Callout } from '../components/Callout';
import { SectionHeading } from '../components/SectionHeading';
import { Reveal } from '../components/Reveal';

export default function Providers() {
  usePageMeta(
    'For API providers · Deprecify',
    'Know whether AI coding agents still integrate your API correctly, and hand customers a migration kit that opens verified pull requests.',
  );

  return (
    <div>
      <PageHero
        icon={Megaphone}
        tone="amber"
        title="Retire your API. Keep your customers."
        text="Hand customers the fix as a pull request their own tests have checked, and see whether AI agents still integrate your API correctly."
        picture={
          <div className="relative mx-auto hidden w-full max-w-[420px] space-y-4 lg:block" aria-hidden="true">
            <div className="-rotate-2 rounded-[24px] bg-white/95 p-5 shadow-[var(--lift-high)]">
              <p className="m-0 flex items-center gap-3 text-[16px] font-semibold"><IconTile icon={PackageCheck} tone="coral" small /> Your notice, as a kit</p>
              <code className="mt-4 block rounded-xl bg-[#ffe1dd] px-3 py-2 text-[13px] text-[#a3132a]">/v1/charges/&#123;id&#125;/capture</code>
              <code className="mt-1.5 block rounded-xl bg-[#dce7ff] px-3 py-2 text-[13px] text-[#143bc0]">/v2/payments/&#123;id&#125;/capture</code>
            </div>
            <div className="ml-12 rotate-1 rounded-[24px] bg-white/95 p-5 shadow-[var(--lift-high)]">
              <p className="m-0 flex items-center gap-3 text-[16px] font-semibold"><IconTile icon={GitPullRequest} tone="blue" small /> Their pull request, tested</p>
            </div>
          </div>
        }
      >
        <div className="flex flex-wrap gap-3">
          <Button to="/docs#agent-check" variant="primary">Run an agent check</Button>
          <Button href={ISSUES_URL} variant="secondary">Talk to us</Button>
        </div>
      </PageHero>

      {/* 2. Can AI agents still integrate your API? */}
      <section className="section-pad">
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
      <section className="section-pad bg-[linear-gradient(180deg,#ffffff,#f1f6ff_30%,#fff6ee_80%,#ffffff)]">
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
      <section className="section-pad">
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

          {/* 5. Invite feedback from API providers */}
          <Reveal delay={0.08}>
            <div className="surface-card flex flex-col items-start justify-between gap-6 p-6 sm:p-8 md:flex-row md:items-center">
              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h2 className="type-h3 text-[var(--text)]">Help shape the provider workflow</h2>
                </div>
                <p className="mt-2 max-w-2xl text-[15px] leading-[1.6] text-[var(--muted)]">
                  Hosted services are still being explored. If you maintain an API and have a deprecation or migration in progress, share the use case with us.
                </p>
              </div>
              <Button href={ISSUES_URL} variant="primary" className="shrink-0">Share a use case <ArrowRight className="h-4 w-4" aria-hidden="true" /></Button>
            </div>
          </Reveal>
        </div>
      </section>
    </div>
  );
}
