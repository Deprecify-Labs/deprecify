import {
  ArrowRight, Bot, Check, CircleDot, GitMerge, GitPullRequest, LayoutDashboard, MessageCircle, SquareTerminal,
} from 'lucide-react';
import type { ReactNode } from 'react';
import { Link } from 'react-router';
import { IconTile, type IconTone } from '../components/IconTile';
import { Reveal } from '../components/Reveal';
import { Tilt } from '../components/Tilt';

interface PlaceProps {
  icon: typeof Bot;
  tone: IconTone;
  title: string;
  text: string;
  to: string;
  link: string;
  wash: string;
  className?: string;
  children: ReactNode;
}

function Place({ icon, tone, title, text, to, link, wash, className = '', children }: PlaceProps) {
  return (
    <Reveal className={className}>
      <Tilt lean={4} className={`flex flex-col overflow-hidden rounded-[30px] ${wash}`}>
        <div className="p-7 pb-5 sm:p-9 sm:pb-6">
          <IconTile icon={icon} tone={tone} />
          <h3 className="type-h3 mt-5 !text-[25px]">{title}</h3>
          <p className="mt-2 max-w-[430px] text-[16px] leading-[1.5] text-[#46547d]">{text}</p>
          <Link to={to} className="mt-3 inline-flex items-center gap-1.5 text-[15px] font-medium text-[var(--accent-deep)] underline-offset-4 hover:underline">
            {link} <ArrowRight size={16} aria-hidden="true" />
          </Link>
        </div>
        <div className="pop mt-auto">{children}</div>
      </Tilt>
    </Reveal>
  );
}

const bubble = 'rounded-[18px] px-4 py-3 text-[14px] leading-[1.45] shadow-[var(--lift)]';

/** The four ways in, each shown as what you'd actually see there. */
export function Places() {
  return (
    <section className="section-pad !pt-6" aria-labelledby="places-title">
      <div className="container-page">
        <Reveal>
          <h2 id="places-title" className="type-h2 max-w-[640px]">Works where your code already is.</h2>
        </Reveal>
        <div className="mt-10 grid grid-cols-1 gap-5 lg:grid-cols-12">
          <Place
            className="lg:col-span-7" icon={LayoutDashboard} tone="blue" title="On your machine, as a dashboard"
            text="Every API by risk, a deadline timeline, and the code at each place. It never leaves your computer."
            to="/docs#dashboard" link="Open the dashboard" wash="bg-[linear-gradient(150deg,#dfe9ff,#eef4ff_55%,#f8f1ff)]"
          >
            <img
              src="/dashboard.webp" width={1640} height={959} loading="lazy"
              alt="The Deprecify dashboard for langchain4j-examples: four deprecations past their sunset, one due within 30 days, and a tower with a block for each."
              className="ml-7 block w-[calc(100%+40px)] max-w-none rounded-tl-[18px] border border-white shadow-[var(--lift-high)] sm:ml-9"
            />
          </Place>

          <Place
            className="lg:col-span-5" icon={GitPullRequest} tone="amber" title="In GitHub, as a pull request"
            text="Comments on your PRs, and opens one per migration with the test results."
            to="/docs#github-action" link="Set up the Action" wash="bg-[linear-gradient(150deg,#fff3d9,#ffe6d3_60%,#ffdcd0)]"
          >
            <div className="mx-7 mb-8 rounded-[20px] bg-white p-5 shadow-[var(--lift-high)] sm:mx-9" aria-label="Example pull request">
              <div className="flex items-start gap-3">
                <CircleDot size={20} className="mt-0.5 shrink-0 text-[var(--ok)]" aria-hidden="true" />
                <div>
                  <p className="m-0 text-[15px] leading-snug font-semibold">Deprecify: openai 0.x to 1.x</p>
                  <p className="m-0 mt-0.5 font-mono text-[12px] text-[var(--muted)]">deprecify/openai-python-v1</p>
                </div>
              </div>
              <ul className="m-0 mt-4 list-none space-y-2 border-t border-[var(--line)] p-0 pt-4 text-[14px]">
                <li className="flex items-center gap-2"><Check size={16} className="text-[var(--ok)]" aria-hidden="true" /> <code>app.py</code> <span className="ml-auto text-[var(--ok)]">verified</span></li>
                <li className="flex items-center gap-2"><Check size={16} className="text-[var(--ok)]" aria-hidden="true" /> <code>requirements.txt</code> <span className="ml-auto text-[var(--ok)]">verified</span></li>
              </ul>
              <p className="m-0 mt-4 flex items-center gap-2 rounded-xl bg-[var(--surface-2)] px-3 py-2.5 text-[13px] text-[var(--muted)]"><GitMerge size={16} aria-hidden="true" /> Waiting for you. It never merges itself.</p>
            </div>
          </Place>

          <Place
            className="lg:col-span-5" icon={Bot} tone="coral" title="In your AI assistant"
            text="Claude Code, Codex, Cursor or Antigravity can ask before writing a retired model or call."
            to="/docs#mcp" link="Connect an assistant" wash="bg-[linear-gradient(150deg,#ffe8e2,#fff0e6_55%,#fff8ea)]"
          >
            <div className="space-y-3 px-7 pb-8 sm:px-9" aria-label="Example conversation">
              <p className={`${bubble} m-0 ml-auto w-fit bg-[var(--text)] text-white`}>Add a summariser with gpt-4o</p>
              <p className={`${bubble} m-0 flex w-fit items-center gap-2 bg-white/80 font-mono !text-[12.5px] text-[var(--info)]`}><MessageCircle size={15} aria-hidden="true" /> is_retired(&quot;gpt-4o&quot;)</p>
              <p className={`${bubble} m-0 max-w-[330px] bg-white`}>gpt-4o shuts down on 14 January 2027. OpenAI names <b>gpt-6-luna</b> as its replacement, so I&apos;ll use that.</p>
            </div>
          </Place>

          <Place
            className="lg:col-span-7" icon={SquareTerminal} tone="green" title="In your terminal and CI"
            text="One command, and an exit code that fails the build when something is overdue."
            to="/docs#check" link="See the commands" wash="bg-[linear-gradient(150deg,#dcf7ec,#e8f6f6_50%,#e6eeff)]"
          >
            <pre className="m-0 mx-7 mb-8 overflow-x-auto rounded-[20px] bg-white p-5 text-[13px] leading-[1.75] shadow-[var(--lift-high)] sm:mx-9"><code>
              <span className="text-[var(--muted)]">$ </span><b>deprecify check . --fail-on overdue</b>{'\n'}
              <span className="text-[var(--overdue)]">{'OVERDUE (1)\n  ✖ '}</span>{'Module-level API classes such as openai.ChatCompletion\n    were removed in openai 1.0\n'}
              <span className="text-[var(--muted)]">{'    Replace with: client.chat.completions.create(...)\n'}</span>
              {'      app.py:7  openai.ChatCompletion.create\n'}
              <span className="text-[var(--muted)]"># exit code 1</span>
            </code></pre>
          </Place>
        </div>
      </div>
    </section>
  );
}
