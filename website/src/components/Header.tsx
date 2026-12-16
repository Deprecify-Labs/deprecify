import { useState, useEffect } from 'react';
import { Link, NavLink } from 'react-router';
import { Github, Menu } from 'lucide-react';
import { REPO_URL } from '../config';
import { Logo } from './Logo';
import { Button } from './Button';
import { ThemeToggle } from './ThemeToggle';
import { MobileMenu, type NavItem } from './MobileMenu';

const NAV_ITEMS: NavItem[] = [
  { label: 'Docs', to: '/docs' },
  { label: 'For API providers', to: '/providers' },
  { label: 'Pricing', to: '/pricing' },
  { label: 'Security', to: '/security' },
];

export function Header() {
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => {
      setScrolled(window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <>
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>

      <header
        className={`sticky top-0 z-40 h-16 w-full transition-[border-color,backdrop-filter,background-color] duration-200 ${
          scrolled
            ? 'border-b border-[var(--line)] bg-[color-mix(in_srgb,var(--surface)_84%,transparent)] backdrop-blur-[16px]'
            : 'border-b border-transparent bg-[color-mix(in_srgb,var(--surface)_80%,transparent)] backdrop-blur-[12px]'
        }`}
      >
        <div className="container-page flex h-full items-center justify-between gap-6">
          {/* Left: Logo */}
          <Link to="/" className="inline-flex items-center rounded-md focus-visible:outline-offset-4">
            <Logo />
          </Link>

          {/* Centre: Desktop navigation */}
          <nav aria-label="Primary navigation" className="hidden lg:flex items-center gap-8">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `relative text-[15px] font-medium whitespace-nowrap shrink-0 transition-colors ${
                    isActive
                      ? 'text-[var(--text)] after:absolute after:right-0 after:-bottom-[6px] after:left-0 after:h-[2px] after:rounded-full after:bg-[var(--accent)]'
                      : 'text-[var(--muted)] hover:text-[var(--text)]'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          {/* Right actions */}
          <div className="flex items-center gap-1.5 lg:gap-2 shrink-0">
            <span className="group relative hidden lg:inline-flex">
              <Button
                href={REPO_URL}
                variant="icon"
                aria-label="Deprecify on GitHub"
                tooltip="Deprecify on GitHub"
                hideExternalIcon
              >
                <Github className="h-[18px] w-[18px]" aria-hidden="true" />
              </Button>
              <span
                role="tooltip"
                className="pointer-events-none absolute top-full left-1/2 z-40 mt-2 -translate-x-1/2 whitespace-nowrap rounded-lg border border-[var(--line)] bg-[var(--surface)] px-2.5 py-1.5 text-[12px] font-medium text-[var(--text)] opacity-0 shadow-md transition-opacity duration-150 group-hover:opacity-100"
              >
                Deprecify on GitHub
              </span>
            </span>

            <ThemeToggle />

            <Button to="/docs#install" variant="primary" className="ml-1 hidden lg:inline-flex">
              Get started
            </Button>

            <button
              type="button"
              onClick={() => setMenuOpen(true)}
              aria-label="Open menu"
              aria-expanded={menuOpen}
              className="inline-flex lg:hidden h-10 w-10 items-center justify-center rounded-[10px] text-[var(--muted)] transition-colors hover:bg-[var(--surface-2)] hover:text-[var(--text)] cursor-pointer"
            >
              <Menu className="h-5 w-5" aria-hidden="true" />
            </button>
          </div>
        </div>
      </header>

      <MobileMenu open={menuOpen} onClose={() => setMenuOpen(false)} navItems={NAV_ITEMS} />
    </>
  );
}
