import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router';
import {
  Github,
  Code2,
  Building2,
  ScanSearch,
  CalendarClock,
  Wand2,
  ShieldCheck,
  GitPullRequest,
  Layers,
  FileCog,
  FileOutput,
  TerminalSquare,
  Bot,
  LayoutDashboard,
  FlaskConical,
  PackageCheck,
  FileCode2,
  WifiOff,
  Box,
  KeyRound,
  ArrowRight,
  RefreshCw,
} from 'lucide-react';
import { useInView, useReducedMotion } from 'motion/react';
import { BENCHMARK_URL, INSTALL_COMMAND, REPO_URL, STATS } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import {
  COMPARISON_ROWS,
  GITHUB_ACTION_SNIPPET,
  HOME_FAQS,
  HERO_TERMINAL_TABS,
  HOW_IT_WORKS_STEPS,
  MEASURED_STATS,
  MIGRATION_RECIPES,
  PRIVATE_BY_DESIGN_ITEMS,
  STATS_STRIP_ITEMS,
  URGENCY_BUCKETS,
  type StatStripItem,
} from '../content/home';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';
import { CopyCommand } from '../components/CopyCommand';
import { Terminal } from '../components/Terminal';
import { CodeBlock } from '../components/CodeBlock';
import { SectionHeading } from '../components/SectionHeading';
import { StatCard } from '../components/StatCard';
import { FeatureCard } from '../components/FeatureCard';
import { Callout } from '../components/Callout';
import { ComparisonTable } from '../components/ComparisonTable';
import { Reveal } from '../components/Reveal';
import { DependencyMap } from '../components/DependencyMap';
import { FAQ } from '../components/FAQ';

function AnimatedStat({ item }: { item: StatStripItem }) {
  const ref = useRef<HTMLDivElement | null>(null);
  const inView = useInView(ref, { once: true, amount: 'some' });
  const prefersReducedMotion = useReducedMotion();
  const [display, setDisplay] = useState(item.display);

  useEffect(() => {
    if (!inView || prefersReducedMotion) {
      setDisplay(item.display);
      return;
    }

    const duration = 700;
    const start = performance.now();
    let rafId = 0;

    const tick = (now: number) => {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = item.value * eased;
      const formatted = item.decimals
        ? current.toFixed(item.decimals)
        : String(Math.round(current));
      setDisplay(`${formatted}${item.suffix ?? ''}`);

      if (progress < 1) {
        rafId = window.requestAnimationFrame(tick);
      } else {
        setDisplay(item.display);
      }
    };

    rafId = window.requestAnimationFrame(tick);
    return () => window.cancelAnimationFrame(rafId);
  }, [inView, prefersReducedMotion, item]);

  return (
    <div ref={ref} className="px-4 py-6 sm:px-5 lg:py-7">
      <div
        className="text-[28px] sm:text-[32px] leading-none tracking-[-0.02em] text-[var(--text)] tabular-nums"
        style={{ fontWeight: 650 }}
      >
        {display}
      </div>
      <div className="mt-2 text-[14px] leading-snug text-[var(--muted)]">{item.label}</div>
    </div>
  );
}

const STEP_ICONS = {
  ScanSearch,
  CalendarClock,
  Wand2,
  ShieldCheck,
  GitPullRequest,
};

const PRIVACY_ICONS = {
  FileCode2,
  WifiOff,
  Box,
  KeyRound,
};

