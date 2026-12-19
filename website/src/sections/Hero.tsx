import { useRef, useState } from 'react';
import { ArrowRight, Github, RotateCcw, Wand2 } from 'lucide-react';
import { Link } from 'react-router';
import { motion, useReducedMotion, useScroll, useTransform } from 'motion/react';
import { INSTALL_COMMAND, REPO_URL } from '../config';
import { Button } from '../components/Button';
import { CopyCommand } from '../components/CopyCommand';
import { TowerCanvas, type TowerHandle } from '../components/TowerCanvas';
import type { HoverInfo } from '../three/tower';

const day = (iso: string) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', {
    day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
  });

function Tooltip({ info }: { info: HoverInfo }) {
  const { call, status } = info;
  return (
    <div
      className="pointer-events-none absolute z-10 w-max max-w-[260px] -translate-x-1/2 -translate-y-[calc(100%+34px)] rounded-2xl border border-white bg-white/95 px-4 py-3 text-[13px] leading-snug shadow-[var(--lift-high)]"
      style={{ left: info.x, top: info.y }}
    >
      {call.fix ? (
        <>
          <strong className="block text-[14px] text-[var(--text)]">
            {call.fix.api}: {call.fix.what}
          </strong>
          <span className={status === 'soon' ? 'text-[var(--soon)]' : status === 'fixed' ? 'text-[var(--ok)]' : 'text-[var(--overdue)]'}>
            {status === 'fixed' ? 'Replaced' : day(call.fix.date)}
          </span>
          {status !== 'fixed' && <span className="text-[var(--muted)]"> · click to replace it</span>}
        </>
      ) : (
        <span className="text-[var(--muted)]">Nothing due. This block stays.</span>
      )}
    </div>
  );
}

export function Hero() {
  const section = useRef<HTMLElement>(null);
  const tower = useRef<TowerHandle>(null);
  const still = useReducedMotion();
  const [hover, setHover] = useState<HoverInfo | null>(null);
  const [waiting, setWaiting] = useState<number | null>(null);
  const { scrollYProgress } = useScroll({ target: section, offset: ['start start', 'end start'] });
  const sunset = useTransform(scrollYProgress, [0, 1], [0, still ? 0 : 420]);
  const drift = useTransform(scrollYProgress, [0, 1], [0, still ? 0 : 130]);
  const rise = useTransform(scrollYProgress, [0, 1], [0, still ? 0 : -70]);

  return (
    <section ref={section} className="sky -mt-[76px] pt-[76px]">
      <motion.div
        aria-hidden="true"
        style={{ y: sunset }}
        className="sun top-[130px] right-[12%] hidden h-[500px] w-[500px] lg:block"
      />
      <motion.div aria-hidden="true" style={{ y: drift }} className="haze bottom-[120px] h-[150px] bg-white/70" />
      <motion.div aria-hidden="true" style={{ y: rise }} className="haze -bottom-[70px] h-[190px] bg-white" />

      <div className="container-page grid items-center gap-6 pt-10 pb-16 lg:min-h-[min(820px,calc(100svh-76px))] lg:grid-cols-[1.02fr_1fr] lg:gap-0 lg:pt-4 lg:pb-24">
        <div className="relative z-10">
          <h1 className="type-h1">
            Catch API changes <span className="sunset-text">before they break</span> your app.
          </h1>
          <p className="mt-6 max-w-[490px] text-[19px] leading-[1.55] text-[#34426b]">
            Deprecify finds the retired calls, models and SDKs in your code, rewrites the common
            cases, and checks each change with your own tests.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Button to="/docs#install" variant="primary" className="!h-[52px] !px-6 !text-[17px]">
              Get started <ArrowRight className="h-[18px] w-[18px]" aria-hidden="true" />
            </Button>
            <Button href={REPO_URL} variant="secondary" hideExternalIcon className="!h-[52px] !px-6 !text-[17px]">
              <Github className="h-[18px] w-[18px]" aria-hidden="true" /> GitHub
            </Button>
          </div>
          <CopyCommand command={INSTALL_COMMAND} className="mt-6 max-w-[360px]" />
          <p className="mt-3 text-[14px] text-[#46547d]">Free and open source, for Python, JS/TS and Java. <Link to="/docs#install-no-pipx" className="underline underline-offset-2">No pipx?</Link></p>
        </div>

        <div className="relative">
          <div aria-hidden="true" className="sun top-[40px] left-1/2 !z-0 h-[290px] w-[290px] -translate-x-1/2 sm:h-[400px] sm:w-[400px] lg:hidden" />
          <TowerCanvas
            ref={tower}
            mode="hero"
            onHover={setHover}
            onCount={setWaiting}
            label="A tower of blocks, each one an API call. Some are past their shutdown date and glow red; replacing them turns them blue, and the tower stays up."
            className="h-[430px] w-full sm:h-[540px] lg:h-[680px] lg:w-[112%] lg:-ml-[6%]"
          />
          {hover && <Tooltip info={hover} />}
          <div className="relative z-10 -mt-6 flex justify-center lg:-mt-10" aria-live="polite">
            {waiting !== null && (
              <div className="flex items-center gap-3 rounded-full border border-white bg-white/90 py-2 pr-2 pl-5 text-[14px] font-medium text-[var(--text)] shadow-[var(--lift)]">
                {waiting > 0 ? `${waiting} blocks need replacing` : 'All replaced, and still standing'}
                <button
                  type="button"
                  onClick={() => (waiting > 0 ? tower.current?.fixNext() : tower.current?.reset())}
                  className="inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-[var(--text)] px-4 py-2 text-[14px] font-medium text-white transition-colors hover:bg-[var(--accent)]"
                >
                  {waiting > 0 ? <Wand2 size={15} aria-hidden="true" /> : <RotateCcw size={15} aria-hidden="true" />}
                  {waiting > 0 ? 'Replace one' : 'Start again'}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
