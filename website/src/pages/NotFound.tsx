import { usePageMeta } from '../hooks/usePageMeta';
import { Button } from '../components/Button';

export default function NotFound() {
  usePageMeta(
    'Page not found · Deprecify',
    'This page was deprecated or never existed.',
  );

  return (
    <section className="sky sky-short -mt-[76px] flex min-h-[calc(100vh-8rem)] items-center justify-center pt-[76px] pb-40">
      <div className="sun bottom-[-150px] left-1/2 h-[340px] w-[340px] -translate-x-1/2" aria-hidden="true" />
      <div className="container-page relative z-10 text-center">
        <div
          className="font-mono text-[64px] sm:text-[84px] leading-none tracking-[-0.04em] text-[var(--accent)] tabular-nums"
          style={{ fontWeight: 650 }}
        >
          404
        </div>
        <h1 className="type-h1 mt-4 text-[var(--text)]">This page has set.</h1>
        <p className="mx-auto mt-4 max-w-md text-[17px] leading-[1.6] text-[var(--muted)]">
          Or it never existed. Either way, here&apos;s what still works:
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Button to="/" variant="primary">
            Go home
          </Button>
          <Button to="/docs" variant="secondary">
            Read the docs
          </Button>
        </div>
      </div>
    </section>
  );
}
