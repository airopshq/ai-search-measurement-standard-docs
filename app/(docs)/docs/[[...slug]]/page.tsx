import { source } from '@docs/lib/source';
import {
  DocsBody,
  DocsDescription,
  DocsPage,
  DocsTitle,
  MarkdownCopyButton,
  ViewOptionsPopover,
} from 'fumadocs-ui/layouts/docs/page';
import { notFound } from 'next/navigation';
import { Fragment, Suspense, type ComponentProps } from 'react';
import { getMDXComponents } from '@docs/components/mdx';
import type { Metadata } from 'next';
import { createRelativeLink } from 'fumadocs-ui/mdx';
import { getPageMarkdownUrl, gitConfig } from '@docs/lib/shared';
import styles from '@docs/components/docs-shell.module.css';
import { StepTrail } from '@docs/components/step-trail';
import { methodStages } from '@docs/lib/method-steps';
import { ContentBlur } from '@docs/components/content-blur';
import { SidebarToc } from '@docs/components/sidebar-toc';
import { VersionNotice } from '@docs/components/version-notice';
import { latestVersion, resolveDocsHref, versionOf, withoutVersion } from '@docs/lib/versions';

// `params` is URL data, so it can't be part of the App Shell that Partial Prefetching shares across
// every /docs link. The sidebar layout stays in the shell; the article resolves inside Suspense.
// Every slug comes from generateStaticParams, so full page loads are still fully prerendered HTML.
export default function Page(props: PageProps<'/docs/[[...slug]]'>) {
  return (
    <Suspense fallback={<ArticleSkeleton />}>
      <Article params={props.params} />
    </Suspense>
  );
}

function ArticleSkeleton() {
  return (
    <DocsPage
      tableOfContent={{ enabled: false }}
      tableOfContentPopover={{ enabled: false }}
      breadcrumb={{ enabled: false }}
      footer={{ enabled: false }}
      className={styles.article}
      aria-busy="true"
    >
      <p className={styles.eyebrow}>The AI Search Measurement Standard</p>
      <div className={styles.skeleton} aria-hidden="true">
        <span data-line="title" />
        <span data-line="description" />
        <span />
        <span />
        <span data-line="short" />
      </div>
    </DocsPage>
  );
}

async function Article({ params: paramsPromise }: Pick<PageProps<'/docs/[[...slug]]'>, 'params'>) {
  const params = await paramsPromise;
  const page = source.getPage(params.slug);
  if (!page) notFound();

  const MDX = page.data.body;
  const markdownUrl = getPageMarkdownUrl(page).url;
  const version = versionOf(page.url);
  const stage = methodStages.find(s => s.href === withoutVersion(page.url));
  // MDX links are written without a version and open the version of the page they're on.
  const RelativeLink = createRelativeLink(source, page);
  const DocsAnchor = ({ href, ...props }: ComponentProps<'a'>) => (
    <RelativeLink {...props} href={href ? resolveDocsHref(href, version) : href} />
  );

  return (
    <DocsPage
      toc={page.data.toc}
      tableOfContent={{ enabled: false }}
      tableOfContentPopover={{ enabled: false }}
      full={page.data.full}
      className={styles.article}
      breadcrumb={{ className: styles.breadcrumb }}
      footer={{ className: styles.pager }}
    >
      <SidebarToc items={page.data.toc.map(({ url, depth }) => ({ url, depth }))} labels={page.data.toc.map((i) => <Fragment key={i.url}>{i.title}</Fragment>)} />
      <p className={styles.eyebrow}>The AI Search Measurement Standard</p>
      {version && <VersionNotice version={version} path={page.url} />}
      <DocsTitle id="main-content" tabIndex={-1} className={styles.title}>{page.data.title}</DocsTitle>
      <DocsDescription className={styles.description}>{page.data.description}</DocsDescription>
      {stage && <StepTrail current={stage.id} version={version} />}
      <div className={styles.meta}>
        <div className={styles.actions}>
          <MarkdownCopyButton markdownUrl={markdownUrl} className={styles.action} />
          <ViewOptionsPopover
            className={styles.action}
            markdownUrl={markdownUrl}
            githubUrl={`https://github.com/${gitConfig.user}/${gitConfig.repo}/blob/${gitConfig.branch}/docs-site/content/docs/${page.path}`}
          />
        </div>
      </div>
      <DocsBody className={styles.body} data-docs-body>
        <MDX
          components={getMDXComponents({
            // relative file paths (./prompt-volume) and unversioned /docs links both resolve
            a: DocsAnchor,
          })}
        />
      </DocsBody>
      <ContentBlur />
    </DocsPage>
  );
}

export async function generateStaticParams() {
  return source.generateParams();
}

export async function generateMetadata(props: PageProps<'/docs/[[...slug]]'>): Promise<Metadata> {
  const params = await props.params;
  const page = source.getPage(params.slug);
  if (!page) notFound();

  const version = versionOf(page.url);
  return {
    title: page.data.title,
    description: page.data.description,
    // Only the latest published version is indexed; older versions and drafts stay reachable.
    ...(version && version.id !== latestVersion.id ? { robots: { index: false, follow: true } } : {}),
  };
}
