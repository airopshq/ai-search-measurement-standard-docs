'use client';

import { useEffect, useRef } from 'react';

/**
 * Bottom edge blur for the content column. It eases out as the end of the article
 * comes into view. Measuring against the article, not the document, keeps the blur off the
 * last items (pager, feedback, comments) even though the site footer extends the page below it.
 */
export function ContentBlur() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current;
    const article = el?.parentElement;
    if (!el || !article) return;
    let raf = 0;
    const tick = () => {
      raf = 0;
      const remaining = article.getBoundingClientRect().bottom - window.innerHeight;
      el.style.opacity = String(Math.max(0, Math.min(1, remaining / 160)));
    };
    const sched = () => { if (!raf) raf = requestAnimationFrame(tick); };
    tick();
    const ro = new ResizeObserver(sched);
    ro.observe(article);
    window.addEventListener('scroll', sched, { passive: true });
    window.addEventListener('resize', sched);
    return () => { ro.disconnect(); window.removeEventListener('scroll', sched); window.removeEventListener('resize', sched); if (raf) cancelAnimationFrame(raf); };
  }, []);
  return (
    <div ref={ref} className="progressive-blur bottom-blur docs-blur" aria-hidden="true">
      <div className="layer blur-1" /><div className="layer blur-2" /><div className="layer blur-3" /><div className="layer blur-4" />
      <div className="layer blur-5" /><div className="layer blur-6" /><div className="layer blur-7" /><div className="layer blur-8" />
    </div>
  );
}
