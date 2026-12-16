import { Link } from 'react-router';
import { Shield, ArrowUpRight } from 'lucide-react';
import {
  BENCHMARK_URL,
  CONTRIBUTING_URL,
  INSTALL_COMMAND,
  ISSUES_URL,
  LICENSE_URL,
  REPO_URL,
  ROADMAP_URL,
  SECURITY_REPORT_URL,
} from '../config';
import { Logo } from './Logo';
import { CopyCommand } from './CopyCommand';
import { WaitlistButton } from './WaitlistButton';

function FooterExternalLink({ href, children }: { href: string; children: string }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center gap-1 text-[14px] text-[var(--muted)] transition-colors hover:text-[var(--text)] hover:underline underline-offset-4"
    >
      <span>{children}</span>
      <ArrowUpRight className="h-3.5 w-3.5 opacity-75 shrink-0" aria-hidden="true" />
    </a>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-[var(--line)] bg-[var(--bg)] pt-16 pb-10">
      <div className="container-page">
        <div className="grid grid-cols-1 gap-10 sm:grid-cols-2 lg:grid-cols-[1.75fr_0.9fr_1fr_1fr_1.15fr] lg:gap-8">
          {/* Column 1 */}
          <div className="sm:col-span-2 lg:col-span-1">
            <Link to="/" className="inline-flex items-center">
              <Logo />
            </Link>
            <p className="mt-3 max-w-xs text-[14px] leading-relaxed text-[var(--muted)]">
              Deprecate your API without breaking your customers.
            </p>
            <p className="mt-2 text-[14px] text-[var(--muted)]">
              Free and open source, Apache 2.0.
            </p>
            <CopyCommand command={INSTALL_COMMAND} compact className="mt-4 max-w-md" />
          </div>

          {/* Column 2: Product */}
          <div>
            <h2 className="text-[14px] font-semibold text-[var(--text)]">Product</h2>
            <ul className="mt-4 space-y-2.5">
              <li>
                <Link
                  to="/docs"
                  className="text-[14px] text-[var(--muted)] transition-colors hover:text-[var(--text)] hover:underline underline-offset-4"
                >
                  Docs
                </Link>
              </li>
              <li>
                <Link
                  to="/providers"
                  className="text-[14px] text-[var(--muted)] transition-colors hover:text-[var(--text)] hover:underline underline-offset-4"
                >
                  For API providers
                </Link>
              </li>
              <li>
                <Link
                  to="/pricing"
                  className="text-[14px] text-[var(--muted)] transition-colors hover:text-[var(--text)] hover:underline underline-offset-4"
                >
                  Pricing
                </Link>
              </li>
              <li>
                <Link
                  to="/security"
                  className="text-[14px] text-[var(--muted)] transition-colors hover:text-[var(--text)] hover:underline underline-offset-4"
                >
                  Security
                </Link>
              </li>
            </ul>
          </div>

          {/* Column 3: Resources */}
          <div>
            <h2 className="text-[14px] font-semibold text-[var(--text)]">Resources</h2>
            <ul className="mt-4 space-y-2.5">
              <li>
                <FooterExternalLink href={REPO_URL}>GitHub repository</FooterExternalLink>
              </li>
              <li>
                <FooterExternalLink href={ROADMAP_URL}>Roadmap</FooterExternalLink>
              </li>
              <li>
                <FooterExternalLink href={BENCHMARK_URL}>Benchmark results</FooterExternalLink>
              </li>
              <li>
                <FooterExternalLink href={CONTRIBUTING_URL}>Contributing</FooterExternalLink>
              </li>
            </ul>
          </div>

          {/* Column 4: Community */}
          <div>
            <h2 className="text-[14px] font-semibold text-[var(--text)]">Community</h2>
            <ul className="mt-4 space-y-2.5">
              <li>
                <FooterExternalLink href={ISSUES_URL}>Report a bug</FooterExternalLink>
              </li>
              <li>
                <FooterExternalLink href={ISSUES_URL}>Request an API</FooterExternalLink>
              </li>
              <li>
                <FooterExternalLink href={SECURITY_REPORT_URL}>
                  Report a vulnerability
                </FooterExternalLink>
              </li>
            </ul>
          </div>

          {/* Column 5: Hosted plans */}
          <div>
            <h2 className="text-[14px] font-semibold text-[var(--text)]">Hosted plans</h2>
            <div className="mt-4">
              <WaitlistButton variant="secondary" size="sm" />
              <p className="mt-3 text-[13px] leading-relaxed text-[var(--muted)]">
                Coming soon. The open-source tool stays free.
              </p>
            </div>
          </div>
        </div>

        {/* Bottom row */}
        <div className="mt-12 flex flex-col gap-4 border-t border-[var(--line)] pt-6 text-[13px] text-[var(--muted)] sm:flex-row sm:items-center sm:justify-between">
          <p>© 2026 Deprecify Labs · London</p>
          <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
            <span className="inline-flex items-center gap-1.5">
              <Shield className="h-3.5 w-3.5 text-[var(--ok)] shrink-0" aria-hidden="true" />
              <span>No cookies. No analytics. No trackers.</span>
            </span>
            <FooterExternalLink href={LICENSE_URL}>Apache 2.0</FooterExternalLink>
          </div>
        </div>
      </div>
    </footer>
  );
}
