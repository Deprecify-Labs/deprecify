import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router';
import { ArrowLeft, ExternalLink } from 'lucide-react';
import { REPO_URL } from '../config';
import { usePageMeta } from '../hooks/usePageMeta';
import { Badge } from '../components/Badge';
import { DeadlineTower } from '../components/DeadlineTower';
import {
  AREAS,
  BUCKETS,
  bucketTone,
  formatDay,
  lineUrl,
  loadJson,
  topLanguages,
  type Area,
  type Finding,
  type RepoReport,
} from '../content/explore';

const SHOWN_PLACES = 8;
const rank = (f: Finding) => BUCKETS.indexOf(f.bucket as (typeof BUCKETS)[number]);
const byUrgency = (a: Finding, b: Finding) => rank(a) - rank(b) || (a.sunset ?? '9').localeCompare(b.sunset ?? '9');

function headline(report: RepoReport, overdue: number): string {
  if (!report.findings.length) return 'Nothing retired found';
  if (overdue) return `${overdue} deprecation${overdue === 1 ? '' : 's'} past their sunset`;
  return `${report.findings.length} deprecation${report.findings.length === 1 ? '' : 's'} coming`;
}

function FindingCard({ finding, report, areas }: { finding: Finding; report: RepoReport; areas: Set<Area> }) {
  const [all, setAll] = useState(false);
  const order = AREAS.map((a) => a.id);
  const sites = finding.sites
    .filter((s) => areas.has(s.area))
    .sort((x, y) => order.indexOf(x.area) - order.indexOf(y.area)); // own code first
  const shown = all ? sites : sites.slice(0, SHOWN_PLACES);
  const pinned = Object.values(finding.pinned);
  return (
    <article className="surface-card overflow-hidden">
      <div className="p-6">
        <Badge tone={bucketTone(finding.bucket)}>{finding.bucket}</Badge>
        <h3 className="mt-3 text-[18px] leading-snug" style={{ fontWeight: 650 }}>{finding.title}</h3>
        <p className="mt-1 text-[14px] text-[var(--muted)]">
          {finding.provider} · {finding.kind} {formatDay(finding.sunset)} · {sites.length} place{sites.length === 1 ? '' : 's'}
        </p>
        {finding.replacement && (
          <p className="mt-3 text-[15px] leading-[1.55]"><b>Replace with:</b> {finding.replacement}</p>
        )}
        {pinned.map((p) => (
          <p key={p.source} className="mt-2 text-[15px] leading-[1.55]">
            <b>Its version:</b> {p.package} {p.version} ({p.source}): {p.status}
          </p>
        ))}
        <p className="mt-2 text-[15px] break-words">
          <b>Source:</b>{' '}
          <a href={finding.source} target="_blank" rel="noopener noreferrer">{finding.source}</a>
        </p>
      </div>
      <ul className="m-0 list-none border-t border-[var(--line)] p-0">
        {shown.map((site) => (
          <li
            key={`${site.file}:${site.line}:${site.symbol}`}
            className="flex flex-wrap items-center gap-x-3 gap-y-1 border-b border-[var(--line)] px-6 py-3 last:border-b-0"
          >
            <a
              href={lineUrl(report.repo, report.commit, site)}
              target="_blank"
              rel="noopener noreferrer"
              className="font-mono text-[13px] break-all"
            >
              {site.file}:{site.line}
            </a>
            <code className="text-[13px]">{site.symbol}</code>
            {site.area !== 'code' && <Badge tone="neutral" className="!py-0.5 !text-[12px]">{site.area}</Badge>}
          </li>
        ))}
      </ul>
      {sites.length > SHOWN_PLACES && (
        <div className="border-t border-[var(--line)] px-6 py-3 text-right">
          <button
            type="button"
            onClick={() => setAll(!all)}
            className="rounded-full border border-[var(--line)] px-4 py-1.5 text-[14px] hover:bg-[var(--surface-2)]"
          >
            {all ? 'Show fewer places' : `Show ${sites.length - SHOWN_PLACES} more places`}
          </button>
        </div>
      )}
    </article>
  );
}

