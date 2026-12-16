import type { ReactNode, ButtonHTMLAttributes, AnchorHTMLAttributes } from 'react';
import { Link } from 'react-router';
import { ArrowUpRight } from 'lucide-react';

export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'icon';
export type ButtonSize = 'md' | 'sm';

interface BaseProps {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
  className?: string;
  children: ReactNode;
  tooltip?: string;
}

type LinkButtonProps = BaseProps & {
  to: string;
  href?: never;
  onClick?: () => void;
};

type ExternalButtonProps = BaseProps &
  Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'className' | 'children' | 'href'> & {
    href: string;
    to?: never;
    hideExternalIcon?: boolean;
  };

type NativeButtonProps = BaseProps &
  Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'className' | 'children'> & {
    to?: never;
    href?: never;
  };

export type ButtonProps = LinkButtonProps | ExternalButtonProps | NativeButtonProps;

function getVariantClasses(variant: ButtonVariant, size: ButtonSize, fullWidth?: boolean): string {
  const base =
    'inline-flex items-center justify-center gap-2 font-medium whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-55 disabled:cursor-not-allowed';

  const widthClass = fullWidth ? 'w-full' : '';

  if (variant === 'icon') {
    return `${base} w-10 h-10 rounded-[10px] text-[var(--muted)] hover:text-[var(--text)] hover:bg-[var(--surface-2)] transition-colors`;
  }

  if (variant === 'ghost') {
    const sizeClass = size === 'sm' ? 'text-[14px]' : 'text-[15px]';
    return `${base} btn-ghost ${sizeClass} ${widthClass}`;
  }

  const heightPad =
    size === 'sm'
      ? 'h-9 px-3.5 text-[14px]'
      : 'h-11 px-[18px] text-[15px]';

  if (variant === 'primary') {
    return `${base} btn-primary ${heightPad} ${widthClass}`;
  }

  return `${base} btn-secondary ${heightPad} ${widthClass}`;
}

export function Button(props: ButtonProps) {
  const {
    variant = 'primary',
    size = 'md',
    fullWidth,
    className = '',
    children,
    tooltip,
  } = props;

  const classes = `${getVariantClasses(variant, size, fullWidth)} ${className}`.trim();

  if ('to' in props && props.to !== undefined) {
    return (
      <Link to={props.to} onClick={props.onClick} className={classes} title={tooltip}>
        {children}
      </Link>
    );
  }

  if ('href' in props && props.href !== undefined) {
    const {
      href,
      hideExternalIcon,
      variant: _v,
      size: _s,
      fullWidth: _f,
      className: _c,
      children: _ch,
      tooltip: _t,
      ...rest
    } = props;
    const isExternal = href.startsWith('http://') || href.startsWith('https://');
    const showArrow = isExternal && !hideExternalIcon && variant !== 'icon';

    return (
      <a
        href={href}
        target={isExternal ? '_blank' : undefined}
        rel={isExternal ? 'noopener noreferrer' : undefined}
        className={classes}
        title={tooltip ?? rest['aria-label']}
        {...rest}
      >
        {children}
        {showArrow && <ArrowUpRight className="w-3.5 h-3.5 opacity-80 shrink-0" aria-hidden="true" />}
      </a>
    );
  }

  const {
    variant: _v,
    size: _s,
    fullWidth: _f,
    className: _c,
    children: _ch,
    tooltip: _t,
    type = 'button',
    ...rest
  } = props;

  return (
    <button type={type} className={classes} title={tooltip ?? rest['aria-label']} {...rest}>
      {children}
    </button>
  );
}
