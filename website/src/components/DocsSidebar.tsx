import { useState } from 'react';
import { ChevronDown, Search, X } from 'lucide-react';
import { filterDocsGroups, type DocsGroup } from '../utils/docsFilter';

interface DocsSidebarProps {
  groups: DocsGroup[];
  activeId: string;
  onSelectSection: (id: string) => void;
}

export function DocsSidebar({ groups, activeId, onSelectSection }: DocsSidebarProps) {
  const [query, setQuery] = useState('');
  const [mobileOpen, setMobileOpen] = useState(false);

  const filtered = filterDocsGroups(groups, query);

  const activeSectionTitle =
    groups.flatMap((g) => g.sections).find((s) => s.id === activeId)?.title ?? 'Install';

  const handleSelect = (id: string) => {
    onSelectSection(id);
    setMobileOpen(false);
  };

  const renderNavList = () => (
    <nav aria-label="Documentation sections" className="space-y-6">
      {filtered.length === 0 ? (
        <p className="text-[14px] text-[var(--muted)]">No sections match "{query}".</p>
      ) : (
        filtered.map((group) => (
          <div key={group.name}>
            <div className="mb-2 text-[12px] font-semibold tracking-wide text-[var(--muted)]">
              {group.name}
            </div>
            <ul className="space-y-0.5 border-l border-[var(--line)]">
              {group.sections.map((section) => {
                const isActive = section.id === activeId;
                return (
                  <li key={section.id}>
                    <a
                      href={`#${section.id}`}
                      onClick={(e) => {
                        e.preventDefault();
                        handleSelect(section.id);
                      }}
                      aria-current={isActive ? 'location' : undefined}
                      className={`-ml-px block border-l-2 py-1.5 pl-3.5 text-[14px] transition-colors ${
                        isActive
                          ? 'border-[var(--accent)] font-medium text-[var(--accent)]'
                          : 'border-transparent text-[var(--muted)] hover:border-[var(--line)] hover:text-[var(--text)]'
                      }`}
                    >
                      {section.title}
                    </a>
                  </li>
                );
              })}
            </ul>
          </div>
        ))
      )}
    </nav>
  );

  const renderFilterInput = (inputId: string) => (
    <div className="relative mb-5">
      <label htmlFor={inputId} className="sr-only">
        Filter sections
      </label>
      <Search
        className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-[var(--muted)]"
        aria-hidden="true"
      />
      <input
        id={inputId}
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Filter sections"
        className="w-full rounded-[10px] border border-[var(--line)] bg-[var(--surface)] py-2 pr-8 pl-9 text-[14px] text-[var(--text)] placeholder:text-[var(--muted)] focus:border-[var(--accent)] focus:outline-none"
      />
      {query && (
        <button
          type="button"
          onClick={() => setQuery('')}
          aria-label="Clear section filter"
          className="absolute top-1/2 right-2.5 -translate-y-1/2 rounded p-0.5 text-[var(--muted)] hover:text-[var(--text)] cursor-pointer"
        >
          <X className="h-3.5 w-3.5" aria-hidden="true" />
        </button>
      )}
    </div>
  );

  return (
    <>
      {/* Mobile sticky dropdown under header */}
      <div className="sticky top-[76px] z-30 -mx-5 border-b border-[var(--line)] bg-[color-mix(in_srgb,var(--bg)_92%,transparent)] px-5 py-2.5 backdrop-blur-md sm:-mx-6 sm:px-6 lg:hidden">
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          aria-expanded={mobileOpen}
          aria-controls="mobile-docs-toc"
          className="flex w-full items-center justify-between gap-2 rounded-[10px] border border-[var(--line)] bg-[var(--surface)] px-3.5 py-2 text-[14px] font-medium text-[var(--text)] cursor-pointer"
        >
          <span className="truncate">
            <span className="text-[var(--muted)]">On this page: </span>
            {activeSectionTitle}
          </span>
          <ChevronDown
            className={`h-4 w-4 shrink-0 text-[var(--muted)] transition-transform duration-150 ${
              mobileOpen ? 'rotate-180' : ''
            }`}
            aria-hidden="true"
          />
        </button>

        {mobileOpen && (
          <div
            id="mobile-docs-toc"
            className="mt-2 max-h-[65vh] overflow-y-auto rounded-[12px] border border-[var(--line)] bg-[var(--surface)] p-4 shadow-lg"
          >
            {renderFilterInput('docs-filter-mobile')}
            {renderNavList()}
          </div>
        )}
      </div>

      {/* Desktop sticky sidebar */}
      <aside className="hidden lg:block w-[240px] shrink-0">
        <div className="sticky top-[104px] max-h-[calc(100vh-7rem)] overflow-y-auto pr-3">
          {renderFilterInput('docs-filter-desktop')}
          {renderNavList()}
        </div>
      </aside>
    </>
  );
}
