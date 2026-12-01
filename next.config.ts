import type { NextConfig } from "next";
import { createMDX } from "fumadocs-mdx/next";
import { readdirSync } from "node:fs";
import { join } from "node:path";
import { latestVersion, resolveDocsHref, versionLandingSlug, versions } from "./docs-site/src/lib/versions";

// The measurement docs live in docs-site/ and render at /docs (app/(docs)). MDX content is compiled by fumadocs-mdx.
const withMDX = createMDX({ configPath: "docs-site/source.config.ts" });

// The latest published version's page slugs, such as "topic-mapping" and "technical/matching".
function latestDocsSlugs(): string[] {
  const root = join(process.cwd(), "docs-site/content/docs", latestVersion.id);
  return readdirSync(root, { recursive: true, encoding: "utf8" })
    .filter((file) => file.endsWith(".mdx"))
    .map((file) => file.replace(/\.mdx$/, "").replace(/(^|\/)index$/, ""))
    .filter(Boolean)
    .sort();
}

// Docs URLs without a version open the latest published version. Temporary (307), since "latest"
// moves when a new version is published.
function docsVersionRedirects() {
  return [
    ...latestDocsSlugs().flatMap((slug) => [
      { source: `/docs/${slug}`, destination: `/docs/${latestVersion.id}/${slug}`, permanent: false },
      { source: `/docs/${slug}.md`, destination: `/docs/${latestVersion.id}/${slug}.md`, permanent: false },
    ]),
    ...versions.map(({ id }) => ({ source: `/docs/${id}`, destination: `/docs/${id}/${versionLandingSlug}`, permanent: false })),
  ];
}

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  async redirects() {
    return [
      // This repository only holds the docs, so the root opens them.
      { source: "/", destination: "/docs", permanent: false },
      // Renamed pages, from before the docs had versions. Permanent for the old name; the target is the latest version.
      ...[
        ["/docs/measurement-paths", "/docs/measurement"],
        ["/docs/ai-search-units", "/docs/ai-search-impressions"],
        ["/docs/technical/demand-estimation", "/docs/technical/matching"],
        ["/docs/technical/exposure-estimation", "/docs/technical/answer-states"],
      ].map(([source, destination]) => ({ source, destination: resolveDocsHref(destination), permanent: true })),
      ...docsVersionRedirects(),
    ];
  },
};

export default withMDX(nextConfig);
