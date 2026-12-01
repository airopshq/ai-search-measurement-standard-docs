# Docs versions

How the docs at `/docs` are versioned, and how to start and publish a version.

## The model

The framework is published in numbered versions: `0.1`, `0.2`, … `1.0`. Each version has its own copy of the pages that make up the framework, so a reader (or anyone citing it) can point at exactly what a version said, even after later versions change it.

Pages are either **versioned** or **shared**:

| Kind | Pages | Source | URL |
| --- | --- | --- | --- |
| Versioned | Topic mapping, Prompt volume, AI Search Impressions, Measurement, Technical methodology (all of it), Glossary, Quickstart, Validation | `content/docs/<version>/` | `/docs/<version>/<page>`, for example `/docs/0.1/technical/matching` |
| Shared | Overview, Research papers, Changelog | `content/docs/` | `/docs`, `/docs/research/...`, `/docs/changelog` |

Shared pages have one copy that covers every version. The research papers have their own versions, so they aren't tied to the framework's.

## Where things live

Paths are relative to `docs-site/`, so `src/lib/versions.ts` is `docs-site/src/lib/versions.ts` from the repository root.

| File | What it does |
| --- | --- |
| `src/lib/versions.ts` | The list of versions and the URL helpers. **The one place to change when adding or publishing a version.** |
| `content/docs/<version>/` | One folder per version. Its `meta.json` sets the sidebar order for that version's pages. |
| `content/docs/meta.json` | Top-level sidebar order. `"..."` picks up every version folder, so it doesn't need editing for a new version. |
| `content/docs/changelog.mdx` | What changed in each version. |
| `src/lib/version-tree.ts` | Builds one sidebar per version: the shared pages with that version's pages in place of its folder. |
| `src/components/versioned-docs-layout.tsx` | Shows the sidebar of the version being read. |
| `src/components/version-switcher.tsx` | The version menu at the top of the sidebar. |
| `src/components/version-notice.tsx` | The notice on older versions and drafts. |
| `../next.config.ts` | Redirects URLs without a version to the latest published version. |

## Versions: draft and published

`versions` in `src/lib/versions.ts` lists the versions, newest first:

```ts
export const versions: readonly DocsVersion[] = [
  { id: '0.2', status: 'draft' },
  { id: '0.1', status: 'published', published: '2026-12-01' },
];
```

`published` is the publish date (`YYYY-MM-DD`). It's optional and only shown in the version menu.

- **Published** versions are finished. The newest published version is the **latest**: URLs without a version open it, and it's the only version search engines index.
- **Draft**: only the first entry can be a draft. It's reachable at `/docs/<version>/...` and in the version menu as "Draft 0.2", but URLs without a version never open it. Its pages say it's a draft and are hidden from search engines (`noindex`).
- **Older** published versions stay online. Their pages say a newer version exists, link to the same page in the latest version, and are hidden from search engines.

Published versions aren't locked. You can still fix a typo in `content/docs/0.1/`, but substantive changes belong in the next version, with a changelog entry.

## URLs and redirects

| You open | You get |
| --- | --- |
| `/docs/0.1/topic-mapping` | That version's page |
| `/docs/topic-mapping` | 307 redirect to the latest published version, `/docs/0.1/topic-mapping` |
| `/docs/topic-mapping.md` | 307 redirect to `/docs/0.1/topic-mapping.md` (the Markdown copy) |
| `/docs/0.1` | 307 redirect to that version's first page (`versionLandingSlug`, Topic mapping) |
| `/docs/ai-search-units` (a renamed page) | 308 redirect to the page's current name in the latest version |

The unversioned redirects are temporary (307) because "latest" moves when a new version is published. They're generated in `next.config.ts` from the pages in the latest published version's folder, so a page that exists only in an older version has no unversioned URL.

## Writing links

