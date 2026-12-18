import { useRef, useState } from 'react';
import { RotateCcw, Wand2 } from 'lucide-react';
import { useInView, useReducedMotion } from 'motion/react';
import { useEffect } from 'react';
import { OTHER_RECIPES, RECIPE_DEMOS } from '../content/recipes';
import { Reveal } from '../components/Reveal';

/** Old lines turn over into new ones, like the blocks of the tower. */
export function Recipes() {
  const panel = useRef<HTMLDivElement>(null);
  const seen = useInView(panel, { once: true, amount: 0.6 });
  const still = useReducedMotion();
  const [chosen, setChosen] = useState(0);
  const [fixed, setFixed] = useState(false);
  const demo = RECIPE_DEMOS[chosen];

  // Show the old code for a moment, then migrate it, when it first appears or is chosen.
  useEffect(() => {
    if (!seen) return;
    const timer = window.setTimeout(() => setFixed(true), still ? 0 : 1100);
    return () => window.clearTimeout(timer);
  }, [seen, chosen, still]);

  const choose = (index: number) => {
    setFixed(false);
    setChosen(index);
  };

  // Tabs, as screen readers announce them: arrows move between recipes, Home and End jump,
  // and only the chosen one is a Tab stop, so one Tab moves past the list.
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);
  const onKeyDown = (event: React.KeyboardEvent) => {
    const last = RECIPE_DEMOS.length - 1;
    const next = { ArrowRight: chosen + 1, ArrowDown: chosen + 1, ArrowLeft: chosen - 1, ArrowUp: chosen - 1, Home: 0, End: last }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    const index = (next + last + 1) % (last + 1);
    choose(index);
    tabs.current[index]?.focus();
  };

  return (
    <section className="section-pad !pt-6" aria-labelledby="recipes-title">
      <div className="container-page">
        <Reveal className="flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
          <h2 id="recipes-title" className="type-h2 max-w-[620px]">It rewrites the code, not just the version number.</h2>
          <p className="m-0 max-w-[360px] text-[17px] leading-[1.55] text-[var(--muted)]">
            Real output from six of the eight recipes. Pick one and watch the lines turn over.
          </p>
        </Reveal>

        <div ref={panel} className="mt-10 grid grid-cols-1 gap-4 lg:grid-cols-[270px_minmax(0,1fr)] lg:gap-6">
          <div role="tablist" aria-label="Recipes" onKeyDown={onKeyDown} className="flex gap-2 overflow-x-auto pb-1 lg:flex-col lg:overflow-visible">
            {RECIPE_DEMOS.map((recipe, index) => (
              <button
                key={recipe.id}
                type="button"
                role="tab"
                ref={(button) => { tabs.current[index] = button; }}
                id={`recipe-${recipe.id}`}
                tabIndex={index === chosen ? 0 : -1}
                aria-selected={index === chosen}
                aria-controls="recipe-panel"
                onClick={() => choose(index)}
                className={`shrink-0 cursor-pointer rounded-2xl border px-4 py-3 text-left transition-all duration-200 ${
                  index === chosen
                    ? 'border-transparent bg-[linear-gradient(120deg,#e3ecff,#ffe9da)] shadow-[var(--lift)]'
                    : 'border-[var(--line)] bg-white hover:border-[#b9ccf8]'
                }`}
              >
                <span className="block text-[16px] font-semibold text-[var(--text)]">{recipe.name}</span>
                <span className="block text-[14px] text-[var(--muted)]">{recipe.summary}</span>
              </button>
            ))}
          </div>

          <div
            id="recipe-panel"
            role="tabpanel"
            aria-labelledby={`recipe-${demo.id}`}
            className="flex min-w-0 flex-col rounded-[28px] bg-[linear-gradient(140deg,#dfe9ff_0%,#eef0ff_42%,#ffe4d2_100%)] p-3 sm:p-5"
          >
            <div className="flex flex-wrap items-center justify-between gap-3 px-2 pb-3 sm:pb-4">
              <code className="text-[14px] text-[var(--text)]">{demo.id}</code>
              <button
                type="button"
                onClick={() => setFixed((now) => !now)}
                className="inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-[var(--text)] px-4 py-2 text-[14px] font-medium text-white transition-colors hover:bg-[var(--accent)]"
              >
                {fixed ? <RotateCcw size={15} aria-hidden="true" /> : <Wand2 size={15} aria-hidden="true" />}
                {fixed ? 'Show the old code' : 'Migrate'}
              </button>
            </div>
            <div className="flex-1 overflow-x-auto rounded-[20px] bg-white/75 p-3 sm:p-4">
              <div className="min-w-[690px] space-y-1.5 [perspective:900px]" aria-live="polite">
                {demo.lines.map(([before, after], index) =>
                  after === null ? (
                    <div key={`${demo.id}-${before}`} className="flip-line">
                      <span className="flip-face text-[var(--muted)]">{before}</span>
                    </div>
                  ) : (
                    <div
                      key={`${demo.id}-${before}`}
                      className="flip-line"
                      data-fixed={fixed}
                      style={{ transitionDelay: `${index * 90}ms` }}
                    >
                      <span className="flip-face bg-[#ffe1dd] text-[#a3132a]" aria-hidden={fixed}>{before}</span>
                      <span className="flip-face flip-face-back bg-[#dce7ff] text-[#143bc0]" aria-hidden={!fixed}>{after}</span>
                    </div>
                  ),
                )}
              </div>
            </div>
          </div>
        </div>
        <p className="mt-4 text-[14px] text-[var(--muted)]">
          Also built in: {OTHER_RECIPES.map((r, i) => (
            <span key={r.id}>{i > 0 && ', and '}<code className="inline-code">{r.id}</code> ({r.text})</span>
          ))}. What a recipe can&apos;t move safely, it leaves and tells you.
        </p>
      </div>
    </section>
  );
}
