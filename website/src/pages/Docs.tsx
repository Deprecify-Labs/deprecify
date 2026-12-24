import { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router';
import { ArrowRight, BookOpen, Check, Hash } from 'lucide-react';
import { INSTALL_COMMAND, INSTALL_EXTRAS_COMMAND, ISSUES_URL, REPO_URL, STATS } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import {
  COMMAND_REFERENCE,
  DOCS_GROUPS,
  EXIT_CODES,
  FULL_GITHUB_ACTION_YAML,
  GET_PIPX,
  GITHUB_ACTION_INPUTS,
  KIT_COMMANDS_BASH,
  OPTIONAL_EXTRAS,
  PIP_INSTALL,
  UVX_CHECK,
} from '../content/docs';
import { CHECK_TERMINAL_LINES, MIGRATION_RECIPES } from '../content/home';
import { DocsSidebar } from '../components/DocsSidebar';
import { PageHero } from '../components/PageHero';
import { CopyCommand } from '../components/CopyCommand';
import { CodeBlock } from '../components/CodeBlock';
import { Terminal } from '../components/Terminal';
import { Callout } from '../components/Callout';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';

const ALL_SECTIONS = DOCS_GROUPS.flatMap((g) => g.sections);

function DocHeading({
  id,
  children,
}: {
  id: string;
  children: string;
}) {
  const [copied, setCopied] = useState(false);

  const handleCopyLink = async (e: React.MouseEvent) => {
    e.preventDefault();
    const url = `${window.location.origin}${window.location.pathname}#${id}`;
    window.history.replaceState(null, '', `#${id}`);
    try {
      await navigator.clipboard.writeText(url);
    } catch {
      // ignore clipboard errors
    }
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  };

  return (
    <h2
      id={id}
      className="group flex items-center gap-2 border-b border-[var(--line)] pb-3 text-[24px] sm:text-[28px] leading-tight tracking-[-0.02em] text-[var(--text)]"
      style={{ fontWeight: 650 }}
    >
      <span>{children}</span>
      <a
        href={`#${id}`}
        onClick={handleCopyLink}
        aria-label={copied ? `Copied link to ${children}` : `Copy link to ${children}`}
        title={copied ? 'Link copied' : 'Copy link to section'}
        className="inline-flex h-7 w-7 items-center justify-center rounded-md text-[var(--muted)] opacity-0 transition-opacity group-hover:opacity-100 focus:opacity-100 hover:bg-[var(--surface-2)] hover:text-[var(--accent)]"
      >
        {copied ? (
          <Check className="h-4 w-4 text-[var(--ok)]" aria-hidden="true" />
        ) : (
          <Hash className="h-4 w-4" aria-hidden="true" />
        )}
      </a>
    </h2>
  );
}

export default function Docs() {
  usePageMeta(
    'Docs · Deprecify',
    'Complete documentation for Deprecify: install, check, scan, migrate, verify, AI fixes, GitHub Action, MCP server, local dashboard, OpenAPI diffs, agent checks and migration kits.',
  );

  const [activeId, setActiveId] = useState<string>('install');

  useEffect(() => {
    const elements = ALL_SECTIONS.map((s) => document.getElementById(s.id)).filter(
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
        rootMargin: '-88px 0px -65% 0px',
        threshold: 0,
      },
    );

    elements.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  const handleSelectSection = useCallback((id: string) => {
    setActiveId(id);
    window.history.replaceState(null, '', `#${id}`);
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, []);

  const currentSectionMeta = ALL_SECTIONS.find((s) => s.id === activeId) ?? ALL_SECTIONS[0];

  return (
    <div>
      <PageHero
        icon={BookOpen}
        tone="blue"
        title="Docs"
        text={
          <>
            Everything runs locally. Start with <code className="inline-code">check</code>; add{' '}
            <code className="inline-code">migrate</code> when you&apos;re ready.
          </>
        }
      />
      <div className="container-page reading flex flex-col gap-8 pb-24 lg:flex-row lg:items-start lg:gap-14">
        {/* Left sidebar (sticky on desktop, sticky dropdown on mobile) */}
        <DocsSidebar
          groups={DOCS_GROUPS}
          activeId={activeId}
          onSelectSection={handleSelectSection}
        />

        {/* Centre content column (max 760px) */}
        <div className="min-w-0 flex-1 max-w-[760px]">
          <header className="mb-10">
            <Callout tone="info">
              Deprecify 1.0 is on PyPI as{' '}
              <code className="inline-code">deprecify</code>. Every release is listed on{' '}
              <a href={`${REPO_URL}/releases`} className="underline underline-offset-2">
                GitHub
              </a>
              .
            </Callout>
          </header>

          <div className="space-y-16 text-[16px] leading-[1.7] text-[var(--muted)]">
            {/* 1. Install */}
            <section aria-labelledby="install" className="space-y-5">
              <DocHeading id="install">Install</DocHeading>
              <CopyCommand command={INSTALL_COMMAND} />
              <p>
                Requires Python 3.12 or newer. With uv instead of pipx:{' '}
                <code className="inline-code">uv tool install deprecify</code>. Both make it
                available in every folder.
              </p>

              <h3 id="install-no-pipx" className="type-h3 pt-2 text-[var(--text)]">
                No pipx?
              </h3>
              <p>
                pipx doesn&apos;t come with Python. Install it once, then open a new terminal:
              </p>
              <div className="overflow-x-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[420px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        System
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Command
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {GET_PIPX.map((item) => (
                      <tr key={item.system}>
                        <td className="px-4 py-3 text-[var(--text)]">{item.system}</td>
                        <td className="px-4 py-3 font-mono text-[var(--muted)]">{item.command}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p>
                Or skip installing with{' '}
                <a
                  href="https://docs.astral.sh/uv/getting-started/installation/"
                  className="underline underline-offset-2"
                >
                  uv
                </a>
                , which also fetches Python 3.12 or newer if you don&apos;t have it:
              </p>
              <CopyCommand command={UVX_CHECK} />

              <h3 id="install-pip" className="type-h3 pt-2 text-[var(--text)]">
                With pip
              </h3>
              <p>
                Install it inside a virtual environment. Outside one, Homebrew, Debian and Ubuntu
                stop pip with an{' '}
                <code className="inline-code">externally-managed-environment</code> error.
              </p>
              <CodeBlock code={PIP_INSTALL} language="bash" />

              <h3 id="install-extras" className="type-h3 pt-2 text-[var(--text)]">
                Optional extras
              </h3>
              <p>
                Name every extra you want in square brackets, in the same install command. To get
                all three:
              </p>
              <CopyCommand command={INSTALL_EXTRAS_COMMAND} />
              <p>
                Already installed? pipx needs{' '}
                <code className="inline-code">pipx install --force</code> to add them. uv and pipx
                replace the whole install, so list the extras you already have too.
              </p>
              <div className="overflow-x-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[420px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Extra
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Adds
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {OPTIONAL_EXTRAS.map((item) => (
                      <tr key={item.extra}>
                        <td className="px-4 py-3 font-mono text-[var(--text)]">{item.extra}</td>
                        <td className="px-4 py-3 text-[var(--muted)]">{item.purpose}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <h3 id="install-check" className="type-h3 pt-2 text-[var(--text)]">
                Verify installation
              </h3>
              <p>Check that the CLI is on your path:</p>
              <CodeBlock code="deprecify --version" language="bash" />
            </section>

            {/* 2. Check a repository */}
            <section aria-labelledby="check" className="space-y-5">
              <DocHeading id="check">Check a repository</DocHeading>
              <CodeBlock code="deprecify check ." language="bash" />
              <p>
                Findings are grouped into five deadline buckets—Overdue, Within 30 days, Within 90
                days, Later, and No date set—against {STATS.deprecations} sourced deprecations from{' '}
                {STATS.kbProviders} providers, including {STATS.retiredModels} retired AI model IDs.
                Each entry reports whether your pinned dependency version is affected now or on
                upgrade, shows the replacement, and links to the provider&apos;s notice.
              </p>

              <h3 id="check-output" className="type-h3 pt-2 text-[var(--text)]">
                Example output
              </h3>
              <Terminal title="~/my-app" lines={CHECK_TERMINAL_LINES} />

              <h3 id="check-options" className="type-h3 pt-2 text-[var(--text)]">
                Common options
              </h3>
              <ul className="list-disc space-y-2 pl-5">
                <li>
                  <code className="inline-code">--fail-on overdue|soon|any</code> — exit with code
                  1 in CI when matching findings exist.
                </li>
                <li>
                  <code className="inline-code">--as-of 2027-01-31</code> — evaluate deadlines
                  against a future date, such as your next planned release.
                </li>
                <li>
                  <code className="inline-code">-f json|markdown|sarif|html -o report.html</code> —
                  choose machine-readable or shareable output formats.
                </li>
                <li>
                  <code className="inline-code">--provider openai</code>,{' '}
                  <code className="inline-code">--ecosystem python</code>,{' '}
                  <code className="inline-code">--exclude tests</code> — scope a check to specific
                  providers, languages, or directories.
                </li>
              </ul>
            </section>

            {/* 3. Scan */}
            <section aria-labelledby="scan" className="space-y-5">
              <DocHeading id="scan">Scan</DocHeading>
              <CodeBlock code="deprecify scan ." language="bash" />
              <p>
                Which API SDKs a repository uses, and where. It inspects syntax trees across{' '}
                {STATS.languages} languages (Python, JavaScript/TypeScript, Java) and reads 16
                manifest and lockfile formats without executing your code.{' '}
                <code className="inline-code">deprecify apis</code> lists the {STATS.providers}{' '}
                providers.
              </p>
            </section>

            {/* 4. Migrate */}
            <section aria-labelledby="migrate" className="space-y-5">
              <DocHeading id="migrate">Migrate</DocHeading>
              <CodeBlock
                code={`deprecify migrate .\ndeprecify migrate . --apply\ndeprecify migrate . --recipe openai-python-v1\ndeprecify migrate --list`}
                language="bash"
              />
              <p>
                Running <code className="inline-code">deprecify migrate .</code> prints a unified
                diff without changing any files. Pass{' '}
                <code className="inline-code">--apply</code> to write changes to disk,{' '}
                <code className="inline-code">--recipe</code> to run a single recipe, or{' '}
                <code className="inline-code">--list</code> to see all {STATS.recipes} built-in
                recipes. Files edited on disk since they were read are skipped safely.
              </p>

              <h3 id="migrate-recipes" className="type-h3 pt-2 text-[var(--text)]">
                Included recipes
              </h3>
              <div className="overflow-x-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[520px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Recipe
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        What it migrates
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Languages
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {MIGRATION_RECIPES.map((recipe) => (
                      <tr key={recipe.id}>
                        <td className="px-4 py-3 align-top font-mono text-[var(--text)] whitespace-nowrap">
                          {recipe.id}
                        </td>
                        <td className="px-4 py-3 align-top text-[var(--muted)]">
                          {recipe.description}
                        </td>
                        <td className="px-4 py-3 align-top text-[var(--muted)] whitespace-nowrap">
                          {recipe.languages.join(', ')}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* 5. Verify with your tests */}
            <section aria-labelledby="verify" className="space-y-5">
              <DocHeading id="verify">Verify with your tests</DocHeading>
              <CodeBlock code="deprecify migrate . --verify --apply" language="bash" />

              <h3 id="verify-runners" className="type-h3 pt-2 text-[var(--text)]">
                Supported test runners
              </h3>
              <p>
                Deprecify automatically detects and runs <code className="inline-code">pytest</code>
                ; Jest, Vitest, Mocha, and <code className="inline-code">node --test</code>; and
                Maven and Gradle.
              </p>

              <h3 id="verify-labels" className="type-h3 pt-2 text-[var(--text)]">
                Verification labels
              </h3>
              <div className="space-y-3 rounded-[12px] border border-[var(--line)] bg-[var(--surface)] p-5">
                <div className="flex flex-wrap items-center gap-3">
                  <Badge tone="ok" dot>
                    verified
                  </Badge>
                  <span className="text-[15px] text-[var(--muted)]">
                    Nothing newly fails, and passing tests ran the changed code.
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-3">
                  <Badge tone="soon" dot>
                    needs review
                  </Badge>
                  <span className="text-[15px] text-[var(--muted)]">
                    No test ran this change.
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-3">
                  <Badge tone="overdue" dot>
                    breaks tests
                  </Badge>
                  <span className="text-[15px] text-[var(--muted)]">
                    Left out and never written to your working tree.
                  </span>
                </div>
              </div>

              <h3 id="verify-options" className="type-h3 pt-2 text-[var(--text)]">
                Local sandbox and spec mocks
              </h3>
              <ul className="list-disc space-y-2 pl-5">
                <li>
                  <code className="inline-code">--sandbox local</code> runs tests directly on your
                  machine instead of Docker (with network access).
                </li>
                <li>
                  <code className="inline-code">--mock openai=openapi.yaml</code> answers API calls
                  from an OpenAPI specification, so tests need no real API key.
                </li>
              </ul>
            </section>

            {/* 6. AI fixes */}
            <section aria-labelledby="ai-fixes" className="space-y-5">
              <DocHeading id="ai-fixes">AI fixes</DocHeading>
              <CodeBlock code="deprecify migrate . --verify --allow-llm" language="bash" />
              <p>
                Off by default. When no deterministic recipe covers a finding, Claude can rewrite
                the affected Python function. Fixes are kept only when your tests pass and actually
                executed the changed code. Deprecify never chooses a replacement AI model on your
                behalf.
              </p>

              <h3 id="ai-credentials" className="type-h3 pt-2 text-[var(--text)]">
                Credentials
              </h3>
              <p>
                Authenticate with <code className="inline-code">ant auth login</code>, set{' '}
                <code className="inline-code">ANTHROPIC_API_KEY</code>, or store your key in the OS
                keychain with <code className="inline-code">deprecify key set</code>.
              </p>

              <h3 id="ai-limits" className="type-h3 pt-2 text-[var(--text)]">
                Pricing and spending limits
              </h3>
              <p>
                Each fix is priced before it is sent (a typical function costs at most about $0.41).
                Default caps are $2 per run and $20 per month, configurable with{' '}
                <code className="inline-code">--max-cost</code>,{' '}
                <code className="inline-code">--monthly-cap</code>, and{' '}
                <code className="inline-code">--max-fixes</code>. Python only.
              </p>
            </section>

            {/* 7. GitHub Action */}
            <section aria-labelledby="github-action" className="space-y-5">
              <DocHeading id="github-action">GitHub Action</DocHeading>
              <h3
                id="github-action-workflow"
                className="type-h3 pt-1 text-[var(--text)]"
              >
                Workflow example
              </h3>
              <CodeBlock code={FULL_GITHUB_ACTION_YAML} language="yaml" />

              <h3
                id="github-action-inputs"
                className="type-h3 pt-2 text-[var(--text)]"
              >
                Inputs
              </h3>
              <div className="overflow-x-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[460px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Input
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Description
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {GITHUB_ACTION_INPUTS.map((input) => (
                      <tr key={input.name}>
                        <td className="px-4 py-3 font-mono text-[var(--text)] whitespace-nowrap">
                          {input.name}
                        </td>
                        <td className="px-4 py-3 text-[var(--muted)]">{input.description}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <Callout tone="neutral">
                It never merges anything. Repositories must allow Actions to create pull requests.
              </Callout>
            </section>

            {/* 8. AI assistants (MCP) */}
            <section aria-labelledby="mcp" className="space-y-5">
              <DocHeading id="mcp">AI assistants (MCP)</DocHeading>
              <CodeBlock
                code={`deprecify assistants\ndeprecify assistants --write`}
                language="bash"
              />
              <p>
                <code className="inline-code">deprecify assistants</code> prints the MCP
                configuration for Claude Code, Codex, Cursor and Antigravity;{' '}
                <code className="inline-code">--write</code> adds it directly to your project. The
                stdio server runs via <code className="inline-code">deprecify mcp</code>.
              </p>

              <h3 id="mcp-tools" className="type-h3 pt-2 text-[var(--text)]">
                Available tools
              </h3>
              <div className="flex flex-wrap gap-2">
                {[
                  'is_retired',
                  'check_code',
                  'list_recipes',
                  'plan_migration',
                  'apply_migration',
                ].map((tool) => (
                  <code key={tool} className="inline-code">
                    {tool}
                  </code>
                ))}
              </div>
            </section>

            {/* 9. The dashboard */}
            <section aria-labelledby="dashboard" className="space-y-5">
              <DocHeading id="dashboard">The dashboard</DocHeading>
              <CodeBlock code="deprecify ui ." language="bash" />
              <p>
                Opens a local web interface on <code className="inline-code">http://127.0.0.1:8787</code>
                . Includes Overview, Deadlines, Model changes, and Settings screens, plus a detail page for every
                detected API showing exact file locations and lines.
              </p>

              <h3 id="dashboard-security" className="type-h3 pt-2 text-[var(--text)]">
                Local-first security
              </h3>
              <p>
                Binds to <code className="inline-code">127.0.0.1</code> only, uses a random session
                token on every run, and sends no telemetry. Binding to a network interface with{' '}
                <code className="inline-code">--host</code> for team servers requires{' '}
                <code className="inline-code">--password</code> of at least 12 characters.
              </p>
            </section>

            {/* 10. OpenAPI diffs */}
            <section aria-labelledby="diff" className="space-y-5">
              <DocHeading id="diff">OpenAPI diffs</DocHeading>
              <CodeBlock
                code={`deprecify diff old.yaml new.yaml\ndeprecify diff old.yaml new.yaml --code . --fail-on breaking`}
                language="bash"
              />
              <p>
                Compares two OpenAPI specifications and classifies every change as breaking,
                deprecation, or safe. Pass <code className="inline-code">--code .</code> to map each
                change directly to the lines of your repository it reaches, and{' '}
                <code className="inline-code">--fail-on breaking</code> to gate CI builds.
              </p>
            </section>

            {/* 11. Agent check */}
            <section aria-labelledby="agent-check" className="space-y-5">
              <DocHeading id="agent-check">Agent check</DocHeading>
              <CodeBlock
                code="deprecify agent-check openapi.json --docs docs/ --agent claude -f html -o report.html"
                language="bash"
              />

              <h3 id="agent-check-steps" className="type-h3 pt-2 text-[var(--text)]">
                How a run works
              </h3>
              <ol className="list-decimal space-y-2 pl-5">
                <li>Builds tasks from your OpenAPI operations or a custom task list.</li>
                <li>Gives an AI coding agent only your docs and spec to write a client program.</li>
                <li>Runs each program offline in Docker against a strict mock built from your spec.</li>
                <li>Scores pass rates, deprecated calls still emitted, and invented endpoints.</li>
              </ol>
              <p>
                Use <code className="inline-code">--agent recorded --recorded runs.json</code> to
                replay saved attempts for free without spending API tokens.
              </p>
            </section>

            {/* 12. Migration kits */}
            <section aria-labelledby="kits" className="space-y-5">
              <DocHeading id="kits">Migration kits</DocHeading>
              <p>
                Draft, validate, run, and package a TOML migration kit for your customers:
              </p>
              <CodeBlock code={KIT_COMMANDS_BASH} language="bash" />
            </section>

            {/* 13. Your own deprecations */}
            <section aria-labelledby="own-deprecations" className="space-y-5">
              <DocHeading id="own-deprecations">Your own deprecations</DocHeading>
              <CodeBlock code="deprecify check . --kb my-deprecations.toml" language="bash" />
              <p>
                Pass <code className="inline-code">--kb my-deprecations.toml</code> to extend the
                built-in knowledge base with internal or custom deprecations. Every entry must
                include an <code className="inline-code">https</code> source link.
              </p>
            </section>

            {/* 14. Command reference */}
            <section aria-labelledby="commands" className="space-y-5">
              <DocHeading id="commands">Command reference</DocHeading>
              <div className="overflow-x-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)]">
                <table className="w-full min-w-[520px] border-collapse text-left text-[14px]">
                  <thead>
                    <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        Command
                      </th>
                      <th scope="col" className="px-4 py-3 font-semibold text-[var(--text)]">
                        What it does
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--line)]">
                    {COMMAND_REFERENCE.map((row) => (
                      <tr key={row.command}>
                        <td className="px-4 py-3 align-top font-mono text-[var(--text)] whitespace-nowrap">
                          {row.command}
                        </td>
                        <td className="px-4 py-3 align-top text-[var(--muted)]">
                          {row.description}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <h3
                id="commands-exit-codes"
                className="type-h3 pt-2 text-[var(--text)]"
              >
                Exit codes
              </h3>
              <ul className="space-y-2">
                {EXIT_CODES.map((ec) => (
                  <li key={ec.code} className="flex items-baseline gap-3">
                    <code className="inline-code tabular-nums">{ec.code}</code>
                    <span>{ec.meaning}</span>
                  </li>
                ))}
              </ul>
            </section>

            {/* 15. Privacy */}
            <section aria-labelledby="privacy" className="space-y-5">
              <DocHeading id="privacy">Privacy</DocHeading>
              <p>
                Deprecify parses source files without running them, ships its knowledge base inside
                the package, runs tests inside an offline Docker sandbox, and collects no telemetry.
                Optional AI features use your own Anthropic key and send only the function or docs
                being processed directly to Anthropic, never to Deprecify.
              </p>
              <p>
                <Link
                  to="/security"
                  className="inline-flex items-center gap-1.5 font-medium text-[var(--accent)] hover:underline underline-offset-4"
                >
                  Read the full Security and privacy page
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              </p>
            </section>

            {/* Bottom help bar */}
            <div className="flex flex-col items-start justify-between gap-4 rounded-[12px] border border-[var(--line)] bg-[var(--surface)] p-6 sm:flex-row sm:items-center">
              <p className="text-[16px] font-medium text-[var(--text)]">
                Something unclear or missing?
              </p>
              <Button href={ISSUES_URL} variant="secondary" size="sm">
                Open an issue
              </Button>
            </div>
          </div>
        </div>

        {/* Right column: On this page (>= 1280px only) */}
        <aside className="hidden xl:block w-[200px] shrink-0">
          <div className="sticky top-24">
            <div className="text-[12px] font-semibold tracking-wide text-[var(--muted)]">
              On this page
            </div>
            <div className="mt-3 text-[13px] font-medium text-[var(--text)]">
              {currentSectionMeta.title}
            </div>
            {currentSectionMeta.subsections.length > 0 ? (
              <ul className="mt-2.5 space-y-2 border-l border-[var(--line)] pl-3">
                {currentSectionMeta.subsections.map((sub) => (
                  <li key={sub.id}>
                    <a
                      href={`#${sub.id}`}
                      onClick={(e) => {
                        e.preventDefault();
                        window.history.replaceState(null, '', `#${sub.id}`);
                        document
                          .getElementById(sub.id)
                          ?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                      }}
                      className="block text-[13px] leading-snug text-[var(--muted)] transition-colors hover:text-[var(--accent)]"
                    >
                      {sub.title}
                    </a>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-[13px] text-[var(--muted)]">Single-topic section.</p>
            )}
          </div>
        </aside>
      </div>
    </div>
  );
}
