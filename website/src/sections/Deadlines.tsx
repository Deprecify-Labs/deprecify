import { useMemo, useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { STATS } from '../config';
import deadlines from '../content/deadlines.json';
import { Reveal } from '../components/Reveal';

const DAY = 86_400_000;
const at = (iso: string) => Date.parse(`${iso}T00:00:00Z`);
const show = (ms: number, options: Intl.DateTimeFormatOptions = { day: 'numeric', month: 'long', year: 'numeric' }) =>
  new Date(ms).toLocaleDateString('en-GB', { ...options, timeZone: 'UTC' });

const START = at('2025-01-01');
const END = at('2027-07-01');
const DAYS = (END - START) / DAY;
const NOW = Math.floor(Date.now() / DAY) * DAY;
const TODAY = Math.min(DAYS, Math.max(0, (NOW - START) / DAY));

const ENTRIES = deadlines.map((entry, index) => ({ ...entry, index, time: at(entry.date) }));
const MONTHS = Array.from({ length: 30 }, (_, i) => {
  const from = Date.UTC(2025, i, 1);
  const to = Date.UTC(2025, i + 1, 1);
  return { from, entries: ENTRIES.filter((e) => e.time >= from && e.time < to) };
});

type Kind = 'past' | 'near' | 'next' | 'later';
const kindOf = (time: number, sun: number): Kind => {
  const left = (time - sun) / DAY;
  return left <= 0 ? 'past' : left <= 30 ? 'near' : left <= 90 ? 'next' : 'later';
};

const LEGEND: { kind: Kind; label: string }[] = [
  { kind: 'past', label: 'past its sunset' },
  { kind: 'near', label: 'within 30 days' },
  { kind: 'next', label: 'within 90 days' },
  { kind: 'later', label: 'later' },
];

/** Drag the sun to a date and see what has stopped working by then: `check --as-of`. */
export function Deadlines() {
  const [offset, setOffset] = useState(TODAY);
  const [picked, setPicked] = useState<number | null>(null);
  const sun = START + offset * DAY;
  const counts = useMemo(() => {
    const tally = { past: 0, near: 0, next: 0, later: 0 };
    for (const entry of ENTRIES) tally[kindOf(entry.time, sun)] += 1;
    return tally;
  }, [sun]);
  const upcoming = ENTRIES.find((e) => e.time > sun) ?? ENTRIES[ENTRIES.length - 1];
  const entry = picked === null ? upcoming : ENTRIES[picked];
  const left = Math.round((entry.time - sun) / DAY);
  const part = (offset / DAYS) * 100;

  return (
    <section className="section-pad" aria-labelledby="deadlines-title">
      <div className="container-page">
        <Reveal className="max-w-[760px]">
          <h2 id="deadlines-title" className="type-h2">Every block here is a real shutdown. Drag the sun.</h2>
        </Reveal>

        <div className="surface-card mt-10 overflow-hidden !rounded-[32px]">
          <div className="grid gap-x-10 gap-y-6 px-6 pt-7 sm:px-10 sm:pt-9 lg:grid-cols-[auto_1fr]">
            <div>
              <p className="m-0 text-[15px] text-[var(--muted)]">{Math.abs(sun - NOW) < DAY ? 'Today' : 'On'}</p>
              <p className="font-[family-name:var(--font-display)] m-0 text-[clamp(28px,3.4vw,42px)] leading-tight font-semibold tracking-[-0.03em] whitespace-nowrap tabular-nums">{show(sun)}</p>
            </div>
            <ul className="m-0 flex list-none flex-wrap items-end gap-x-8 gap-y-3 p-0 lg:justify-end">
              {LEGEND.map(({ kind, label }) => (
                <li key={kind} className="flex items-center gap-2.5">
                  <span className={`sunset-cube cube-${kind} !w-[15px] !transform-none`} aria-hidden="true" />
                  <span className="text-[15px] text-[var(--muted)]">
                    <b className="text-[19px] font-semibold text-[var(--text)] tabular-nums">{counts[kind]}</b> {label}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <div className="px-4 pt-6 sm:px-10">
            <div>
              <div className="relative grid h-[150px] grid-cols-[repeat(30,minmax(0,1fr))] items-end gap-x-[2px] px-[23px] sm:h-[200px] sm:gap-x-[4px] lg:h-[236px] lg:gap-x-[5px]">
                <div
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-y-0 left-0 rounded-l-2xl bg-[linear-gradient(90deg,rgba(255,236,224,0)_0%,rgba(255,196,160,0.5)_100%)]"
                  style={{ width: `calc(23px + (100% - 46px) * ${part / 100})` }}
                />
                {MONTHS.map((month) => (
                  <div key={month.from} className="relative flex h-full flex-col-reverse items-center gap-[2px] sm:gap-[3px] lg:gap-[4px]">
                    {month.entries.map((e) => (
                      <button
                        key={e.index}
                        type="button"
                        tabIndex={-1}
                        data-on={entry.index === e.index}
                        onPointerEnter={() => setPicked(e.index)}
                        onClick={() => setPicked(e.index)}
                        aria-label={`${e.title}, ${show(e.time)}`}
                        className={`sunset-cube relative cube-${kindOf(e.time, sun)}`}
                      />
                    ))}
                  </div>
                ))}
              </div>
              <input
                type="range"
                className="sun-slider"
                min={0}
                max={DAYS}
                step={1}
                value={offset}
                onChange={(event) => {
                  setOffset(Number(event.target.value));
                  setPicked(null);
                }}
                aria-label="Date to check"
                aria-valuetext={`${show(sun)}: ${counts.past} shut down, ${counts.near} more within 30 days`}
                style={{ ['--track' as string]: `linear-gradient(90deg, #ffb59c, #ff7a4d ${part}%, #dbe6ff ${part}%)` }}
              />
              <div className="relative h-6 text-[13px] text-[var(--muted)]" aria-hidden="true">
                <span className="absolute left-[23px]">2025</span><span className="absolute left-[40.4%]">2026</span><span className="absolute left-[79%]">2027</span>
              </div>
            </div>
          </div>

          <div className="mt-4 flex flex-col gap-4 border-t border-[var(--line)] bg-[linear-gradient(90deg,#f4f8ff,#fff6ef)] px-6 py-5 sm:flex-row sm:items-center sm:justify-between sm:px-10">
            <p className="m-0 min-h-[50px] text-[16px] leading-[1.5]" aria-live="polite">
              <b className="block font-semibold">{entry.title}</b>
              <span className="text-[var(--muted)]">
                {entry.api} · {show(entry.time)} · {left > 1 ? `${left} days to go` : left === 1 ? 'the next day' : left === 0 ? 'that day' : `${-left} days earlier`}
              </span>
            </p>
            <a href={entry.source} target="_blank" rel="noopener noreferrer" className="inline-flex shrink-0 items-center gap-1.5 text-[15px] font-medium text-[var(--accent)] underline-offset-4 hover:underline">
              Read the provider&apos;s notice <ArrowUpRight size={16} aria-hidden="true" />
            </a>
          </div>
        </div>
        <p className="mt-4 text-[14px] text-[var(--muted)]">
          {ENTRIES.length} dated entries since January 2025, of the {STATS.deprecations} Deprecify knows. Your own report lists only what your code uses:{' '}
          <code className="inline-code">deprecify check --as-of 2027-03-01</code>
        </p>
      </div>
    </section>
  );
}
