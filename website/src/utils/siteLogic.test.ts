import test from 'node:test';
import assert from 'node:assert/strict';
import {
  nextThemePreference,
  parseStoredTheme,
  resolveTheme,
  themeLabel,
} from './theme.ts';
import { classifyTerminalLine, stripPrompt } from './terminalHighlight.ts';
import { filterDocsGroups, type DocsGroup } from './docsFilter.ts';

test('theme utilities cycle Light -> Dark -> System -> Light and resolve properly', () => {
  assert.equal(nextThemePreference('light'), 'dark');
  assert.equal(nextThemePreference('dark'), 'system');
  assert.equal(nextThemePreference('system'), 'light');

  assert.equal(parseStoredTheme('dark'), 'dark');
  assert.equal(parseStoredTheme('light'), 'light');
  assert.equal(parseStoredTheme('system'), 'system');
  assert.equal(parseStoredTheme('invalid'), 'system');
  assert.equal(parseStoredTheme(null), 'system');

  assert.equal(resolveTheme('system', true), 'dark');
  assert.equal(resolveTheme('system', false), 'light');
  assert.equal(resolveTheme('light', true), 'light');
  assert.equal(resolveTheme('dark', false), 'dark');

  assert.match(themeLabel('light'), /Light/);
  assert.match(themeLabel('dark'), /Dark/);
  assert.match(themeLabel('system'), /System/);
});

test('terminal line classifier categorises urgency, diffs, commands, and comments', () => {
  assert.equal(classifyTerminalLine('$ deprecify check ./my-app', 0), 'command');
  assert.equal(classifyTerminalLine('OVERDUE (1)', 4), 'overdue');
  assert.equal(classifyTerminalLine('  ✖ Module-level API classes', 5), 'overdue');
  assert.equal(classifyTerminalLine('WITHIN 30 DAYS (1)', 11), 'soon');
  assert.equal(classifyTerminalLine('  ▲ GPT-4o shut down', 12), 'soon');
  assert.equal(classifyTerminalLine('  ● needs review: no test ran this change', 3), 'soon');
  assert.equal(classifyTerminalLine('  ✔ verified: nothing newly fails', 2), 'ok');
  assert.equal(classifyTerminalLine('+import os', 3), 'diff-add');
  assert.equal(classifyTerminalLine('-openai==0.28.1', 10), 'diff-remove');
  assert.equal(classifyTerminalLine('--- a/app.py', 1), 'diff-header');
  assert.equal(classifyTerminalLine('+++ b/app.py', 2), 'diff-header');
  assert.equal(classifyTerminalLine('# tests run in Docker', 5), 'comment');
  assert.equal(classifyTerminalLine('Checked 1 file', 1), 'normal');

  assert.equal(stripPrompt('$ deprecify check .'), 'deprecify check .');
  assert.equal(stripPrompt('uv tool install deprecify'), 'uv tool install deprecify');
});

test('docs sidebar filter narrows groups and sections case-insensitively', () => {
  const groups: DocsGroup[] = [
    {
      name: 'Getting started',
      sections: [
        { id: 'install', title: 'Install', group: 'Getting started', subsections: [] },
        { id: 'check', title: 'Check a repository', group: 'Getting started', subsections: [] },
      ],
    },
    {
      name: 'Integrations',
      sections: [
        { id: 'mcp', title: 'AI assistants (MCP)', group: 'Integrations', subsections: [] },
      ],
    },
  ];

  assert.equal(filterDocsGroups(groups, '').length, 2);

  const mcpOnly = filterDocsGroups(groups, 'MCP');
  assert.equal(mcpOnly.length, 1);
  assert.equal(mcpOnly[0].name, 'Integrations');
  assert.equal(mcpOnly[0].sections[0].id, 'mcp');

  const none = filterDocsGroups(groups, 'nonexistent-topic');
  assert.equal(none.length, 0);
});
