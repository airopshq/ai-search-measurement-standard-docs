'use client';

import Link from 'next/link';
import { useEffect, useId, useRef, useState } from 'react';
import { usePathname } from 'next/navigation';
import { Check, ChevronDown } from 'lucide-react';
import {
  latestVersion, versionLabel, versionLandingSlug, versionOf, versions, withoutVersion, type DocsVersion,
} from '@docs/lib/versions';
import { useDocsVersion, useVersionPages } from './docs-version';
import styles from './version-switcher.module.css';

function versionNote(version: DocsVersion) {
  if (version.status === 'draft') return 'Draft, in progress';
  const date = version.published ? `Published ${version.published}` : '';
  if (version.id === latestVersion.id) return date ? `Latest · ${date}` : 'Latest';
  return date || 'Older version';
}

/**
 * The docs version, at the top of the sidebar. It opens a list of the versions; picking one opens
 * the same page in that version, at the same section, or the version's first page when the page
 * doesn't exist there.
 */
export function VersionSwitcher() {
  const id = useId();
  const pathname = usePathname() ?? '';
  const current = useDocsVersion();
  const pages = useVersionPages();
  const [open, setOpen] = useState(false);
  const [hash, setHash] = useState('');
  const ref = useRef<HTMLDivElement>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);

  // Close when the page changes, on Escape, or on a click outside the menu.
  useEffect(() => setOpen(false), [pathname]);
  useEffect(() => {
    if (!open) return;
    setHash(window.location.hash);
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      setOpen(false);
      buttonRef.current?.focus();
    };
    const onDown = (event: MouseEvent) => {
      if (!ref.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener('keydown', onKey);
    document.addEventListener('mousedown', onDown);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('mousedown', onDown);
    };
  }, [open]);

  const hrefIn = (target: DocsVersion) => {
    if (versionOf(pathname)) {
      const same = `/docs/${target.id}${withoutVersion(pathname).slice('/docs'.length)}`;
      if (pages[target.id]?.includes(same)) return `${same}${hash}`;
    }
    return `/docs/${target.id}/${versionLandingSlug}`;
  };

  return (
    <div className={styles.menu} ref={ref}>
      <button
        ref={buttonRef}
        type="button"
        className={styles.button}
        aria-expanded={open}
        aria-controls={`${id}-list`}
        onClick={() => setOpen((value) => !value)}
      >
        <span className="sr-only">Docs version: </span>
        {versionLabel(current)}
        <ChevronDown className={styles.chevron} aria-hidden="true" />
      </button>
      {open && (
        <nav id={`${id}-list`} className={styles.list} aria-label="Docs versions">
          <ul>
            {versions.map((version) => (
              <li key={version.id}>
                <Link
                  href={hrefIn(version)}
                  className={styles.item}
                  aria-current={version.id === current.id && versionOf(pathname) ? 'page' : undefined}
                  onClick={() => setOpen(false)}
                >
                  <span className={styles.label}>
                    {versionLabel(version)}
                    {version.id === current.id && <Check className={styles.check} aria-hidden="true" />}
                  </span>
                  <span className={styles.note}>{versionNote(version)}</span>
                </Link>
              </li>
            ))}
          </ul>
          <Link href="/docs/changelog" className={styles.changelog} onClick={() => setOpen(false)}>
            What changed in each version
          </Link>
        </nav>
      )}
    </div>
  );
}
