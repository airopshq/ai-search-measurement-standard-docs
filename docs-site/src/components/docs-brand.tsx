import styles from './docs-shell.module.css';

/** Text wordmark for the documentation shell, set in Serrif. Rendered inside a link. */
export function DocsBrand() {
  return <span className={styles.brandText}>AI Search Measurement Standard</span>;
}
