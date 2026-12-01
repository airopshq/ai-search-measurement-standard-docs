import Link from 'next/link';
import { FileText } from 'lucide-react';
import { researchPapers, type ResearchSlug } from '@docs/lib/research';
import styles from './research-library.module.css';

export function ResearchLibrary() {
  return <div className={`${styles.library} not-prose`}>{researchPapers.map(paper => (
    <article className={styles.paper} key={paper.slug}>
      <h3><Link href={`/docs/research/${paper.slug}`}>{paper.title}</Link></h3>
      <p className={styles.edition}>{paper.byline}</p>
      <div className={styles.links}><a href={paper.pdf}><FileText size={16} aria-hidden="true" />Read the paper (PDF)</a></div>
    </article>
  ))}</div>;
}

export function PaperLink({ slug }: { slug: ResearchSlug }) {
  const paper = researchPapers.find(p => p.slug === slug)!;
  return <div className={`${styles.download} not-prose`}>
    <p className={styles.edition}><em>{paper.title}</em> · {paper.byline}</p>
    <div className={styles.links}><a href={paper.pdf}><FileText size={16} aria-hidden="true" />Read the paper (PDF)</a></div>
  </div>;
}
