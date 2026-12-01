'use client';

import { useEffect, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import styles from './sidebar-toc.module.css';

type Item = { url: string; depth: number };
const HOST_ATTR = 'data-sidebar-toc-host';
const SIDEBARS = ["[id='nd-sidebar']", "[id='nd-sidebar-mobile']"];

/**
 * Renders the page's "On this page" headings as a submenu under the active page link in the
 * left navigation. The sidebar is owned by Fumadocs, so a host element is added after the
 * active link and the list is portaled into it.
 */
export function SidebarToc({ items, labels }: { items: Item[]; labels: ReactNode[] }) {
  const [hosts, setHosts] = useState<HTMLElement[]>([]);
  const [active, setActive] = useState<string>('');
  const [progress, setProgress] = useState<number[]>([]);

  useEffect(() => {
    const created = new Set<HTMLElement>();
    const sync = () => {
      const next: HTMLElement[] = [];
      for (const sel of SIDEBARS) {
        const link = document.querySelector<HTMLElement>(`${sel} a[data-active='true']`);
        if (!link) continue;
        let host = link.nextElementSibling as HTMLElement | null;
        if (!host?.hasAttribute(HOST_ATTR)) {
          host = document.createElement('div');
          host.setAttribute(HOST_ATTR, '');
          link.insertAdjacentElement('afterend', host);
          created.add(host);
        }
        next.push(host);
      }
      setHosts((prev) => (prev.length === next.length && prev.every((h, i) => h === next[i]) ? prev : next));
    };
    sync();
    const mo = new MutationObserver(sync);
    mo.observe(document.body, { childList: true, subtree: true });
    return () => {
      mo.disconnect();
      created.forEach((h) => h.remove());
      document.querySelectorAll(`[${HOST_ATTR}]`).forEach((h) => h.remove());
    };
  }, []);

  // One scroll model drives both the active heading and the bars: a section fills as the reading
  // line (140px from the top) travels from its heading to the next one, and the last section
  // completes when the page reaches the bottom.
  useEffect(() => {
    const ids = items.map((i) => decodeURIComponent(i.url.slice(1)));
    const els = ids.map((id) => document.getElementById(id));
    const end = document.querySelector<HTMLElement>('[data-docs-body]');
    let raf = 0;
    const calc = () => {
      raf = 0;
      const line = Math.max(120, window.innerHeight * 0.38);
      const remaining = document.documentElement.scrollHeight - window.innerHeight - window.scrollY;
      const tops = els.map((e) => (e ? e.getBoundingClientRect().top : Infinity));
      // the first section starts at the very top of the page, not at its heading
      if (tops.length) tops[0] = Math.min(tops[0], -window.scrollY + 0);
      const bodyEnd = end ? end.getBoundingClientRect().bottom : Infinity;
      // the reading line can't travel past the point where the page stops scrolling
      const lastReach = line + Math.max(0, remaining);
      const p = tops.map((t, i) => {
        const last = i + 1 >= tops.length;
        const next = last ? Math.min(bodyEnd, lastReach) : tops[i + 1];
        const span = next - t;
        if (remaining <= 2 && last) return 1;
        return span > 0 ? Math.max(0, Math.min(1, (line - t) / span)) : t <= line ? 1 : 0;
      });
      setProgress(p);
      let cur = -1;
      tops.forEach((t, i) => { if (t <= line + 1) cur = i; });
      setActive(ids[Math.max(cur, 0)] ?? '');
    };
    const sched = () => { if (!raf) raf = requestAnimationFrame(calc); };
    calc();
    window.addEventListener('scroll', sched, { passive: true });
    window.addEventListener('resize', sched);
    return () => { window.removeEventListener('scroll', sched); window.removeEventListener('resize', sched); if (raf) cancelAnimationFrame(raf); };
  }, [items]);

  if (!items.length) return null;
  return (
    <>
      {hosts.map((host, n) =>
        createPortal(
          <ul className={styles.list} aria-label="On this page">
            {items.map((item, i) => {
              const id = decodeURIComponent(item.url.slice(1));
              return (
                <li key={item.url} data-depth={Math.min(item.depth, 4)}>
                  <a href={item.url} className={styles.link} style={{ ['--p' as string]: progress[i] ?? 0 }} data-current={active === id || undefined} data-read={(progress[i] ?? 0) >= 0.999 || undefined} aria-current={active === id ? 'location' : undefined}>
                    {labels[i]}
                  </a>
                </li>
              );
            })}
          </ul>,
          host,
          `toc-${n}`,
        ),
      )}
    </>
  );
}
