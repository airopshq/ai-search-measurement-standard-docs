# AI Search Measurement Standard: Docs

The documentation for the AI Search Measurement Standard (ASMS), an open, working framework for measuring AI search, initiated by AirOps. It covers topic mapping, prompt volume, and AI Search Impressions.

This repository holds the docs and is the home for public discussion of the standard in [GitHub Discussions](https://github.com/airopshq/ai-search-measurement-standard-docs/discussions).

**Status:** working draft, not an adopted industry standard. AI Search Impressions estimate weighted exposure, not logged impressions, unique people, revenue, or causal lift. All example datasets and diagrams are constructed examples.

## Run locally

Requires Node.js 24 (pinned in `mise.toml`).

```sh
npm install
npm run dev
```

Open http://localhost:3000. The root redirects to `/docs`.

```sh
npm run build   # production build
npm run lint
```

## Layout

| Path | Contents |
| --- | --- |
| `docs-site/content/docs/` | The pages (MDX). The framework and technical pages are versioned, in `0.1/` and later version folders; the overview, research papers, and changelog are shared. Sidebar order is set in each folder's `meta.json`. See [`docs-site/VERSIONING.md`](docs-site/VERSIONING.md). |
| `docs-site/src/components/` | Components used in the pages (`<Figure>`, `<Motion>`, `<Walkthrough>`, ...) and the docs shell styling. |
| `docs-site/src/lib/` | Page source, layout options, and the data behind the interactive examples. |
| `docs-site/figures/` | Python scripts that draw the figures and animations (see `docs-site/figures/README.md`). |
| `app/(docs)/` | Next.js routes, root layout, and global docs CSS. |
| `public/` | Generated figures (`figures/`), animations (`motion/`), papers, example datasets, images, and fonts. |

## Contributing

Questions and comments on the standard belong in [Discussions](https://github.com/airopshq/ai-search-measurement-standard-docs/discussions). For corrections to the docs, open a pull request that edits the files under `docs-site/content/docs/`. Small fixes can go into a published version; substantive changes go into the next version (see [`docs-site/VERSIONING.md`](docs-site/VERSIONING.md)).

## License

[MIT](LICENSE)
