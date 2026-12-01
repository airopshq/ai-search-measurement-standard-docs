'use client';

import { createContext, use, type ReactNode } from 'react';
import { usePathname } from 'next/navigation';
import { latestVersion, resolveDocsHref, type DocsVersion, versionOf } from '@docs/lib/versions';

/** The version a docs page shows: its own on a versioned page, and the latest on shared pages. */
export function useDocsVersion(): DocsVersion {
  return versionOf(usePathname() ?? '') ?? latestVersion;
}

/** A docs link written without a version, pointed at the version of the page it's on. */
export function useDocsHref(href: string): string {
  return resolveDocsHref(href, useDocsVersion());
}

type VersionPages = Record<string, string[]>;
const VersionPagesContext = createContext<VersionPages>({});

export function VersionPagesProvider({ pages, children }: { pages: VersionPages; children: ReactNode }) {
  return <VersionPagesContext value={pages}>{children}</VersionPagesContext>;
}

export function useVersionPages(): VersionPages {
  return use(VersionPagesContext);
}