export default function Home() {
  usePageMeta(
    'Deprecify: catch API changes before they break your app',
    `Open-source developer tool that finds known API changes across ${STATS.providers} providers, maps them to your code, and helps you review supported migrations.`,
  );

  const [activeStepIndex, setActiveStepIndex] = useState(0);
  const stepButtonRefs = useRef<(HTMLButtonElement | null)[]>([]);
  const activeStep = HOW_IT_WORKS_STEPS[activeStepIndex];

  const handleStepKeyDown = (e: React.KeyboardEvent, idx: number) => {
    const count = HOW_IT_WORKS_STEPS.length;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
      e.preventDefault();
      const next = (idx + 1) % count;
      setActiveStepIndex(next);
      stepButtonRefs.current[next]?.focus();
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
      e.preventDefault();
      const prev = (idx - 1 + count) % count;
      setActiveStepIndex(prev);
      stepButtonRefs.current[prev]?.focus();
    } else if (e.key === 'Home') {
      e.preventDefault();
      setActiveStepIndex(0);
      stepButtonRefs.current[0]?.focus();
    } else if (e.key === 'End') {
      e.preventDefault();
      setActiveStepIndex(count - 1);
      stepButtonRefs.current[count - 1]?.focus();
    }
  };

  return (
    <div>
      {/* 7.1 Hero */}
      <section className="relative overflow-hidden pt-12 pb-16 sm:pt-16 sm:pb-24 lg:pt-20 lg:pb-28">
        <div className="hero-dot-grid pointer-events-none absolute inset-0" aria-hidden="true" />
        <div className="hero-glow pointer-events-none absolute inset-0" aria-hidden="true" />

        <div className="container-page relative z-10">
          <div className="grid grid-cols-1 items-start gap-10 lg:grid-cols-[1fr_1.1fr] lg:gap-10">
            {/* Left column */}
            <div className="min-w-0">
              <Badge tone="neutral" dot className="mb-6 !text-[12px] sm:!text-[13px] [&>span:first-child]:!bg-[var(--ok)]">
                Open source · Apache 2.0 · Runs on your machine
              </Badge>

              <h1 className="type-h1 text-[var(--text)]">
                Catch API changes{' '}
                <span className="accent-gradient-text">before they break</span> your app.
              </h1>

              <p className="mt-6 max-w-[540px] text-[18px] sm:text-[20px] leading-[1.55] text-[var(--muted)]">
                Deprecify scans for known API deprecations, retired models and SDK changes. It links
                findings to their sources, applies a tested recipe when one exists, checks the
                change with your tests, and can open a pull request for you to review.
              </p>

              <div className="mt-8 flex flex-wrap items-center gap-3">
                <Button to="/docs#install" variant="primary">
                  Get started
                </Button>
                <Button href={REPO_URL} variant="secondary">
                  <Github className="h-4 w-4" aria-hidden="true" />
                  View on GitHub
                </Button>
              </div>

              <div className="mt-7 max-w-[560px]">
                <CopyCommand command={INSTALL_COMMAND} />
                <p className="mt-2.5 text-[14px] text-[var(--muted)]">
                  Python 3.12+. Works on Python, JavaScript/TypeScript and Java code.
                </p>
              </div>
            </div>

            {/* Right column */}
            <div className="min-w-0 lg:pt-2">
              <Terminal
                title="~/my-app"
                tabs={HERO_TERMINAL_TABS}
                autoAdvanceMs={9000}
                compact
              />
            </div>
          </div>
        </div>
      </section>

      {/* 7.2 Stats strip */}
      <section aria-label="Key figures" className="border-y border-[var(--line)] bg-[var(--surface)]">
        <div className="container-page">
          <div className="grid grid-cols-2 divide-y divide-[var(--line)] sm:grid-cols-3 lg:grid-cols-6 lg:divide-y-0 lg:divide-x">
            {STATS_STRIP_ITEMS.map((item) => (
              <AnimatedStat key={item.label} item={item} />
            ))}
          </div>
        </div>
      </section>

      {/* Product workflow illustration */}
      <section className="section-pad border-b border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_55%,var(--bg))]">
        <div className="container-page">
          <Reveal>
            <div className="mx-auto max-w-3xl text-center">
              <Badge tone="accent" className="mb-4">From upstream change to safe review</Badge>
              <h2 className="type-h2 text-[var(--text)]">Find the impact before it finds production.</h2>
              <p className="mx-auto mt-4 max-w-2xl text-[16px] leading-[1.65] text-[var(--muted)]">
                Deprecify connects provider changes to the SDK calls and dependency versions in your repository, then gives your team a migration to inspect.
              </p>
            </div>
          </Reveal>
          <Reveal delay={0.1} className="mt-10">
            <DependencyMap />
          </Reveal>
        </div>
      </section>

      {/* 7.3 The problem */}
      <section className="section-pad">
        <div className="container-page">
          <SectionHeading title="Every API change breaks someone's code." />

          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-2">
            <FeatureCard
              icon={<Code2 className="h-5 w-5" aria-hidden="true" />}
              title="Developers"
              description="Find out when production fails, then spend days reading changelogs and rewriting calls by hand."
              delay={0}
            />
            <FeatureCard
              icon={<Building2 className="h-5 w-5" aria-hidden="true" />}
              title="API companies"
              description="Spend months emailing customers, extending sunset dates and running old versions, because they can't see who will break or help them fix it."
              delay={0.06}
            />
          </div>

          <Reveal delay={0.12}>
            <p className="mt-10 text-center text-[19px] font-medium text-[var(--text)]">
              Deprecify connects the two.
            </p>
          </Reveal>
        </div>
      </section>

      {/* 7.4 How it works */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <SectionHeading title="From deprecation notice to merged pull request." />

          {/* Interactive 5-step stepper */}
          <div className="mt-12">
            {/* Desktop horizontal stepper */}
            <div
              role="tablist"
              aria-label="How Deprecify works"
              className="hidden lg:grid grid-cols-5 gap-0"
            >
              {HOW_IT_WORKS_STEPS.map((step, idx) => {
                const Icon = STEP_ICONS[step.icon];
                const isActive = idx === activeStepIndex;
                const isCompletedOrActive = idx <= activeStepIndex;

                return (
                  <div key={step.id} className="relative flex flex-col items-start">
                    {/* Connecting line segments */}
                    <div className="flex w-full items-center">
                      <button
                        ref={(el) => {
                          stepButtonRefs.current[idx] = el;
                        }}
                        type="button"
                        role="tab"
                        id={`step-tab-${step.id}`}
                        aria-selected={isActive}
                        aria-controls={`step-panel-${step.id}`}
                        tabIndex={isActive ? 0 : -1}
                        onClick={() => setActiveStepIndex(idx)}
                        onKeyDown={(e) => handleStepKeyDown(e, idx)}
                        className={`relative z-10 inline-flex h-11 w-11 items-center justify-center rounded-full border transition-colors cursor-pointer ${
                          isActive
                            ? 'border-[var(--accent)] bg-[var(--accent)] text-[var(--accent-text)]'
                            : isCompletedOrActive
                              ? 'border-[var(--accent)] bg-[var(--surface)] text-[var(--accent)]'
                              : 'border-[var(--line)] bg-[var(--surface)] text-[var(--muted)] hover:border-[var(--accent)] hover:text-[var(--text)]'
                        }`}
                      >
                        <Icon className="h-5 w-5" aria-hidden="true" />
                        <span className="sr-only">
                          Step {step.number}: {step.title}
                        </span>
                      </button>

                      {idx < HOW_IT_WORKS_STEPS.length - 1 && (
                        <div
                          className="h-[2px] flex-1 transition-colors duration-200"
                          style={{
                            backgroundColor:
                              idx < activeStepIndex ? 'var(--accent)' : 'var(--line)',
                          }}
                          aria-hidden="true"
                        />
                      )}
                    </div>

                    <button
                      type="button"
                      tabIndex={-1}
                      onClick={() => setActiveStepIndex(idx)}
                      className="mt-4 pr-4 text-left cursor-pointer"
                    >
                      <span className="block font-mono text-[12px] text-[var(--muted)] tabular-nums">
                        0{step.number}
                      </span>
                      <span
                        className={`mt-0.5 block text-[16px] font-semibold transition-colors ${
                          isActive ? 'text-[var(--accent)]' : 'text-[var(--text)]'
                        }`}
                      >
                        {step.title}
                      </span>
                    </button>
                  </div>
                );
              })}
            </div>

            {/* Mobile/tablet vertical list of steps */}
            <div role="tablist" aria-label="How Deprecify works" className="space-y-2 lg:hidden">
              {HOW_IT_WORKS_STEPS.map((step, idx) => {
                const Icon = STEP_ICONS[step.icon];
                const isActive = idx === activeStepIndex;

                return (
                  <button
                    key={step.id}
                    type="button"
                    role="tab"
                    aria-selected={isActive}
                    onClick={() => setActiveStepIndex(idx)}
                    className={`flex w-full items-center gap-3.5 rounded-[12px] border px-4 py-3 text-left transition-colors cursor-pointer ${
                      isActive
                        ? 'border-[var(--accent)] bg-[var(--surface)] text-[var(--text)]'
                        : 'border-[var(--line)] bg-[var(--surface)] text-[var(--muted)] hover:text-[var(--text)]'
                    }`}
                  >
                    <span
                      className={`inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border ${
                        isActive
                          ? 'border-[var(--accent)] bg-[var(--accent)] text-[var(--accent-text)]'
                          : 'border-[var(--line)] bg-[var(--surface-2)] text-[var(--muted)]'
                      }`}
                    >
                      <Icon className="h-4 w-4" aria-hidden="true" />
                    </span>
                    <span className="font-medium">
                      <span className="mr-2 font-mono text-[13px] opacity-75">{step.number}.</span>
                      {step.title}
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Detail panel */}
            <div
              role="tabpanel"
              id={`step-panel-${activeStep.id}`}
              aria-labelledby={`step-tab-${activeStep.id}`}
              className="surface-card mt-6 grid grid-cols-1 items-center gap-6 p-6 sm:p-8 lg:grid-cols-2 lg:gap-10"
            >
              <div>
                <div className="font-mono text-[13px] text-[var(--accent)] tabular-nums">
                  Step {activeStep.number} of {HOW_IT_WORKS_STEPS.length}
                </div>
                <h3 className="type-h3 mt-2 text-[var(--text)]">{activeStep.title}</h3>
                <p className="mt-3 text-[16px] leading-[1.6] text-[var(--muted)]">
                  {activeStep.description}
                </p>
              </div>
              <div className="min-w-0">
                <CodeBlock code={activeStep.command} language={activeStep.language} />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 7.5 What it tells you */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <SectionHeading
            title="Know what breaks, and when."
            subtext={
              <>
                Findings are grouped by deadline, so the urgent ones come first.{' '}
                <code className="inline-code">--as-of</code> judges any date, such as your next
                release.
              </>
            }
          />

          <Reveal className="mt-8 flex flex-wrap items-center gap-2.5">
            {URGENCY_BUCKETS.map((bucket) => (
              <Badge key={bucket.label} tone={bucket.tone} dot>
                {bucket.label}
              </Badge>
            ))}
          </Reveal>

          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-3">
            <FeatureCard
              icon={<Layers className="h-5 w-5" aria-hidden="true" />}
              title="Version-aware"
              description="Says whether a removal breaks your pinned version now, or only when you upgrade."
              delay={0}
            />
            <FeatureCard
              icon={<FileCog className="h-5 w-5" aria-hidden="true" />}
              title="Models in config files"
              description={
                <>
                  Finds retired model IDs in <code className="inline-code">.env</code>, YAML, TOML,
                  INI and properties files.
                </>
              }
              delay={0.06}
            />
            <FeatureCard
              icon={<FileOutput className="h-5 w-5" aria-hidden="true" />}
              title="CI-ready output"
              description="Text, JSON, Markdown, SARIF for GitHub code scanning, and a self-contained HTML report."
              delay={0.12}
            />
          </div>
        </div>
      </section>

      {/* 7.6 Tested migration recipes */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <SectionHeading title="Fixes, not just warnings." />

          <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {MIGRATION_RECIPES.map((recipe, i) => (
              <Reveal key={recipe.id} delay={(i % 4) * 0.06} className="h-full">
                <div className="surface-card surface-card-hover flex h-full flex-col justify-between p-5">
                  <div>
                    <code className="block font-mono text-[14px] font-semibold text-[var(--text)]">
                      {recipe.id}
                    </code>
                    <p className="mt-2.5 text-[14px] leading-[1.55] text-[var(--muted)]">
                      {recipe.description}
                    </p>
                  </div>
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {recipe.languages.map((lang) => (
                      <Badge key={lang} tone="neutral" className="!px-2.5 !py-0.5 !text-[12px]">
                        {lang}
                      </Badge>
                    ))}
                  </div>
                </div>
              </Reveal>
            ))}
          </div>

          <Reveal delay={0.1} className="mt-8">
            <Callout
              tone="info"
              action={
                <Button to="/docs#ai-fixes" variant="ghost" size="sm" className="!text-[var(--accent)]">
                  How AI fixes work
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Button>
              }
            >
              <strong className="font-semibold text-[var(--text)]">No recipe for it?</strong> With{' '}
              <code className="inline-code">--verify --allow-llm</code>, Claude rewrites the
              function, using your own Anthropic key and a spending cap. The fix is kept only if
              your tests pass and ran it. Off by default.
            </Callout>
          </Reveal>
        </div>
      </section>

      {/* 7.7 Where it works (bento grid) */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <SectionHeading title="Where you already work." />

          <div className="mt-10 grid grid-cols-1 gap-6 lg:grid-cols-12">
            {/* Tile 1: The CLI (spans wider) */}
            <Reveal className="lg:col-span-7">
              <div className="surface-card surface-card-hover flex h-full flex-col justify-between p-6 sm:p-7">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
                      <TerminalSquare className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <h3 className="type-h3 text-[var(--text)]">The CLI</h3>
                  </div>
                  <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">
                    Run <code className="inline-code">scan</code>,{' '}
                    <code className="inline-code">check</code>,{' '}
                    <code className="inline-code">diff</code> and{' '}
                    <code className="inline-code">migrate</code> directly from your terminal or any
                    CI pipeline.
                  </p>
                  <div className="mt-5">
                    <CodeBlock code="deprecify check . --fail-on overdue" language="bash" />
                  </div>
                </div>
                <div className="mt-5">
                  <Link
                    to="/docs#commands"
                    className="inline-flex items-center gap-1.5 text-[14px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
                  >
                    Command reference
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </div>
              </div>
            </Reveal>

            {/* Tile 2: The GitHub Action */}
            <Reveal delay={0.06} className="lg:col-span-5">
              <div className="surface-card surface-card-hover flex h-full flex-col justify-between p-6 sm:p-7">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
                      <Github className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <h3 className="type-h3 text-[var(--text)]">The GitHub Action</h3>
                  </div>
                  <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">
                    Code-scanning alerts and a pull request comment on every PR; migration pull
                    requests on a schedule.
                  </p>
                  <div className="mt-5">
                    <CodeBlock code={GITHUB_ACTION_SNIPPET} language="yaml" />
                  </div>
                </div>
                <div className="mt-5">
                  <Link
                    to="/docs#github-action"
                    className="inline-flex items-center gap-1.5 text-[14px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
                  >
                    Set up the Action
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </div>
              </div>
            </Reveal>

            {/* Tile 3: Your AI assistant */}
            <Reveal delay={0.12} className="lg:col-span-5">
              <div className="surface-card surface-card-hover flex h-full flex-col justify-between p-6 sm:p-7">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
                      <Bot className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <h3 className="type-h3 text-[var(--text)]">Your AI assistant</h3>
                  </div>
                  <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">
                    An MCP server for Claude Code, Codex, Cursor and Antigravity. Before your
                    assistant writes a model ID or SDK call, it can ask{' '}
                    <code className="inline-code">is_retired</code>.
                  </p>
                  <div className="mt-5">
                    <CodeBlock code="deprecify assistants --write" language="bash" />
                  </div>
                </div>
                <div className="mt-5">
                  <Link
                    to="/docs#mcp"
                    className="inline-flex items-center gap-1.5 text-[14px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
                  >
                    Connect an assistant
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </div>
              </div>
            </Reveal>

            {/* Tile 4: A local dashboard (HTML/CSS mock) */}
            <Reveal delay={0.18} className="lg:col-span-7">
              <div className="surface-card surface-card-hover flex h-full flex-col justify-between p-6 sm:p-7">
                <div>
                  <div className="flex items-center gap-3">
                    <span className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface-2)] text-[var(--accent)]">
                      <LayoutDashboard className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <h3 className="type-h3 text-[var(--text)]">A local dashboard</h3>
                  </div>
                  <p className="mt-3 text-[15px] leading-[1.6] text-[var(--muted)]">
                    <code className="inline-code">deprecify ui</code> opens a dashboard on
                    127.0.0.1: APIs by risk, a deadline timeline, and the code at every place.
                  </p>

                  {/* Stylised HTML/CSS mock of the local dashboard */}
                  <div
                    aria-label="Illustrative preview of the Deprecify local dashboard with example findings"
                    className="mt-5 overflow-hidden rounded-[10px] border border-[var(--line)] bg-[var(--bg)]"
                  >
                    <div className="flex items-center justify-between gap-3 border-b border-[var(--line)] bg-[var(--surface-2)] px-4 py-2.5 text-[12px]">
                      <div className="flex items-center gap-2 font-medium text-[var(--muted)]">
                        <span className="text-[var(--text)]">Overview</span>
                        <span aria-hidden="true">·</span>
                        <span>Deadlines</span>
                        <span aria-hidden="true">·</span>
                        <span>Settings</span>
                      </div>
                      <span className="inline-flex items-center gap-1.5 rounded-md border border-[var(--line)] bg-[var(--surface)] px-2.5 py-1 text-[11px] font-medium text-[var(--muted)]">
                        Example data
                      </span>
                      <span className="inline-flex items-center gap-1.5 rounded-md border border-[var(--line)] bg-[var(--surface)] px-2.5 py-1 text-[11px] font-medium text-[var(--text)]">
                        <RefreshCw className="h-3 w-3 text-[var(--muted)]" aria-hidden="true" />
                        Rescan
                      </span>
                    </div>

                    <div className="divide-y divide-[var(--line)] text-[13px]">
                      <div className="flex items-center justify-between gap-3 px-4 py-2.5">
                        <div className="flex min-w-0 items-center gap-2.5">
                          <span
                            className="h-2 w-2 shrink-0 rounded-full"
                            style={{ backgroundColor: 'var(--overdue)' }}
                            aria-hidden="true"
                          />
                          <span className="truncate font-mono text-[var(--text)]">
                            openai.ChatCompletion
                          </span>
                        </div>
                        <span className="shrink-0 font-mono text-[12px] text-[var(--overdue)]">
                          Overdue
                        </span>
                      </div>

                      <div className="flex items-center justify-between gap-3 px-4 py-2.5">
                        <div className="flex min-w-0 items-center gap-2.5">
                          <span
                            className="h-2 w-2 shrink-0 rounded-full"
                            style={{ backgroundColor: 'var(--soon)' }}
                            aria-hidden="true"
                          />
                          <span className="truncate font-mono text-[var(--text)]">
                            openai.ChatCompletion.create
                          </span>
                        </div>
                        <span className="shrink-0 font-mono text-[12px] text-[var(--soon)]">
                          Removed in 1.0
                        </span>
                      </div>

                      <div className="flex items-center justify-between gap-3 px-4 py-2.5">
                        <div className="flex min-w-0 items-center gap-2.5">
                          <span
                            className="h-2 w-2 shrink-0 rounded-full"
                            style={{ backgroundColor: 'var(--ok)' }}
                            aria-hidden="true"
                          />
                          <span className="truncate font-mono text-[var(--text)]">
                            stripe · Payment Intents API
                          </span>
                        </div>
                        <span className="shrink-0 font-mono text-[12px] text-[var(--ok)]">
                          Current
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="mt-5">
                  <Link
                    to="/docs#dashboard"
                    className="inline-flex items-center gap-1.5 text-[14px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
                  >
                    About the dashboard
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                </div>
              </div>
            </Reveal>
          </div>
        </div>
      </section>

      {/* 7.8 For API providers teaser */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <Reveal>
            <div className="gradient-border-card p-8 sm:p-10 lg:p-12">
              <div className="grid grid-cols-1 items-center gap-8 lg:grid-cols-[1.35fr_1fr] lg:gap-12">
                <div>
                  <Badge tone="accent" className="mb-4">
                    For API companies
                  </Badge>
                  <h2 className="type-h2 text-[var(--text)]">
                    Ship the fix with the deprecation.
                  </h2>
                  <p className="mt-4 max-w-xl text-[16px] leading-[1.6] text-[var(--muted)]">
                    See whether AI coding agents can still integrate your API from your docs, and
                    give your customers a migration kit that opens the fix as a pull request.
                  </p>
                  <div className="mt-7">
                    <Button to="/providers" variant="primary">
                      For API providers
                    </Button>
                  </div>
                </div>

                <div className="space-y-3.5">
                  <div className="flex items-center gap-3.5 rounded-[12px] border border-[var(--line)] bg-[var(--surface-2)] px-4 py-4">
                    <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface)] text-[var(--accent)]">
                      <FlaskConical className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <div className="min-w-0">
                      <code className="block font-mono text-[14px] font-semibold text-[var(--text)]">
                        deprecify agent-check
                      </code>
                      <span className="block text-[13px] text-[var(--muted)]">
                        Test AI agent integrations against your OpenAPI spec and docs.
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3.5 rounded-[12px] border border-[var(--line)] bg-[var(--surface-2)] px-4 py-4">
                    <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] border border-[var(--line)] bg-[var(--surface)] text-[var(--accent)]">
                      <PackageCheck className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <div className="min-w-0">
                      <code className="block font-mono text-[14px] font-semibold text-[var(--text)]">
                        deprecify kit
                      </code>
                      <span className="block text-[13px] text-[var(--muted)]">
                        Ship a TOML migration kit and GitHub Action to customers.
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* 7.9 Measured, not promised */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <SectionHeading title="Measured, not promised." />

          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-3">
            {MEASURED_STATS.map((stat, idx) => (
              <StatCard
                key={stat.value}
                value={stat.value}
                description={stat.description}
                delay={idx * 0.06}
              />
            ))}
          </div>

          <Reveal delay={0.18} className="mt-8">
            <Button href={BENCHMARK_URL} variant="ghost" className="!text-[var(--accent)]">
              Read the benchmark
            </Button>
          </Reveal>
        </div>
      </section>

      {/* 7.10 Private by design */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <SectionHeading title="Local by default. AI only when you choose." />

          <div className="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {PRIVATE_BY_DESIGN_ITEMS.map((item, idx) => {
              const Icon = PRIVACY_ICONS[item.icon];
              return (
                <FeatureCard
                  key={item.title}
                  icon={<Icon className="h-5 w-5" aria-hidden="true" />}
                  title={item.title}
                  description={item.description}
                  delay={idx * 0.06}
                />
              );
            })}
          </div>

          <Reveal delay={0.2} className="mt-8">
            <Link
              to="/security"
              className="inline-flex items-center gap-1.5 text-[15px] font-medium text-[var(--accent)] hover:underline underline-offset-4"
            >
              Security and privacy
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </Reveal>
        </div>
      </section>

      {/* 7.11 Where it fits */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <SectionHeading title="Where it fits." />
          <Reveal className="mt-10">
            <ComparisonTable rows={COMPARISON_ROWS} />
          </Reveal>
        </div>
      </section>

      {/* Product FAQ */}
      <section className="section-pad border-t border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_45%,var(--bg))]">
        <div className="container-page">
          <div className="mx-auto max-w-3xl">
            <Reveal>
              <div className="mb-8 text-center">
                <Badge tone="neutral" className="mb-4">Questions, answered</Badge>
                <h2 className="type-h2 text-[var(--text)]">Before you run your first scan.</h2>
              </div>
            </Reveal>
            <Reveal delay={0.06}>
              <FAQ items={[...HOME_FAQS]} />
            </Reveal>
          </div>
        </div>
      </section>

      {/* 7.12 Final CTA band */}
      <section className="section-pad border-t border-[var(--line)]">
        <div className="container-page">
          <Reveal>
            <div className="gradient-border-card relative overflow-hidden px-6 py-12 text-center sm:px-12 sm:py-16">
              <div className="cta-glow pointer-events-none absolute inset-0" aria-hidden="true" />
              <div className="relative z-10 mx-auto max-w-xl">
                <h2 className="type-h2 text-[var(--text)]">Make the next API change a routine update.</h2>
                <p className="mt-4 text-[17px] leading-[1.6] text-[var(--muted)]">
                  Start with a local scan. See the evidence, review the suggested migration, and choose what to merge.
                </p>
                <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
                  <Button to="/docs#install" variant="primary">
                    Install from source
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                  <Button href={REPO_URL} variant="secondary">
                    <Github className="h-4 w-4" aria-hidden="true" />
                    Star on GitHub
                  </Button>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>
    </div>
  );
}
