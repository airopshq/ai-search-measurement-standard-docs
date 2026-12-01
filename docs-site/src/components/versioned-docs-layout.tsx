'use client';

import type { ComponentProps } from 'react';
import { DocsLayout } from 'fumadocs-ui/layouts/docs';
import type * as PageTree from 'fumadocs-core/page-tree';
import { useDocsVersion, VersionPagesProvider } from './docs-version';

type Props = Omit<ComponentProps<typeof DocsLayout>, 'tree'> & {
  trees: Record<string, PageTree.Root>;
  pages: Record<string, string[]>;
};

/** Fumadocs' docs layout with the sidebar of the version being read (see getVersionTrees). */
export function VersionedDocsLayout({ trees, pages, ...props }: Props) {
  const version = useDocsVersion();
  return (
    <VersionPagesProvider pages={pages}>
      <DocsLayout tree={trees[version.id]!} {...props} />
    </VersionPagesProvider>
  );
}
