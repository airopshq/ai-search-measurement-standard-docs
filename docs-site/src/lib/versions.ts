/**
 * Docs versions, newest first. Each one has its own copy of the framework and technical pages in
 * docs-site/content/docs/<id>/, served at /docs/<id>/... The overview, the research papers, and the
 * changelog are shared: one copy at /docs/..., not tied to a version.
 *
 * Only the first entry can be a draft. A URL without a version, such as /docs/topic-mapping, opens
 * the latest published version, never the draft.
 *
 * To start a new version: copy the latest version's folder to a new id, add the id here (as a draft
 * until it's ready), and add a section for it to changelog.mdx.
 *
 * This file has no imports so next.config.ts can read it too.
 */
export type DocsVersion = {
  id: string;
  status: 'published' | 'draft';
  /** Publish date (YYYY-MM-DD), shown in the version menu. */
  published?: string;
};

export const versions: readonly DocsVersion[] = [{ id: '0.1', status: 'published' }];

const latestPublished = versions.find((version) => version.status === 'published');
if (!latestPublished) throw new Error('docs versions: at least one version must be published');

/** The version an unversioned URL opens. */
export const latestVersion: DocsVersion = latestPublished;

export const docsBase = '/docs';

/** First path segments under /docs that belong to the shared (unversioned) pages. */
export const sharedSections = ['research', 'changelog'] as const;

/** The version's name in the version menu, such as "Version 0.1" or "Draft 0.2". */
export function versionLabel(version: DocsVersion): string {
  return `${version.status === 'draft' ? 'Draft' : 'Version'} ${version.id}`;
}

/** Where /docs/<version> itself goes. */
export const versionLandingSlug = 'topic-mapping';

export function findVersion(id: string | undefined): DocsVersion | undefined {
  return versions.find((version) => version.id === id);
}

function docsSegments(pathname: string): string[] | undefined {
  if (pathname !== docsBase && !pathname.startsWith(`${docsBase}/`)) return;
  return pathname.slice(docsBase.length).split('/').filter(Boolean);
}

/** The version a docs path belongs to, such as 0.1 for /docs/0.1/topic-mapping. */
export function versionOf(pathname: string): DocsVersion | undefined {
  return findVersion(docsSegments(pathname)?.[0]);
}

/** Whether a docs path is one of the shared pages, including the overview at /docs. */
export function isSharedDocsPath(pathname: string): boolean {
  const segments = docsSegments(pathname);
  if (!segments) return false;
  const first = segments[0]?.replace(/\.md$/, '');
  return first === undefined || (sharedSections as readonly string[]).includes(first);
}

/** The path without its version, such as /docs/topic-mapping for /docs/0.1/topic-mapping. */
export function withoutVersion(pathname: string): string {
  const segments = docsSegments(pathname);
  if (!segments || !findVersion(segments[0])) return pathname;
  return [docsBase, ...segments.slice(1)].join('/');
}

/**
 * Points a docs link at a version. Links are written without a version (/docs/technical/matching)
 * and resolve to the version of the page they're on. Links that already name a version, links to
 * shared pages, and links outside /docs are left alone.
 */
export function resolveDocsHref(href: string, version: DocsVersion = latestVersion): string {
  const match = /^([^?#]*)(.*)$/.exec(href);
  if (!match) return href;
  const [, path, rest] = match;
  const segments = docsSegments(path);
  if (!segments || segments.length === 0) return href;
  if (findVersion(segments[0]) || isSharedDocsPath(path)) return href;
  return `${docsBase}/${version.id}/${segments.join('/')}${rest}`;
}
