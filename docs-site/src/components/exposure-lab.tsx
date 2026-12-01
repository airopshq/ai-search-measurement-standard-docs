'use client';

import { useState } from 'react';
import { DocsLink } from './docs-link';
import { ArrowUpRight, Download } from 'lucide-react';
import styles from './exposure-lab.module.css';

const number = new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 });

export function ExposureLab() {
  const [volume, setVolume] = useState(10000);
  const [rate, setRate] = useState(20);
  const [mode, setMode] = useState<'recommendation' | 'composite'>('recommendation');
  // These mention-only proportions are exclusive of recommendations.
  const score = rate / 100 + (mode === 'composite' ? 0.2 * 0.25 + 0.1 * 0.1 : 0);
  const impressions = volume * score;

  function download() {
    const csv = `example,estimated_prompt_volume,recommendation_rate,brand_score,ai_search_impressions\nillustrative,${volume},${rate / 100},${score.toFixed(4)},${impressions.toFixed(2)}\n`;
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'ai-search-impressions-example.csv';
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className={`${styles.lab} not-prose`} data-exposure-lab>
      <p className={styles.caption}>Single-prompt example · Synthetic inputs</p>
      <div className={styles.modes} role="group" aria-label="Scoring method">
        <button type="button" aria-pressed={mode === 'recommendation'} onClick={() => setMode('recommendation')}>Recommendation only</button>
        <button type="button" aria-pressed={mode === 'composite'} onClick={() => setMode('composite')}>Include weighted mentions</button>
      </div>
      <div className={styles.equation}>
        <label className={styles.input}>
          <span>Estimated prompt volume</span>
          <input aria-label="Estimated prompt volume" type="number" min="0" max="1000000000" step="1" value={volume} onChange={e => setVolume(Math.min(1000000000, Math.max(0, Number(e.target.value) || 0)))} />
          <small>messages in one period</small>
        </label>
        <span className={styles.symbol} aria-hidden="true">×</span>
        <div className={styles.score}>
          <span>Brand score</span>
          <strong>{number.format(score * 100)}<em>%</em></strong>
          <label>Recommendation rate <span>{rate}%</span><input aria-label="Recommendation rate" type="range" min="0" max="70" value={rate} onChange={e => setRate(Number(e.target.value))} /></label>
        </div>
        <span className={styles.symbol} aria-hidden="true">=</span>
        <div className={styles.result} data-exposure-result aria-live="polite">
          <span>AI Search Impressions</span><strong>{number.format(impressions)}</strong><small>estimated weighted exposure</small>
        </div>
      </div>
      <p className={styles.explanation}>{mode === 'recommendation' ? 'Each recommendation earns full credit. Change the volume or recommendation rate to see its contribution.' : 'Adds 20% positive mention-only × 0.25 and 10% neutral mention-only × 0.10. These weights are assumptions, not measured conversion values.'} This estimates exposure, not unique people or incremental revenue. The 0–70% slider leaves room for the example’s fixed mention-only proportions.</p>
      <div className={styles.bottom}>
        <DocsLink href="/docs/ai-search-impressions">Full calculation <ArrowUpRight size={16} aria-hidden="true" /></DocsLink>
        <button type="button" onClick={download}><Download size={15} aria-hidden="true" /> Export example</button>
      </div>
    </div>
  );
}
