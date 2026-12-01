import { baseOptions } from '@docs/lib/layout.shared';
import { getVersionPageUrls, getVersionTrees } from '@docs/lib/version-tree';
import { SidebarFooter } from '@docs/components/sidebar-footer';
import { DocsContainer } from '@docs/components/docs-container';
import { VersionedDocsLayout } from '@docs/components/versioned-docs-layout';
import { VersionSwitcher } from '@docs/components/version-switcher';

export default function Layout({ children }: LayoutProps<'/docs'>) {
  return (
    <VersionedDocsLayout
      trees={getVersionTrees()}
      pages={getVersionPageUrls()}
      slots={{ container: DocsContainer }}
      // Every docs page is prerendered, so a per-link prefetch is served from static output and
      // carries the article itself. Navigation then skips the page's Suspense fallback.
      sidebar={{ banner: <VersionSwitcher />, footer: <SidebarFooter />, collapsible: false, prefetch: true }}
      {...baseOptions()}
    >
      {children}
    </VersionedDocsLayout>
  );
}