export default function ExploreRepo() {
  const { slug = '' } = useParams();
  const [report, setReport] = useState<RepoReport | null>(null);
  const [failed, setFailed] = useState(false);
  const [areas, setAreas] = useState<Set<Area>>(new Set(['code', 'tests', 'examples', 'docs']));

  useEffect(() => {
    setReport(null);
    setFailed(false);
    if (!/^[a-z0-9_.-]+--[a-z0-9_.-]+$/.test(slug)) {
      setFailed(true);
      return;
    }
    loadJson<RepoReport>(`/explore/${slug}.json`).then(setReport, () => setFailed(true));
  }, [slug]);

  usePageMeta(
    report ? `${report.repo} · Explore · Deprecify` : 'Explore · Deprecify',
    report
      ? `What ${report.repo} still calls that its provider has retired or will retire, line by line.`
      : 'Deprecify run on popular open-source AI projects.',
  );

  const findings = useMemo(
    () => (report ? report.findings.filter((f) => f.sites.some((s) => areas.has(s.area))).sort(byUrgency) : []),
    [report, areas],
  );

  if (failed) {
    return (
      <div className="container-page py-24">
        <p>There's no report here. <Link to="/explore">See all the projects</Link>.</p>
      </div>
    );
  }
  if (!report) {
    return <div className="container-page py-24 text-[var(--muted)]">Loading the report…</div>;
  }

  const counts = Object.fromEntries(BUCKETS.map((b) => [b, findings.filter((f) => f.bucket === b).length]));
  const blocks = findings.slice(0, 7).map((f) => ({
    name: f.provider,
    when: f.sunset ? formatDay(f.sunset) : '',
    bucket: f.bucket,
    title: f.title,
  }));
  const areaCount = (area: Area) => report.findings.reduce((n, f) => n + f.sites.filter((s) => s.area === area).length, 0);
  const apis = Object.entries(
    findings.reduce<Record<string, { deps: number; places: number }>>((acc, f) => {
      const row = (acc[f.provider] ??= { deps: 0, places: 0 });
      row.deps += 1;
      row.places += f.sites.filter((s) => areas.has(s.area)).length;
      return acc;
    }, {}),
  ).sort((a, b) => b[1].places - a[1].places);
  const toggle = (area: Area) => {
    const next = new Set(areas);
    if (next.has(area)) next.delete(area);
    else next.add(area);
    if (next.size) setAreas(next);
  };
  const mistake = `${REPO_URL}/issues/new?title=${encodeURIComponent(`Explore: a mistake in the ${report.repo} report`)}`;
  const [owner, name] = report.repo.split('/');

  return (
    <div className="container-page pt-10 pb-24">
      <Link to="/explore" className="inline-flex items-center gap-1.5 text-[15px] font-medium">
        <ArrowLeft aria-hidden="true" className="h-4 w-4" /> All projects
      </Link>

      <header className="mt-6">
        <p className="m-0 font-mono text-[14px] text-[var(--muted)]">{owner}/</p>
        <h1 className="type-h1 !mt-1 !text-[clamp(34px,4.4vw,54px)]">{name}</h1>
        <p className="mt-3 max-w-[720px] text-[18px] text-[#34426b]">{report.about}</p>
        <p className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 text-[14px] text-[var(--muted)]">
          {report.archived && <Badge tone="neutral">Archived by its owners</Badge>}
          <a href={`https://github.com/${report.repo}/tree/${report.commit}`} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 font-mono">
            {report.commit.slice(0, 7)} <ExternalLink aria-hidden="true" className="h-3.5 w-3.5" />
          </a>
          <span>committed {formatDay(report.committed)}</span>
          <span>checked {formatDay(report.scanned)}</span>
          <span>{report.files_scanned.toLocaleString('en-GB')} files ({topLanguages(report.languages, 4).join(', ')})</span>
        </p>
      </header>

      <section
        className="relative mt-8 grid items-center overflow-hidden rounded-[30px] px-8 py-10 lg:grid-cols-[1.05fr_1fr] lg:px-11"
        style={{ background: 'linear-gradient(168deg, #d6e4ff 0%, #e8eeff 34%, #f4e9ee 56%, #ffe0c8 80%, #ffcfae 100%)' }}
      >
        <div className="relative z-10">
          <h2 className="type-h2 !text-[clamp(30px,3.6vw,46px)]">{headline(report, counts.overdue)}</h2>
          <p className="mt-3 text-[16px] text-[#42507a]">
            as of {formatDay(report.scanned)}, against the {report.deprecations_checked} deprecations Deprecify knows
          </p>
          {findings.find((f) => f.bucket !== 'overdue' && f.sunset) && (
            <p className="mt-6 text-[15px]">
              Next deadline
              <b className="block text-[17px]">{findings.find((f) => f.bucket !== 'overdue' && f.sunset)!.title}</b>
              {formatDay(findings.find((f) => f.bucket !== 'overdue' && f.sunset)!.sunset)}
            </p>
          )}
        </div>
        {blocks.length > 0 && (
          <div className="relative mt-6 lg:mt-0">
            <span
              aria-hidden="true"
              className="absolute right-[15%] bottom-[-86px] h-[300px] w-[300px] rounded-full"
              style={{ background: 'linear-gradient(180deg, #ffe2ae, #ffb469 36%, #ff7f52 74%, #ff5650)', boxShadow: '0 0 90px 20px rgba(255,168,106,.5)' }}
            />
            <DeadlineTower blocks={blocks} label={`The ${blocks.length} most urgent deprecations, most urgent on top`} />
          </div>
        )}
      </section>

      <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
        {BUCKETS.map((b) => (
          <div key={b} className="surface-card p-5">
            <Badge tone={bucketTone(b)} dot>{b}</Badge>
            <p className="mt-3 text-[32px] leading-none tabular-nums" style={{ fontWeight: 650 }}>{counts[b]}</p>
          </div>
        ))}
      </div>

      <div className="mt-10 flex flex-wrap items-center gap-2" role="group" aria-label="Which places to show">
        <span className="mr-2 text-[15px] font-medium">Show places in:</span>
        {AREAS.filter((a) => areaCount(a.id) > 0).map((a) => (
          <button
            key={a.id}
            type="button"
            aria-pressed={areas.has(a.id)}
            onClick={() => toggle(a.id)}
            className={`rounded-full border px-4 py-1.5 text-[14px] ${areas.has(a.id) ? 'border-[var(--accent)] bg-[color-mix(in_srgb,var(--accent)_10%,var(--surface))] text-[var(--accent)]' : 'border-[var(--line)] text-[var(--muted)]'}`}
          >
            {a.label} ({areaCount(a.id)})
          </button>
        ))}
      </div>

      {apis.length > 0 && (
        <section className="mt-10">
          <h2 className="type-h3">APIs</h2>
          <div className="surface-card mt-4 overflow-x-auto">
            <table className="w-full text-left text-[15px]">
              <thead className="text-[13px] text-[var(--muted)]">
                <tr><th className="px-6 py-3 font-medium">Provider</th><th className="px-6 py-3 font-medium">Deprecations</th><th className="px-6 py-3 font-medium">Places</th></tr>
              </thead>
              <tbody>
                {apis.map(([provider, row]) => (
                  <tr key={provider} className="border-t border-[var(--line)]">
                    <td className="px-6 py-3 font-mono text-[14px]">{provider}</td>
                    <td className="px-6 py-3 tabular-nums">{row.deps}</td>
                    <td className="px-6 py-3 tabular-nums">{row.places}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section className="mt-12">
        <h2 className="type-h3">Deadlines, most urgent first</h2>
        <div className="mt-4 space-y-5">
          {findings.map((f) => <FindingCard key={f.id} finding={f} report={report} areas={areas} />)}
          {!findings.length && <p className="text-[var(--muted)]">Nothing found in the places chosen.</p>}
        </div>
      </section>

      <aside className="mt-14 max-w-[760px] rounded-[22px] border border-[var(--line)] p-6 text-[15px] leading-[1.65] text-[#34426b]">
        A finding means this code names something its provider has retired or announced a date for. It
        isn't always a bug: a tool may list old models on purpose, and tests often keep old names alive.
        {report.unread > 0 && <> {report.unread} file{report.unread === 1 ? '' : 's'} couldn't be read, so nothing in them was checked.</>}{' '}
        Spotted a mistake, or maintain this project?{' '}
        <a href={mistake} target="_blank" rel="noopener noreferrer">Tell us on GitHub</a>.
      </aside>
    </div>
  );
}
