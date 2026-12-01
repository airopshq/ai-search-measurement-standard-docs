import type * as PageTree from 'fumadocs-core/page-tree';
import { source } from './source';
import { type DocsVersion, findVersion, versionOf, versions } from './versions';

function firstUrl(node: PageTree.Node): string | undefined {
  if (node.type === 'page') return node.url;
  if (node.type !== 'folder') return;
  if (node.index) return node.index.url;
  for (const child of node.children) {
    const url = firstUrl(child);
    if (url) return url;
  }
}

/** The version a top-level folder holds, such as 0.1 for docs-site/content/docs/0.1/. */
function folderVersion(node: PageTree.Node): DocsVersion | undefined {
  if (node.type !== 'folder') return;
  const url = firstUrl(node);
  const version = url ? versionOf(url) : undefined;
  return version && url?.startsWith(`/docs/${version.id}/`) ? version : undefined;
}

/**
 * One sidebar per version: the shared pages (overview, research, changelog) with that version's
 * pages spliced in where its folder sits, and the other versions left out.
 */
export function getVersionTrees(): Record<string, PageTree.Root> {
  const tree = source.getPageTree();
  return Object.fromEntries(
    versions.map((version) => [
      version.id,
      {
        ...tree,
        $id: `docs-${version.id}`,
        children: tree.children.flatMap((node) => {
          const own = folderVersion(node);
          if (!own || node.type !== 'folder') return [node];
          return own.id === version.id ? node.children : [];
        }),
      } satisfies PageTree.Root,
    ]),
  );
}

/** Every page URL in each version, so the switcher can tell whether a page exists in another version. */
export function getVersionPageUrls(): Record<string, string[]> {
  const urls: Record<string, string[]> = Object.fromEntries(versions.map(({ id }) => [id, []]));
  for (const page of source.getPages()) {
    const version = findVersion(page.slugs[0]);
    if (version) urls[version.id]!.push(page.url);
  }
  return urls;
}
