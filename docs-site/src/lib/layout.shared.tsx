import type { BaseLayoutProps } from 'fumadocs-ui/layouts/shared';
import { gitConfig } from './shared';
import { DocsBrand } from '@docs/components/docs-brand';

/** Shared Fumadocs options. The page tree is the only sidebar navigation. */
export function baseOptions(): BaseLayoutProps {
  return {
    nav: { title: <DocsBrand />, url: '/docs' },
    links: [],
    githubUrl: `https://github.com/${gitConfig.user}/${gitConfig.repo}`,
  };
}
