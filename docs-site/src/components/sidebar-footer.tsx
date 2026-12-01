'use client';

import { useDocsLayout } from 'fumadocs-ui/layouts/docs';
import styles from './docs-shell.module.css';

/** Search and theme switch, pinned to the bottom of the left navigation. */
export function SidebarFooter() {
  const { slots } = useDocsLayout();
  const Search = slots.searchTrigger ? slots.searchTrigger.full : null;
  const ThemeSwitch = slots.themeSwitch || null;
  return (
    <div className={styles.sbFooter}>
      {Search && <Search hideIfDisabled className={styles.search} />}
      {ThemeSwitch && <ThemeSwitch className={styles.theme} />}
    </div>
  );
}
