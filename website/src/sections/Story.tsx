import { useRef, useState, type ReactNode } from 'react';
import {
  CalendarClock, Check, GitPullRequest, ScanSearch, ShieldCheck, Wand2, type LucideIcon,
} from 'lucide-react';
import { AnimatePresence, motion, useMotionValueEvent, useScroll } from 'motion/react';
import { IconTile, type IconTone } from '../components/IconTile';
import { TowerCanvas, type TowerHandle } from '../components/TowerCanvas';
import { BACK_CALLS, FRONT_CALLS, statusOn } from '../three/blocks';

const CALLS = [...FRONT_CALLS, ...BACK_CALLS];
const COUNT = (status: string) => CALLS.filter((c) => statusOn(c, new Date()) === status).length;

interface Step {
  id: string;
  title: string;
  text: string;
  icon: LucideIcon;
  tone: IconTone;
  aside: ReactNode;
}

const chip = 'inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-[14px] font-medium';

const STEPS: Step[] = [
  {
    id: 'scan', title: 'Scan', icon: ScanSearch, tone: 'sky',
    text: 'Reads your code without running it, and finds every SDK and HTTP call.',
    aside: <span className={`${chip} bg-[#e6eeff] text-[var(--info)]`}>{CALLS.length} API calls found</span>,
  },
  {
    id: 'check', title: 'Check', icon: CalendarClock, tone: 'coral',
    text: 'Compares them with sourced shutdown dates and the versions you pin.',
    aside: (
      <>
        <span className={`${chip} bg-[#ffe6e3] text-[var(--overdue)]`}>{COUNT('overdue')} past their sunset</span>
        {COUNT('soon') > 0 && <span className={`${chip} bg-[#fff0d2] text-[var(--soon)]`}>{COUNT('soon')} coming up</span>}
      </>
    ),
  },
  {
    id: 'migrate', title: 'Migrate', icon: Wand2, tone: 'blue',
    text: 'Tested recipes rewrite the old calls and keep your formatting and comments.',
    aside: <code className={`${chip} bg-[#e6eeff] !font-mono text-[13px] text-[var(--info)]`}>deprecify migrate --apply</code>,
  },
  {
    id: 'verify', title: 'Verify', icon: ShieldCheck, tone: 'green',
    text: 'Shakes the tower: your tests run before and after, in Docker, offline.',
    aside: <span className={`${chip} bg-[#dcf6ec] text-[var(--ok)]`}><Check size={15} /> A change that breaks a test is left out</span>,
  },
  {
    id: 'pull-request', title: 'Pull request', icon: GitPullRequest, tone: 'amber',
    text: 'The GitHub Action opens it with the evidence. Merging is always your call.',
    aside: <span className={`${chip} bg-[#fff0d2] text-[var(--soon)]`}><GitPullRequest size={15} /> Never merges on its own</span>,
  },
];

/** The tower again, scrubbed by the scroll: one screen for each thing Deprecify does. */
export function Story() {
  const track = useRef<HTMLDivElement>(null);
  const tower = useRef<TowerHandle>(null);
  const [active, setActive] = useState(0);
  const { scrollYProgress } = useScroll({ target: track, offset: ['start start', 'end end'] });

  useMotionValueEvent(scrollYProgress, 'change', (value) => {
    const progress = value * STEPS.length;
    tower.current?.setProgress(progress);
    setActive(Math.min(STEPS.length - 1, Math.floor(progress)));
  });

  const goTo = (index: number) => {
    const box = track.current;
    if (!box) return;
    const room = box.offsetHeight - window.innerHeight;
    const top = box.getBoundingClientRect().top + window.scrollY;
    window.scrollTo({ top: top + room * ((index + 0.55) / STEPS.length) });
  };

  return (
    <section ref={track} className="relative h-[430vh]" aria-labelledby="story-title">
      <div className="sticky top-0 flex h-[100svh] items-center overflow-clip pt-[76px]">
        <div className="container-page grid w-full items-center gap-4 lg:grid-cols-[0.82fr_1.18fr] lg:gap-14">
          <div className="order-2 lg:order-1">
            <h2 id="story-title" className="type-h2 hidden lg:block">Swap the block. Keep the tower.</h2>
            <ol className="m-0 list-none p-0 lg:mt-8">
              {STEPS.map((step, index) => {
                const on = index === active;
                return (
                  <li key={step.id} className={on ? '' : 'hidden lg:block'}>
                    <button
                      type="button"
                      onClick={() => goTo(index)}
                      aria-current={on ? 'step' : undefined}
                      className="flex w-full cursor-pointer items-start gap-4 rounded-2xl py-2.5 text-left"
                    >
                      <span className={`transition-all duration-300 ${on ? '' : 'scale-[0.82] opacity-45 saturate-50'}`}>
                        <IconTile icon={step.icon} tone={step.tone} small />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className={`font-[family-name:var(--font-display)] block text-[25px] leading-[40px] font-semibold tracking-[-0.02em] transition-colors duration-300 ${on ? 'text-[var(--text)]' : 'text-[#7c88a6]'}`}>
                          {step.title}
                        </span>
                        <AnimatePresence initial={false}>
                          {on && (
                            <motion.span
                              initial={{ height: 0, opacity: 0 }}
                              animate={{ height: 'auto', opacity: 1 }}
                              exit={{ height: 0, opacity: 0 }}
                              transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
                              className="block overflow-hidden"
                            >
                              <span className="block max-w-[400px] text-[17px] leading-[1.5] text-[var(--muted)]">{step.text}</span>
                              <span className="flex flex-wrap gap-2 pt-3 pb-1">{step.aside}</span>
                            </motion.span>
                          )}
                        </AnimatePresence>
                      </span>
                    </button>
                  </li>
                );
              })}
            </ol>
            <div className="mt-3 flex gap-1.5 lg:hidden" aria-hidden="true">
              {STEPS.map((step, index) => (
                <span key={step.id} className={`h-1.5 flex-1 rounded-full transition-colors ${index <= active ? 'bg-[var(--accent)]' : 'bg-[var(--line)]'}`} />
              ))}
            </div>
          </div>
          <div className="order-1 lg:order-2">
            <h2 className="type-h2 mb-4 lg:hidden" aria-hidden="true">Swap the block. Keep the tower.</h2>
            <div className="relative overflow-hidden rounded-[32px] bg-[linear-gradient(165deg,#e3edff_0%,#eef2ff_38%,#ffeadb_78%,#ffd9c2_100%)]">
              <TowerCanvas
                ref={tower}
                mode="story"
                label={`The tower during the ${STEPS[active].title.toLowerCase()} step. ${STEPS[active].text}`}
                className="h-[42svh] w-full lg:h-[min(660px,74svh)]"
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
