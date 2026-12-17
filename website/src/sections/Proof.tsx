import { useRef } from 'react';
import { ArrowUpRight, FileCode2, FlaskConical, KeyRound, PackageCheck, WifiOff, Box, ArrowRight } from 'lucide-react';
import { useInView } from 'motion/react';
import { Link } from 'react-router';
import { BENCHMARK_URL, STATS } from '../config';
import { IconTile, type IconTone } from '../components/IconTile';
import { Reveal } from '../components/Reveal';

const SAMPLED = 340;
const WRONG = new Set([88, 203, 291]); // where the 3 wrong ones sit in the picture is decoration

/** 340 sampled uses, 337 right: drawn one by one, with the 3 mistakes left in. */
function Sample() {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { once: true, amount: 0.3 });
  return (
    <div
      ref={ref}
      role="img"
      aria-label="340 squares, one for each result that was reviewed. 337 are green and 3 are red."
      className="grid grid-cols-[repeat(20,1fr)] gap-[5px] sm:grid-cols-[repeat(34,1fr)]"
    >
      {Array.from({ length: SAMPLED }, (_, i) => (
        <span
          key={i}
          className="aspect-square rounded-[4px] transition-all duration-500"
          style={{
            background: WRONG.has(i) ? 'linear-gradient(150deg,#ff8f76,#f53d45)' : 'linear-gradient(150deg,#7be3bd,#12a878)',
            opacity: seen ? 1 : 0,
            transform: seen ? (WRONG.has(i) ? 'scale(1.35) rotate(8deg)' : 'none') : 'translateY(14px) scale(0.4)',
            transitionDelay: `${(i % 34) * 12 + Math.floor(i / 34) * 22}ms`,
          }}
        />
      ))}
    </div>
  );
}

const PRIVATE: { icon: typeof Box; tone: IconTone; title: string; text: string }[] = [
  { icon: FileCode2, tone: 'blue', title: 'Reads, never runs', text: 'Your code is parsed, not imported or executed.' },
  { icon: WifiOff, tone: 'sky', title: 'Works offline', text: 'Scan and check make no network calls.' },
  { icon: Box, tone: 'green', title: 'Tests in a sandbox', text: 'Docker, no network, secrets files left out.' },
  { icon: KeyRound, tone: 'amber', title: 'AI only if you ask', text: 'Your own key, with a spending cap.' },
];

export function Proof() {
  return (
    <section className="section-pad !pt-6" aria-labelledby="proof-title">
      <div className="container-page">
        <div className="surface-card overflow-hidden !rounded-[32px]">
          <div className="grid gap-10 p-7 sm:p-12 lg:grid-cols-[1fr_1.15fr] lg:gap-16">
            <Reveal>
              <h2 id="proof-title" className="type-h2">We sampled 340 results and reviewed each one. Three were wrong.</h2>
              <p className="mt-5 max-w-[440px] text-[17px] leading-[1.55] text-[var(--muted)]">
                That&apos;s {STATS.precision} precision on {STATS.benchmarkRepos} open-source projects, with every reviewed row published, mistakes included.
              </p>
              <a href={BENCHMARK_URL} target="_blank" rel="noopener noreferrer" className="mt-5 inline-flex items-center gap-1.5 text-[16px] font-medium text-[var(--accent)] underline-offset-4 hover:underline">
                Read the benchmark <ArrowUpRight size={17} aria-hidden="true" />
              </a>
            </Reveal>
            <div className="self-center"><Sample /></div>
          </div>
          <div className="grid border-t border-[var(--line)] bg-[linear-gradient(90deg,#f1f6ff,#fff5ec)] sm:grid-cols-2 lg:grid-cols-4">
            {PRIVATE.map((item) => (
              <div key={item.title} className="flex gap-4 p-7 sm:p-8">
                <IconTile icon={item.icon} tone={item.tone} small />
                <div>
                  <h3 className="m-0 text-[17px] leading-snug font-semibold">{item.title}</h3>
                  <p className="m-0 mt-1 text-[15px] leading-[1.45] text-[var(--muted)]">{item.text}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

export function ProviderBand() {
  return (
    <section className="pb-20 lg:pb-28" aria-labelledby="providers-title">
      <div className="container-page">
        <Reveal>
          <div className="relative isolate grid items-center gap-8 overflow-hidden rounded-[32px] bg-[linear-gradient(115deg,#2b59ff_0%,#5c86ff_34%,#ffb98a_78%,#ff8158_100%)] p-8 sm:p-12 lg:grid-cols-[1.25fr_1fr]">
            <div className="text-white">
              <h2 id="providers-title" className="type-h2 !text-white">Retiring an API of your own?</h2>
              <p className="mt-4 max-w-[430px] text-[18px] leading-[1.5]">
                Ship the fix along with the notice, so customers move before the date.
              </p>
              <Link to="/providers" className="mt-7 inline-flex h-[52px] items-center gap-2 rounded-[14px] bg-white px-6 text-[17px] font-medium text-[var(--text)] transition-transform hover:-translate-y-0.5">
                For API providers <ArrowRight size={18} aria-hidden="true" />
              </Link>
            </div>
            <div className="space-y-4">
              {([
                [PackageCheck, 'coral', 'Migration kit', 'One file that finds and fixes your customers’ calls.'],
                [FlaskConical, 'blue', 'Agent check', 'See whether AI agents still use your API correctly.'],
              ] as const).map(([icon, tone, title, text], i) => (
                <div key={title} className={`flex items-center gap-4 rounded-[22px] bg-white/95 p-5 shadow-[var(--lift-high)] ${i === 0 ? 'lg:-rotate-2' : 'lg:ml-8 lg:rotate-1'}`}>
                  <IconTile icon={icon} tone={tone} />
                  <div>
                    <h3 className="m-0 text-[18px] font-semibold">{title}</h3>
                    <p className="m-0 mt-0.5 text-[15px] leading-[1.4] text-[var(--muted)]">{text}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
