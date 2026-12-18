import { useEffect, useRef, useState } from 'react';
import { BrainCircuit, CalendarX2, PlugZap, Wand2 } from 'lucide-react';
import { useInView, useReducedMotion } from 'motion/react';
import { INSTALL_COMMAND, KNOWS_URL, STATS, STATS_AS_OF_TEXT } from '../config';
import { COMPARISON_ROWS, HOME_FAQS } from '../content/home';
import { usePageMeta } from '../hooks/usePageMeta';
import { Button } from '../components/Button';
import { ComparisonTable } from '../components/ComparisonTable';
import { CopyCommand } from '../components/CopyCommand';
import { FAQ } from '../components/FAQ';
import { IconTile } from '../components/IconTile';
import { Reveal } from '../components/Reveal';
import { Deadlines } from '../sections/Deadlines';
import { Hero } from '../sections/Hero';
import { Places } from '../sections/Places';
import { Proof, ProviderBand } from '../sections/Proof';
import { Recipes } from '../sections/Recipes';
import { Story } from '../sections/Story';

function CountUp({ to }: { to: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const seen = useInView(ref, { once: true });
  const still = useReducedMotion();
  const [shown, setShown] = useState(to);

  useEffect(() => {
    if (!seen || still) return;
    const start = performance.now();
    let frame = 0;
    const tick = (now: number) => {
      const part = Math.min(1, (now - start) / 900);
      setShown(Math.round(to * (1 - (1 - part) ** 3)));
      if (part < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(frame);
      setShown(to);
    };
  }, [seen, still, to]);

  return <span ref={ref} className="tabular-nums">{shown}</span>;
}

const NUMBERS = [
  { icon: PlugZap, tone: 'sky', value: STATS.providers, label: 'APIs recognised' },
  { icon: CalendarX2, tone: 'coral', value: STATS.deprecations, label: 'sourced deprecations' },
  { icon: BrainCircuit, tone: 'amber', value: STATS.retiredModels, label: 'retired AI models' },
  { icon: Wand2, tone: 'blue', value: STATS.recipes, label: 'tested recipes' },
] as const;

export default function Home() {
  usePageMeta(
    'Deprecify: catch API changes before they break your app',
    'Open-source tool that finds retired API calls, AI models and SDKs in Python, JavaScript/TypeScript and Java code, rewrites the common cases with tested recipes, and checks each change with your tests.',
  );

  return (
    <div>
      <Hero />

      <section aria-label="Deprecify in numbers" className="relative z-10 -mt-6">
        <div className="container-page">
          <dl className="m-0 grid grid-cols-2 gap-x-4 gap-y-8 lg:grid-cols-4">
            {NUMBERS.map((item) => (
              <div key={item.label} className="flex flex-col gap-4 sm:flex-row sm:items-center">
                <IconTile icon={item.icon} tone={item.tone} />
                <div className="flex flex-col-reverse">
                  <dt className="text-[15px] text-[var(--muted)]">{item.label}</dt>
                  <dd className="font-[family-name:var(--font-display)] m-0 text-[40px] leading-none font-semibold tracking-[-0.03em]"><CountUp to={item.value} /></dd>
                </div>
              </div>
            ))}
          </dl>
          <p className="mt-6 text-[14px] text-[var(--muted)]">
            Counted from Deprecify&apos;s own data on {STATS_AS_OF_TEXT}.{' '}
            <a href={KNOWS_URL} target="_blank" rel="noopener noreferrer">What these cover</a>
          </p>
        </div>
      </section>

      <Story />
      <Deadlines />
      <Recipes />
      <Places />
      <Proof />
      <ProviderBand />

      <section className="pb-20 lg:pb-28" aria-labelledby="compare-title">
        <div className="container-page">
          <Reveal><h2 id="compare-title" className="type-h2 max-w-[640px]">Where it fits with the tools you have.</h2></Reveal>
          <Reveal className="mt-9"><ComparisonTable rows={COMPARISON_ROWS} /></Reveal>
        </div>
      </section>

      <section className="pb-20 lg:pb-28" aria-labelledby="faq-title">
        <div className="container-page grid gap-8 lg:grid-cols-[0.7fr_1.3fr]">
          <Reveal><h2 id="faq-title" className="type-h2">Questions</h2></Reveal>
          <Reveal><FAQ items={HOME_FAQS} /></Reveal>
        </div>
      </section>

      <section className="sky sky-short" aria-labelledby="start-title">
        <div aria-hidden="true" className="sun bottom-[-190px] left-1/2 h-[380px] w-[380px] -translate-x-1/2" />
        <div className="container-page pt-28 pb-44 text-center">
          <Reveal>
            <h2 id="start-title" className="type-h1 mx-auto max-w-[820px]">Fix it before the sunset.</h2>
            <p className="mx-auto mt-5 max-w-[430px] text-[19px] leading-[1.5] text-[#34426b]">Your first report takes one install and one command.</p>
            <div className="mx-auto mt-8 flex max-w-[560px] flex-col items-center justify-center gap-3 sm:flex-row">
              <CopyCommand command={INSTALL_COMMAND} className="w-full sm:w-[330px]" />
              <Button to="/docs#install" variant="primary" className="!h-[52px] !px-6 !text-[17px]">Read the docs</Button>
            </div>
          </Reveal>
        </div>
      </section>
    </div>
  );
}
