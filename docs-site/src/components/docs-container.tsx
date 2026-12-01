'use client';

import type { ComponentProps } from 'react';
import { Container } from 'fumadocs-ui/layouts/docs/slots/container';
import styles from './docs-shell.module.css';

/**
 * Replaces the Fumadocs container slot. Adds one horizontal site header above the
 * Fumadocs grid (desktop and tablet) and scopes the warm editorial theme. Below 768px
 * the stock Fumadocs mobile bar and drawer take over.
 */
export function DocsContainer({ className, ...props }: ComponentProps<'div'>) {

  return (
    <div className={styles.root}>
      <header className={styles.header} aria-hidden="true" />
      <Container {...props} className={[styles.container, className].filter(Boolean).join(' ')} />
    </div>
  );
}
