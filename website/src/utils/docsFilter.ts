export interface DocsSectionMeta {
  id: string;
  title: string;
  group: string;
  subsections: { id: string; title: string }[];
}

export interface DocsGroup {
  name: string;
  sections: DocsSectionMeta[];
}

export function filterDocsGroups(groups: DocsGroup[], query: string): DocsGroup[] {
  const normalised = query.trim().toLowerCase();
  if (!normalised) return groups;

  return groups
    .map((group) => ({
      name: group.name,
      sections: group.sections.filter(
        (section) =>
          section.title.toLowerCase().includes(normalised) ||
          section.id.toLowerCase().includes(normalised) ||
          group.name.toLowerCase().includes(normalised),
      ),
    }))
    .filter((group) => group.sections.length > 0);
}
