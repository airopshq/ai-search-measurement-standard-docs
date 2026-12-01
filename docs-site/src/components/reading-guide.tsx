import { DocsLink } from './docs-link';
import { ArrowUpRight } from 'lucide-react';
import styles from './reading-guide.module.css';

const guides = {
  framework: [
    { title: 'Topic mapping', description: 'Define the buyer questions and the scope of your measurement.', href: '/docs/topic-mapping' },
    { title: 'Prompt volume', description: 'Estimate how often those questions are asked.', href: '/docs/prompt-volume' },
    { title: 'AI Search Impressions', description: 'Weight brand presence by demand to estimate exposure.', href: '/docs/ai-search-impressions' },
    { title: 'Measurement', description: 'Use AI Search Impressions in marketing mix modeling.', href: '/docs/measurement' },
  ],
  depth: [
    { title: 'Quickstart', description: 'Build a first measurement plan: scope, inputs, and a reporting checklist.', href: '/docs/quickstart' },
    { title: 'Technical methodology', description: 'Inspect the estimands, equations, data contracts, and assumptions.', href: '/docs/technical' },
    { title: 'Research papers', description: 'Read the underlying studies, findings, and full PDFs.', href: '/docs/research' },
    { title: 'Worked example', description: 'Run a synthetic calculation with downloadable inputs and code.', href: '/docs/technical/worked-example' },
  ],
  technical: [
    { title: 'Demand', description: 'Fix the prompts, match panel messages, correct, reweight, scale, and spread over weeks.', href: '/docs/technical/question-history' },
    { title: 'Brand answers', description: 'Classify tracked answers into six states, score them, and smooth noisy periods.', href: '/docs/technical/answer-states' },
    { title: 'Combine', description: 'Multiply demand by score, add up, and export one series per category.', href: '/docs/technical/aggregation-export' },
    { title: 'Instrument validation', description: 'Test design, confidence intervals, and equivalence decisions.', href: '/docs/technical/instrument-validation' },
    { title: 'Worked example', description: 'Work through the whole calculation with one synthetic dataset.', href: '/docs/technical/worked-example' },
  ],
};

export function ReadingGuide({ section }: { section: keyof typeof guides }) {
  return <ol className={`${styles.list} not-prose`}>{guides[section].map((guide, index) => (
    <li key={guide.href}><DocsLink href={guide.href} className={styles.link}>
      <span className={styles.number} aria-hidden="true">{index + 1}</span>
      <span><strong className={styles.title}>{guide.title}</strong><span className={styles.description}>{guide.description}</span></span>
      <ArrowUpRight size={19} className={styles.arrow} aria-hidden="true" />
    </DocsLink></li>
  ))}</ol>;
}
