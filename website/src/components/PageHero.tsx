import type { ReactNode } from 'react';
import { IconTile, type IconTone } from './IconTile';
import type { LucideIcon } from 'lucide-react';

interface PageHeroProps {
  icon: LucideIcon;
  tone: IconTone;
  title: ReactNode;
  text: ReactNode;
  children?: ReactNode;
  picture?: ReactNode;
}

/** The top of every page but home: the same sky, with the sun just on the horizon. */
export function PageHero({ icon, tone, title, text, children, picture }: PageHeroProps) {
  return (
    <section className="sky sky-short -mt-[76px] pt-[76px]">
      <div aria-hidden="true" className="sun right-[-90px] bottom-[-40px] h-[260px] w-[260px] opacity-90 lg:right-[9%] lg:h-[320px] lg:w-[320px]" />
      <div aria-hidden="true" className="haze -bottom-[80px] h-[170px] bg-white" />
      <div className={`container-page grid items-center gap-12 pt-14 pb-20 lg:pt-20 lg:pb-28 ${picture ? 'lg:grid-cols-[1.1fr_0.9fr]' : ''}`}>
        <div>
          <IconTile icon={icon} tone={tone} />
          <h1 className="type-h1 mt-6 max-w-[760px] !text-[clamp(38px,5.2vw,66px)]">{title}</h1>
          <p className="mt-5 max-w-[560px] text-[19px] leading-[1.5] text-[#34426b]">{text}</p>
          {children && <div className="mt-8">{children}</div>}
        </div>
        {picture}
      </div>
    </section>
  );
}
