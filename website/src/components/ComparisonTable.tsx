import type { ComparisonRow } from '../content/home';

interface ComparisonTableProps {
  rows: ComparisonRow[];
}

export function ComparisonTable({ rows }: ComparisonTableProps) {
  return (
    <div className="overflow-x-auto rounded-[26px] shadow-[var(--lift)] border border-[var(--line)] bg-[var(--surface)]">
      <table className="w-full min-w-[620px] border-collapse text-left text-[15px]">
        <thead>
          <tr className="border-b border-[var(--line)] bg-[var(--surface-2)]">
            <th scope="col" className="px-5 py-3.5 text-[14px] font-semibold text-[var(--text)]">
              Tool
            </th>
            <th scope="col" className="px-5 py-3.5 text-[14px] font-semibold text-[var(--text)]">
              What it does
            </th>
            <th scope="col" className="px-5 py-3.5 text-[14px] font-semibold text-[var(--text)]">
              What it can&apos;t do alone
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-[var(--line)]">
          {rows.map((row) => (
            <tr
              key={row.tool}
              className={
                row.highlighted
                  ? 'bg-[color-mix(in_srgb,var(--accent)_7%,var(--surface))]'
                  : 'odd:bg-[var(--surface)] even:bg-[color-mix(in_srgb,var(--surface-2)_45%,var(--surface))]'
              }
            >
              <th
                scope="row"
                className={`px-5 py-4 align-top font-medium ${
                  row.highlighted
                    ? 'border-l-[3px] border-l-[var(--accent)] font-semibold text-[var(--text)]'
                    : 'text-[var(--text)]'
                }`}
              >
                {row.tool}
              </th>
              <td
                className={`px-5 py-4 align-top ${
                  row.highlighted ? 'font-semibold text-[var(--text)]' : 'text-[var(--muted)]'
                }`}
              >
                {row.does}
              </td>
              <td className="px-5 py-4 align-top text-[var(--muted)]">
                {row.cannotDo}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