Write links between docs pages **without a version**: `[matching](/docs/technical/matching)`. On a versioned page they point at that page's own version, so `0.1` pages link to `0.1` and `0.2` pages link to `0.2`. On shared pages they point at the latest published version. Relative links such as `./prompt-volume` also work inside a version folder.

Write a version only to point at one on purpose, for example in the changelog: `[the 0.1 spec](/docs/0.1/topic-mapping)`.

This resolution covers MDX links, `ReadingGuide`, `ExposureLab`, the step trail, and the walkthrough's Method link. A new component that links to versioned pages should use `DocsLink` (`src/components/docs-link.tsx`) or `useDocsHref`, or call `resolveDocsHref` in a server component.

## Start a new version

1. Copy the latest version's folder to the new number:
   ```sh
   cp -R docs-site/content/docs/0.1 docs-site/content/docs/0.2
   ```
2. In the new folder's `meta.json`, change `"title"` to `"Version 0.2"`.
3. Add the version at the top of `versions` in `src/lib/versions.ts` as a draft:
   ```ts
   { id: '0.2', status: 'draft' },
   ```
4. Add a `## Version 0.2 (draft) [#v0-2]` section at the top of `content/docs/changelog.mdx`.
5. Restart `npm run dev`. The redirects in `next.config.ts` read the version list once at startup.

Then edit the pages in `content/docs/0.2/`. Leave `0.1` as it was published.

## Publish a version

1. In `src/lib/versions.ts`, change the draft's status to `'published'` and add its `published` date. It becomes the latest: URLs without a version now open it, and the previous version gets the "newer version" notice.
2. In `changelog.mdx`, drop "(draft)" from its heading and add the publish date.
3. Restart the dev server and check a few redirects, for example `/docs/topic-mapping`.

## Add, rename, or remove a page

- **Add** a page to the current draft (or the latest version, for a page that belongs to it). Create the `.mdx` file in its folder and list it in that folder's `meta.json`.
- **Rename** a page in a new version: rename the file there, then add the old name to the renamed-pages list in `next.config.ts`, so old unversioned links still land on the right page. Older versions keep the old name at their own URLs.
- **Remove** a page from a new version: delete it only from that version's folder. Older versions keep it, and the version menu sends readers to the new version's first page when the page they're on doesn't exist there.

## The version menu

The button at the top of the sidebar shows the version being read, such as "Version 0.1" or "Draft 0.2". It opens a list of every version with a note under each ("Latest", the publish date, or "Draft, in progress"), a check on the current one, and a link to the changelog. Each version is a link, so it can be opened in a new tab.

Picking a version keeps your place: it opens the same page in that version, at the same section, or that version's first page when the page doesn't exist there. On shared pages it opens the chosen version's first page. Shared pages always show the latest published version's sidebar. Escape or a click outside closes the menu.

## Comments

Comments on the docs pages are this repository's [Page discussions](https://github.com/airopshq/ai-search-measurement-standard-docs/discussions), shown on each page through [giscus](https://giscus.app): one discussion per page URL, so each version's pages have their own threads. Comments posted on GitHub show on the page too.

giscus matches a page to a discussion by the SHA-1 hash of the page URL in the discussion's body, not by its title. To start a page's thread from GitHub, create a discussion in Page discussions titled with the page URL, and put the hash anywhere in the body:

```sh
printf '%s' '/docs/0.1/topic-mapping' | shasum -a 1
```

```md
<!-- sha1: 23c2a1ca5c07e3823c784d07ad5615fda4732096 -->
```

Use the exact URL, with the version and without a trailing slash or `#section`. Renaming or moving a page starts a new thread, so keep page URLs stable.

## Markdown copies

Each page's Markdown copy is at its URL plus `.md`, for example `/docs/0.1/topic-mapping.md`.

## Known limits

- Search covers every version. Once there are several versions, the same page can appear once per version.
- Changes to `src/lib/versions.ts` need a dev-server restart before the redirects follow them. Builds always pick them up.
- Published versions aren't frozen by a check. If that becomes important, a build step could record a hash of each published page and fail when one changes.
