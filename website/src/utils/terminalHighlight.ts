export type TerminalLineKind =
  | 'command'
  | 'overdue'
  | 'soon'
  | 'ok'
  | 'diff-add'
  | 'diff-remove'
  | 'diff-header'
  | 'comment'
  | 'normal';

export function classifyTerminalLine(line: string, index: number): TerminalLineKind {
  const trimmed = line.trimStart();

  if (index === 0 && trimmed.startsWith('$ ')) {
    return 'command';
  }
  if (trimmed.startsWith('#')) {
    return 'comment';
  }
  if (line.startsWith('+++ ') || line.startsWith('--- ')) {
    return 'diff-header';
  }
  if (line.startsWith('+')) {
    return 'diff-add';
  }
  if (line.startsWith('-')) {
    return 'diff-remove';
  }
  if (
    trimmed.startsWith('OVERDUE') ||
    trimmed.startsWith('✖')
  ) {
    return 'overdue';
  }
  if (
    trimmed.startsWith('WITHIN 30 DAYS') ||
    trimmed.startsWith('WITHIN 90 DAYS') ||
    trimmed.startsWith('▲') ||
    trimmed.startsWith('●')
  ) {
    return 'soon';
  }
  if (trimmed.startsWith('✔')) {
    return 'ok';
  }

  return 'normal';
}

export function stripPrompt(command: string): string {
  return command.replace(/^\$\s+/, '').trim();
}
