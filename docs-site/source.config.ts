import { defineConfig } from 'fumadocs-mdx/config';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

export default defineConfig({
  mdxOptions: {
    remarkPlugins: [remarkMath],
    rehypePlugins: (plugins) => [
      [
        rehypeKatex,
        {
          strict: 'error',
          throwOnError: true,
          macros: { '\\nicefrac': '{}^{#1}\\!/\\!{}_{#2}' },
        },
      ],
      ...plugins,
    ],
  },
});
