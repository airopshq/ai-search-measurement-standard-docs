'use client';

import { useId, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import { blendShares, examplePanels, normalizePanels } from '@docs/lib/panel-normalization';
import styles from './panel-lab.module.css';

const number = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const percent = (value: number) => `${(100 * value).toFixed(1)}%`;
const total = 1_000_000;

export function PanelLab() {
  const [target, setTarget] = useState(60);
  const [size, setSize] = useState(1);
  const [blend, setBlend] = useState(50);
  const id = useId();
  const panels = examplePanels.map((panel, i) => ({ ...panel, messages: panel.messages.map(n => n * (i ? size : 1)), matches: panel.matches.map(n => n * (i ? size : 1)) }));
  const result = normalizePanels(panels, [target / 100, 1 - target / 100], total);
  const blendShare = blendShares(result.separateShares, [blend / 100, 1 - blend / 100])!;
  const series = [
    { name: 'Panel A only', value: result.separateShares[0]! * total, style: styles.barA },
    { name: 'Panel B only', value: result.separateShares[1]! * total, style: styles.barB },
    { name: `${blend}/${100 - blend} blend`, value: blendShare * total, style: styles.barBlend },
    { name: 'Pooled', value: result.pooledVolume, style: styles.barPool },
  ];
  const gap = result.pooledVolume - blendShare * total;
  return <section className={`${styles.lab} not-prose`} aria-labelledby={`${id}-title`}>
    <div className={styles.heading}>
      <div><h3 id={`${id}-title`}>Panel comparison</h3><p>Monthly volume · 1M eligible population messages</p></div>
      <button className={styles.reset} onClick={() => { setTarget(60); setSize(1); setBlend(50); }}>Reset</button>
    </div>
    <div className={styles.controls}>
      <label>Target share: ages 18–44<output>{target}%</output><input type="range" min="10" max="90" step="1" value={target} onChange={e => setTarget(Number(e.target.value))} aria-label="Target message share from ages 18 to 44" /></label>
      <label>Panel B size<output>{size}×</output><input type="range" min="1" max="5" step="1" value={size} onChange={e => setSize(Number(e.target.value))} aria-label="Panel B message count multiplier" /></label>
      <label>Panel A blend weight<output>{blend}%</output><input type="range" min="0" max="100" step="10" value={blend} onChange={e => setBlend(Number(e.target.value))} aria-label="Panel A weight in the blend" /></label>
    </div>
    <div className={styles.chartFrame}><svg viewBox="0 0 700 265" className={styles.chart} role="img" aria-labelledby={`${id}-chart-title ${id}-chart-desc`}>
      <title id={`${id}-chart-title`}>Estimated monthly prompt volume</title>
      <desc id={`${id}-chart-desc`}>{series.map(s => `${s.name}: ${number.format(s.value)} messages`).join('; ')}. Common axis: zero to 120,000 messages.</desc>
      {[0, 40000, 80000, 120000].map(tick => <g key={tick}>
        <line x1={145 + tick / 120000 * 435} x2={145 + tick / 120000 * 435} y1="18" y2="218" className={styles.gridline} />
        <text x={145 + tick / 120000 * 435} y="243" textAnchor="middle" fontSize="13">{tick ? `${tick / 1000}k` : '0'}</text>
      </g>)}
      {series.map((s, i) => <g key={i}>
        <text x="130" y={48 + i * 48} textAnchor="end" fontSize="15">{s.name}</text>
        <rect x="145" y={28 + i * 48} width={s.value / 120000 * 435} height="29" rx="3" className={s.style} />
        <text x={157 + s.value / 120000 * 435} y={48 + i * 48} fontSize="15" fontWeight="650">{number.format(s.value)}</text>
      </g>)}
    </svg></div>
    <div className={styles.mix}>
      <div><h4>Source mix · observed</h4><div className={styles.strip} aria-hidden="true"><span style={{ width: `${100 / (1 + size)}%`, background: '#4a5a68' }} /><span style={{ flex: 1, background: '#5b174c' }} /></div><p className={styles.key}><span>Panel A {percent(1 / (1 + size))}</span><span>Panel B {percent(size / (1 + size))}</span></p></div>
      <div><h4>Source mix · normalized</h4><div className={styles.strip} aria-hidden="true"><span style={{ width: `${100 * result.sourceMass[0]}%`, background: '#4a5a68' }} /><span style={{ flex: 1, background: '#5b174c' }} /></div><p className={styles.key}><span>Panel A {percent(result.sourceMass[0])}</span><span>Panel B {percent(result.sourceMass[1])}</span></p></div>
    </div>
    <p className={styles.note} role="status"><strong>{gap >= 0 ? '+' : '−'}{number.format(Math.abs(gap))}</strong> messages / month from pooling versus blending</p>
    <details className={styles.details}><summary><ChevronRight size={16} aria-hidden="true" />Counts and weights</summary><div className={styles.tableWrap}><table className={styles.table}>
      <caption>Constructed input counts; no matching correction applied.</caption>
      <thead><tr><th scope="col">Source / age</th><th scope="col">Eligible</th><th scope="col">Matched</th><th scope="col">Pooled weight</th></tr></thead>
      <tbody>{panels.flatMap(panel => panel.messages.map((n, b) => <tr key={`${panel.name}-${b}`}><th scope="row">{panel.name} / {b ? '45+' : '18–44'}</th><td>{number.format(n)}</td><td>{number.format(panel.matches[b])}</td><td>{result.factors[b].toFixed(3)}×</td></tr>))}</tbody>
    </table></div></details>
  </section>;
}
