import { lazy, Suspense, useEffect } from 'react';
import { BrowserRouter, Route, Routes, useLocation } from 'react-router';
import { motion, useReducedMotion } from 'motion/react';
import { Header } from './components/Header';
import { Footer } from './components/Footer';

const Home = lazy(() => import('./pages/Home'));
const Docs = lazy(() => import('./pages/Docs'));
const Providers = lazy(() => import('./pages/Providers'));
const Security = lazy(() => import('./pages/Security'));
const Explore = lazy(() => import('./pages/Explore'));
const ExploreRepo = lazy(() => import('./pages/ExploreRepo'));
const NotFound = lazy(() => import('./pages/NotFound'));

function ScrollManager() {
  const { pathname, hash } = useLocation();
  const prefersReducedMotion = useReducedMotion();

  useEffect(() => {
    if (hash) {
      const targetId = hash.slice(1);
      let attempts = 0;

      const tryScroll = () => {
        const el = document.getElementById(targetId);
        if (el) {
          el.scrollIntoView({
            behavior: prefersReducedMotion ? 'auto' : 'smooth',
            block: 'start',
          });
          return;
        }
        attempts += 1;
        if (attempts < 20) {
          window.setTimeout(tryScroll, 50);
        }
      };

      tryScroll();
      return;
    }

    window.scrollTo({ top: 0, left: 0, behavior: 'auto' });
  }, [pathname, hash, prefersReducedMotion]);

  return null;
}

function PageFallback() {
  return (
    <div className="container-page py-24">
      <div className="h-6 w-40 rounded bg-[var(--surface-2)]" aria-hidden="true" />
      <span className="sr-only">Loading page…</span>
    </div>
  );
}

function AppShell() {
  const location = useLocation();
  const prefersReducedMotion = useReducedMotion();

  return (
    <div className="flex min-h-screen flex-col bg-[var(--bg)] text-[var(--text)]">
      <ScrollManager />
      <Header />
      <motion.main
        id="main-content"
        tabIndex={-1} // the skip link's target, focusable in every browser
        key={location.pathname}
        initial={{ opacity: prefersReducedMotion ? 1 : 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: prefersReducedMotion ? 0 : 0.15, ease: 'easeOut' }}
        className="flex-1 focus:outline-none"
      >
        <Suspense fallback={<PageFallback />}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/docs" element={<Docs />} />
            <Route path="/providers" element={<Providers />} />
            <Route path="/security" element={<Security />} />
            <Route path="/explore" element={<Explore />} />
            <Route path="/explore/:slug" element={<ExploreRepo />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </Suspense>
      </motion.main>
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppShell />
    </BrowserRouter>
  );
}
