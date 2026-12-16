import { Check } from 'lucide-react';
import { Badge } from './Badge';
import { WaitlistButton } from './WaitlistButton';
import { Reveal } from './Reveal';
import type { HostedPlan } from '../content/pricing';

interface PricingCardProps {
  plan: HostedPlan;
  delay?: number;
}

export function PricingCard({ plan, delay = 0 }: PricingCardProps) {
  return (
    <Reveal delay={delay} className="h-full">
      <div
        className={`surface-card surface-card-hover flex h-full flex-col p-6 ${
          plan.accentBorder
            ? '!border-[var(--accent)]'
            : ''
        }`}
      >
        <div className="flex items-start justify-between gap-3">
          <h3 className="type-h3 text-[var(--text)]">{plan.name}</h3>
          <Badge tone="neutral">Coming soon</Badge>
        </div>

        <p className="mt-2 text-[14px] text-[var(--muted)]">{plan.audience}</p>

        <div
          className="mt-5 text-[22px] leading-[1.25] tracking-[-0.015em] text-[var(--text)] tabular-nums"
          style={{ fontWeight: 650 }}
        >
          {plan.price}
        </div>

        <ul className="mt-6 mb-8 flex-1 space-y-3 text-[15px] text-[var(--muted)]">
          {plan.features.map((feat) => (
            <li key={feat} className="flex items-start gap-2.5">
              <Check
                className="mt-1 h-4 w-4 shrink-0 text-[var(--accent)]"
                aria-hidden="true"
              />
              <span>{feat}</span>
            </li>
          ))}
        </ul>

        <WaitlistButton
          variant={plan.accentBorder ? 'primary' : 'secondary'}
          fullWidth
          label="Join the waitlist"
        />
      </div>
    </Reveal>
  );
}
