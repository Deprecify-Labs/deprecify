import type { LucideIcon } from 'lucide-react';

export type IconTone = 'blue' | 'sky' | 'coral' | 'amber' | 'green';

interface IconTileProps {
  icon: LucideIcon;
  tone?: IconTone;
  small?: boolean;
  className?: string;
}

/** An icon on a glossy block, in the tower's colours. */
export function IconTile({ icon: Icon, tone = 'blue', small = false, className = '' }: IconTileProps) {
  return (
    <span className={`icon-tile icon-${tone} ${small ? 'icon-tile-sm' : ''} ${className}`} aria-hidden="true">
      <Icon size={small ? 19 : 25} strokeWidth={2.1} />
    </span>
  );
}
