import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { ArrowRight, Compass } from 'lucide-react';
import { REPO_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import { PageHero } from '../components/PageHero';
import { Badge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import { AREAS, formatDay, loadJson, topLanguages, type ExploreIndex, type RepoCard } from '../content/explore';

const MISTAKE_URL = `${REPO_URL}/issues/new?title=${encodeURIComponent('Explore: a mistake in a report')}`;

function Card({ card }: { card: RepoCard }) {
  const overdue = card.buckets.overdue ?? 0;
  const places = AREAS.filter((a) => card.places[a.id]).map((a) => `${card.places[a.id]} ${a.plural}`);
  return (
    <Link
      to={`/explore/${card.slug}`}
      className="surface-card surface-card-hover group flex h-full flex-col p-6 no-underline text-[var(--text)]"
    >
      <div className="flex items-start justify-between gap-3">
        <p className="m-0 font-mono text-[13px] text-[var(--muted)]">{card.repo.split('/')[0]}/</p>
        {card.archived && <Badge tone="neutral">Archived</Badge>}
      </div>
      <h2 className="mt-1 text-[22px] leading-tight tracking-[-0.01em]" style={{ fontWeight: 650 }}>
        {card.repo.split('/')[1]}
      </h2>
      <p className="mt-2 text-[15px] leading-[1.5] text-[var(--muted)]">{card.about}</p>
      <p className="mt-3 text-[13px] text-[var(--muted)]">{topLanguages(card.languages).join(' · ')}</p>
      <div className="mt-4 flex flex-wrap gap-2">
        {overdue > 0 && <Badge tone="overdue" dot>{overdue} overdue</Badge>}
        {card.next && <Badge tone="soon" dot>next {formatDay(card.next)}</Badge>}
        {card.deprecations === 0 && <Badge tone="ok" dot>nothing found</Badge>}
      </div>
      <p className="mt-4 text-[14px] leading-[1.5]">
        <b>{card.deprecations}</b> deprecation{card.deprecations === 1 ? '' : 's'},{' '}
        <b>{card.in_code}</b> of them in its own code.
        {places.length > 0 && <span className="text-[var(--muted)]"> Places: {places.join(', ')}.</span>}
      </p>
      <span className="mt-auto inline-flex items-center gap-1.5 pt-5 text-[15px] font-medium text-[var(--accent)]">
        See the report <ArrowRight aria-hidden="true" className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
      </span>
    </Link>
  );
}

export default function Explore() {
  usePageMeta(
    'Explore · Deprecify',
    'Deprecify run on twelve popular open-source AI projects: what each still calls that its provider has retired or will retire, line by line.',
  );
  const [index, setIndex] = useState<ExploreIndex | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    loadJson<ExploreIndex>('/explore/index.json').then(setIndex, () => setFailed(true));
  }, []);

  return (
    <div>
      <PageHero
        icon={Compass}
        tone="sky"
        title="Twelve open-source projects, checked"
        text="Deprecify run on popular AI projects, each at a pinned commit. Every place links to its line on GitHub. Most are in tests and examples, so those are counted apart from each project's own code."
      />

      <section className="section-pad pt-0">
        <div className="container-page">
          {failed && <p className="text-[var(--overdue)]">The reports couldn't be loaded. Try again in a moment.</p>}
          {!index && !failed && <p className="text-[var(--muted)]">Loading the reports…</p>}
          {index && (
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {index.repos.map((card, i) => (
                <Reveal key={card.slug} delay={Math.min(i, 6) * 0.04} className="h-full">
                  <Card card={card} />
                </Reveal>
              ))}
            </div>
          )}

          <div className="mt-14 max-w-[760px] space-y-4 text-[16px] leading-[1.65] text-[#34426b]">
            <h2 className="type-h3">How these are made</h2>
            <p>
              Each project is fetched at the commit shown on its report and checked with{' '}
              <code>deprecify check</code>, the same command you can run yourself. Nothing is copied from
              their code: the reports list file names, line numbers and the SDK calls or model IDs found.
              {index && <> Last updated {formatDay(index.updated)}; a weekly job rechecks them, and a person reviews each update before it goes live.</>}
            </p>
            <p>
              A finding means the code names something its provider has retired or announced a date for.
              It isn't always a bug: a tool may list old models on purpose, and tests often keep old names
              alive. Places in tests, examples and docs are marked so you can tell them apart.
            </p>
            <p>
              Spotted a mistake, or maintain one of these projects?{' '}
              <a href={MISTAKE_URL} target="_blank" rel="noopener noreferrer">Tell us on GitHub</a>, and it
              will be fixed or taken down.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
