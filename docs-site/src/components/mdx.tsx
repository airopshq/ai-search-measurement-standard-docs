import defaultMdxComponents from 'fumadocs-ui/mdx';
import type { MDXComponents } from 'mdx/types';
import { PaperLink, ResearchLibrary } from './research-library';
import { ExposureLab } from './exposure-lab';
import { ReadingGuide } from './reading-guide';
import { PanelLab } from './panel-lab';
import { Figure } from './figure';
import { Motion } from './motion';
import { Walkthrough } from './walkthrough';
import { Split } from './split';

export function getMDXComponents(components?: MDXComponents) {
  return {
    ...defaultMdxComponents,
    PaperLink,
    ResearchLibrary,
    ExposureLab,
    ReadingGuide,
    PanelLab,
    Figure,
    Motion,
    Walkthrough,
    Split,
    ...components,
  } satisfies MDXComponents;
}

export const useMDXComponents = getMDXComponents;

declare global {
  type MDXProvidedComponents = ReturnType<typeof getMDXComponents>;
}
