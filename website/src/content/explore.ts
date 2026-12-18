// Explore: Deprecify run on public repositories. The data is plain JSON in public/explore/,
// written by tools/explore.py from the commits pinned in tools/explore.toml.

export type Area = 'code' | 'tests' | 'examples' | 'docs';

export interface Site {
  file: string;
  line: number;
  symbol: string;
  kind: string;
  area: Area;
}

export interface Finding {
  id: string;
  provider: string;
  title: string;
  kind: string;
  sunset: string | null;
  bucket: string;
  replacement: string | null;
  source: string;
  notes: string | null;
  pinned: Record<string, { package: string; version: string; source: string; status: string }>;
  sites: Site[];
}

export interface RepoReport {
  repo: string;
  about: string;
  archived: boolean;
  commit: string;
  committed: string;
  scanned: string;
  deprecify: string;
  data_from: string | null;
  deprecations_checked: number;
  files_scanned: number;
  languages: Record<string, number>;
  unread: number;
  findings: Finding[];
}

export interface RepoCard {
  repo: string;
  slug: string;
  about: string;
  archived: boolean;
  commit: string;
  committed: string;
  scanned: string;
  files_scanned: number;
  languages: Record<string, number>;
  deprecations: number;
  in_code: number;
  buckets: Record<string, number>;
  places: Partial<Record<Area, number>>;
  next: string | null;
}

export interface ExploreIndex {
  updated: string;
  repos: RepoCard[];
}

export const BUCKETS = ['overdue', 'within 30 days', 'within 90 days', 'later', 'no date set'] as const;

export const AREAS: { id: Area; label: string; plural: string }[] = [
  { id: 'code', label: 'Own code', plural: 'in its own code' },
  { id: 'tests', label: 'Tests', plural: 'in tests' },
  { id: 'examples', label: 'Examples', plural: 'in examples' },
  { id: 'docs', label: 'Docs', plural: 'in docs' },
];

export function bucketTone(bucket: string): 'overdue' | 'soon' | 'soon-light' | 'info' | 'neutral' {
  if (bucket === 'overdue') return 'overdue';
  if (bucket === 'within 30 days') return 'soon';
  if (bucket === 'within 90 days') return 'soon-light';
  if (bucket === 'later') return 'info';
  return 'neutral';
}

export function formatDay(iso: string | null): string {
  if (!iso) return 'no date set';
  const date = new Date(`${iso.slice(0, 10)}T00:00:00Z`);
  return date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
}

export function topLanguages(languages: Record<string, number>, count = 3): string[] {
  return Object.entries(languages)
    .sort((a, b) => b[1] - a[1])
    .slice(0, count)
    .map(([name]) => name);
}

export function lineUrl(repo: string, commit: string, site: Site): string {
  const path = site.file.split('/').map(encodeURIComponent).join('/');
  return `https://github.com/${repo}/blob/${commit}/${path}#L${site.line}`;
}

export async function loadJson<T>(path: string): Promise<T> {
  const response = await fetch(path, { cache: 'no-cache' });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return (await response.json()) as T;
}
