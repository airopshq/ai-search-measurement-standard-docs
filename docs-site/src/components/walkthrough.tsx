'use client';

import { type ReactNode, useEffect, useId, useMemo, useState } from 'react';
import { ArrowLeft, ArrowRight, Download, Pause, Play, RotateCcw } from 'lucide-react';
import raw from '@docs/data/synthetic-category.json';
import {
  type Category, type Settings, MIN_ANSWERS, PANEL_MESSAGES, categorySeries, credits, defaults, monthlyDemand,
  panelShares, promptImpressions, rawScores, smoothedScores, topicImpressions, ageRatio, ageShares, AGE_BANDS, IPF_EPS, PANEL_TABLE, REGIONS, ipf, panelAgeMix, regionTargets, weekDays, weekEnd, weeklyCsv, weeklyDemand, withUsableAnswers, scheduledAnswers,
} from '@docs/lib/walkthrough';
import { methodStages } from '@docs/lib/method-steps';
import { StageMap } from './step-trail';
import { useDocsHref } from './docs-version';
import trail from './step-trail.module.css';
import styles from './walkthrough.module.css';

type Event = { week: number; label: string };
const source = raw as unknown as Category & { events: Event[] };
const data = { ...withUsableAnswers(source), events: source.events };
const SCHEDULE = source.prompts;
const MATCHED_ANY = 0.2;
const ACCEPT_RATE = 0.6;
const EVENT_NAMES: Record<number, string> = { 9: 'carry-on fee dropped', 14: 'collection outage', 17: 'Europe routes launch', 26: 'engine update', 29: 'mass cancellations' };
const EVENTS = [...data.events].sort((a, b) => a.week - b.week).map((e, k) => ({ ...e, n: k + 1, name: EVENT_NAMES[e.week] ?? e.label }));
const whole = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const short = (v: number) => (v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : v >= 1e3 ? `${Math.round(v / 1e3)}k` : whole.format(v));
const pct = (v: number, digits = 2) => `${(v * 100).toFixed(digits)}%`;
const topics = Array.from(new Set(data.prompts.map(p => p.topic)));
const STATES = [
  { key: 'R', name: 'Recommends', cls: styles.sR },
  { key: 'P', name: 'Positive mention', cls: styles.sP },
  { key: 'N', name: 'Neutral mention', cls: styles.sN },
  { key: 'D', name: 'Negative or unknown', cls: styles.sD },
  { key: 'O', name: 'Absent', cls: styles.sO },
] as const;

const steps = [
  { id: 'prompt', lane: 'topics', title: 'Pick a prompt', text: 'Choose a question area and a prompt.' },
  { id: 'freeze', lane: 'topics', title: 'Freeze prompts and period', text: 'Weeks with too few usable answers stay empty.' },
  { id: 'match', lane: 'demand', title: 'Match and assign', text: 'The prompt\'s share: assigned messages divided by all eligible messages.' },
  { id: 'correct', lane: 'demand', title: 'Correct matching', text: 'Precision over recall corrects the assigned share.' },
  { id: 'scale', lane: 'demand', title: 'Combine panels and scale', text: 'Reweight the share to the target age mix, then multiply by the population total.' },
  { id: 'weeks', lane: 'demand', title: 'Split into weeks', text: 'Months spread over days, days added into weeks.' },
  { id: 'answers', lane: 'answers', title: 'Collect and classify', text: 'Seven answers a week, one state each.' },
  { id: 'score', lane: 'answers', title: 'Score and smooth', text: 'Credits give the score; the prior smooths it.' },
  { id: 'combine', lane: 'combine', title: 'Aggregate and export', text: 'Demand times score, added over all prompts.' },
] as const;

type StepId = (typeof steps)[number]['id'];
const MAP_NAMES = [
  ['Pick a', 'prompt'], ['Freeze prompts', 'and period'], ['Match and', 'assign'], ['Correct', 'matching'],
  ['Combine panels', 'and scale'], ['Split into', 'weeks'], ['Collect and', 'classify'], ['Score and', 'smooth'],
  ['Aggregate', 'and export'],
] as const;

function monthLabels() {
  return data.weekStarts.map(s => {
    const d = new Date(`${s}T00:00:00Z`);
    return d.getUTCDate() <= 7 ? data.months[d.getUTCMonth()]! : '';
  });
}

type BarsProps = {
  values: (number | null)[];
  selected: number;
  onSelect?: (i: number) => void;
  labels: string[];
  line?: (number | null)[];
  ghost?: (number | null)[];
  threshold?: { value: number; label: string };
  boundaries?: boolean;
  events?: boolean;
  format?: (v: number) => string;
  max?: number;
  titleOf?: (i: number) => string;
  inner?: (number | null)[];
  below?: number;
  outline?: (number | null)[];
};

function Bars({ values, selected, onSelect, labels, line, ghost, threshold, boundaries, events, format = short, max: fixedMax, titleOf, inner, below, outline }: BarsProps) {
  const w = 720, h = 210, left = 48, right = 8, top = 16, bottom = 24;
  const all = [...values, ...(line ?? []), ...(ghost ?? []), threshold?.value ?? 0].filter((v): v is number => v !== null);
  const max = fixedMax ?? Math.max(...all, 1e-9) * 1.12;
  const step = (w - left - right) / values.length;
  const y = (v: number) => h - bottom - (v / max) * (h - bottom - top);
  const x = (i: number) => left + step * i;
  const ticks = [0.25, 0.5, 0.75, 1].map(f => f * max / 1.12);
  const path = (series: (number | null)[]) => series.map((v, i) => (v === null ? '' : `${i && series[i - 1] !== null ? 'L' : 'M'}${x(i) + step / 2},${y(v)}`)).join(' ');
  const crossing = data.weekStarts.map(s => weekDays(s, data).length > 1);
  return <svg viewBox={`0 0 ${w} ${h}`} className={styles.chart} role="img" aria-label="Chart">
    {ticks.map(v => <g key={v}>
      <line x1={left} x2={w - right} y1={y(v)} y2={y(v)} className={styles.grid} />
      <text x={left - 8} y={y(v) + 4} textAnchor="end" className={styles.tick}>{format(v)}</text>
    </g>)}
    {values.map((_, i) => i === selected && <rect key={`s${i}`} x={x(i)} y={top - 6} width={step} height={h - bottom - top + 6} rx={4} className={styles.focus} />)}
    {events && EVENTS.map(e => <g key={e.week}>
      <line x1={x(e.week) + step / 2} x2={x(e.week) + step / 2} y1={top + 4} y2={h - bottom} className={styles.event} />
      <circle cx={x(e.week) + step / 2} cy={top - 3} r={6.5} className={styles.eventDot} />
      <text x={x(e.week) + step / 2} y={top} textAnchor="middle" className={styles.eventNum}>{e.n}<title>{e.name}</title></text>
    </g>)}
    {outline?.map((v, i) => v === null ? null : <rect key={`o${i}`} x={x(i) + 2} y={y(v)} width={step - 4} height={h - bottom - y(v)} rx={2} className={styles.outline} />)}
    {ghost?.map((v, i) => v === null ? null : <rect key={`g${i}`} x={x(i) + 2} y={y(v)} width={step - 4} height={h - bottom - y(v)} rx={2} className={styles.ghost} />)}
    {values.map((v, i) => {
      const off = below !== undefined && v !== null && v < below;
      const cls = [styles.bar, i === selected ? styles.barOn : '', boundaries && crossing[i] ? styles.barCross : '', off ? styles.barOff : ''].join(' ');
      return <g key={i} onClick={onSelect ? () => onSelect(i) : undefined} className={onSelect ? styles.hit : undefined}>
        <rect x={x(i)} y={top - 6} width={step} height={h - bottom - top + 6} fill="transparent" />
        {v === null
          ? <rect x={x(i) + 2} y={top} width={step - 4} height={h - bottom - top} rx={2} className={styles.empty} />
          : <rect x={x(i) + 2} y={y(v)} width={step - 4} height={Math.max(0, h - bottom - y(v))} rx={2} className={cls} />}
        {inner?.[i] != null && <rect x={x(i) + 2} y={y(inner[i]!)} width={step - 4} height={Math.max(0, h - bottom - y(inner[i]!))} rx={2} className={styles.inner} />}
        <title>{titleOf ? titleOf(i) : v === null ? 'no value' : format(v)}</title>
      </g>;
    })}
    {line && <path d={path(line)} className={styles.line} />}
    {line?.map((v, i) => v === null || i !== selected ? null : <circle key={`c${i}`} cx={x(i) + step / 2} cy={y(v)} r={4} className={styles.lineDot} />)}
    {threshold && <g>
      <line x1={left} x2={w - right} y1={y(threshold.value)} y2={y(threshold.value)} className={styles.threshold} />
    </g>}
    <line x1={left} x2={w - right} y1={h - bottom} y2={h - bottom} className={styles.axis} />
    {labels.map((l, i) => l ? <text key={i} x={x(i) + step / 2} y={h - 7} textAnchor="middle" className={styles.tick}>{l}</text> : null)}
  </svg>;
}

function AreaDiagram({ young, sy, so, observed, population }: { young: number; sy: number; so: number; observed: number; population: number }) {
  const w = 720, h = 230, x0 = 56, width = 360, base = 190, top = 26;
  const max = Math.max(sy, so) * 1.25;
  const y = (v: number) => base - (v / max) * (base - top);
  const share = young * sy + (1 - young) * so;
  const raw = observed * sy + (1 - observed) * so;
  const cols = [[0, young, sy], [young, 1, so]] as const;
  const obs = [[0, observed, sy], [observed, 1, so]] as const;
  return <svg viewBox={`0 0 ${w} ${h}`} className={styles.chart} role="img" aria-label="Reweighted share as an area">
    {obs.map(([a, b, v], i) => <rect key={`o${i}`} x={x0 + a * width + 1} y={y(v)} width={(b - a) * width - 2} height={base - y(v)} className={styles.areaGhost} />)}
    {cols.map(([a, b, v], i) => <g key={i}>
      <rect x={x0 + a * width + 1} y={y(v)} width={(b - a) * width - 2} height={base - y(v)} rx={2} className={i === 0 ? styles.areaYoung : styles.areaOld} />
      <text x={x0 + ((a + b) / 2) * width} y={y(v) - 8} textAnchor="middle" className={styles.areaVal}>{pct(v, 3)}</text>
      <text x={x0 + ((a + b) / 2) * width} y={base + 16} textAnchor="middle" className={styles.tick}>{AGE_BANDS[i]} · {Math.round((b - a) * 100)}%</text>
    </g>)}
    <line x1={x0} x2={x0 + width} y1={base} y2={base} className={styles.axis} />
    <text x={x0 - 8} y={top + 4} textAnchor="end" className={styles.tick}>share</text>
    <text x={x0} y={h - 6} className={styles.tick}>width: share of messages in the age band · height: the prompt's share within it</text>
    <g transform={`translate(${x0 + width + 40} ${top + 10})`}>
      <text className={styles.areaLabel}>Panel as recorded</text>
      <text y={20} className={styles.areaMuted}>{Math.round(observed * 100)}% / {Math.round((1 - observed) * 100)}% by age</text>
      <text y={44} className={styles.areaBig}>{pct(raw, 3)}</text>
      <text y={84} className={styles.areaLabel}>Reweighted to the target</text>
      <text y={104} className={styles.areaMuted}>{Math.round(young * 100)}% / {Math.round((1 - young) * 100)}% by age</text>
      <text y={128} className={styles.areaBig}>{pct(share, 3)}</text>
      <text y={162} className={styles.areaMuted}>× {population}M messages a month</text>
    </g>
  </svg>;
}

function IpfView({ young, urban }: { young: number; urban: number }) {
  const rows = [young, 1 - young];
  const cols = regionTargets(urban);
  const run = useMemo(() => ipf(PANEL_TABLE, [young, 1 - young], regionTargets(urban), 6), [young, urban]);
  const last = run.states.length - 1;
  const [k, setK] = useState(last);
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    if (!playing || k >= last) return;
    const t = setTimeout(() => { setK(k + 1); if (k + 1 >= last) setPlaying(false); }, 650);
    return () => clearTimeout(t);
  }, [playing, k, last]);
  const q = run.states[k]!;
  const rowSum = q.map(r => r.reduce((a, b) => a + b, 0));
  const colSum = cols.map((_, j) => q.reduce((a, r) => a + r[j]!, 0));
  const kind = k === 0 ? null : run.factors[k - 1]!.kind;
  const cell = 64;
  const w = 720, h = 250;
  const gx0 = 488, gx1 = 708, gy0 = 30, gy1 = 200;
  const lo = -10, hi = -1;
  const gyv = (v: number) => gy0 + (gy1 - gy0) * (hi - Math.log10(Math.max(v, 1e-10))) / (hi - lo);
  const gxv = (i: number) => gx0 + (gx1 - gx0) * i / last;
  const bar = (v: number, t: number, x: number, y: number, horizontal: boolean) => {
    const L = 90;
    const off = Math.abs(v - t) > 5e-4;
    return horizontal
      ? <g><rect x={x} y={y} width={v * L * 1.1} height={10} rx={2} className={off ? styles.ipfOff : styles.ipfOn} /><line x1={x + t * L * 1.1} x2={x + t * L * 1.1} y1={y - 4} y2={y + 14} className={styles.ipfTarget} /></g>
      : <g><rect x={x} y={y} width={10} height={v * L * 1.2} rx={2} className={off ? styles.ipfOff : styles.ipfOn} /><line x1={x - 4} x2={x + 14} y1={y + t * L * 1.2} y2={y + t * L * 1.2} className={styles.ipfTarget} /></g>;
  };
  return <>
    <div className={styles.ipfBar}>
      <button type="button" onClick={() => { if (k >= last) setK(0); setPlaying(!playing); }}>{playing ? <Pause size={14} /> : <Play size={14} />}{playing ? 'Pause' : 'Run IPF'}</button>
      <button type="button" onClick={() => { setPlaying(false); setK(0); }}><RotateCcw size={14} />Start</button>
      <input type="range" min={0} max={last} step={1} value={k} onChange={e => { setPlaying(false); setK(Number(e.target.value)); }} aria-label="IPF step" />
      <span>{k === 0 ? 'panel as recorded' : `cycle ${Math.ceil(k / 2)} · ${kind === 'row' ? 'fit age' : 'fit region'}`}</span>
    </div>
    <svg viewBox={`0 0 ${w} ${h}`} className={styles.chart} role="img" aria-label="IPF fit">
      {REGIONS.map((r, j) => <text key={r} x={70 + j * cell + cell / 2} y={20} textAnchor="middle" className={styles.tick}>{r}</text>)}
      {AGE_BANDS.map((b, i) => <text key={b} x={62} y={34 + i * cell + cell / 2} textAnchor="end" className={styles.tick}>{b}</text>)}
      {q.map((r, i) => r.map((v, j) => {
        const side = (cell - 26) * Math.sqrt(v / 0.4);
        const cx = 70 + j * cell + cell / 2, cy = 30 + i * cell + cell / 2 - 6;
        return <g key={`${i}${j}`}>
          <rect x={70 + j * cell + 2} y={30 + i * cell + 2} width={cell - 4} height={cell - 4} rx={6} className={styles.ipfCell} />
          <rect x={cx - side / 2} y={cy - side / 2} width={side} height={side} rx={3} className={styles.ipfSquare} />
          <text x={cx} y={30 + i * cell + cell - 6} textAnchor="middle" className={styles.ipfNum}>{v.toFixed(3)}</text>
        </g>;
      }))}
      {rowSum.map((v, i) => <g key={`r${i}`}>{bar(v, rows[i]!, 70 + 3 * cell + 12, 30 + i * cell + cell / 2 - 5, true)}
        <text x={70 + 3 * cell + 12 + Math.max(v, rows[i]!) * 99 + 8} y={30 + i * cell + cell / 2 + 4} className={styles.ipfNum}>{v.toFixed(3)}</text></g>)}
      <text x={70 + 3 * cell + 12} y={22} className={styles.tick}>age sums</text>
      <text x={62} y={30 + 2 * cell + 34} textAnchor="end" className={styles.tick}>region</text>
      <text x={62} y={30 + 2 * cell + 47} textAnchor="end" className={styles.tick}>sums</text>
      {colSum.map((v, j) => <g key={`c${j}`}>{bar(v, cols[j]!, 70 + j * cell + cell / 2 - 5, 30 + 2 * cell + 10, false)}
        <text x={70 + j * cell + cell / 2 + 10} y={30 + 2 * cell + 22} className={styles.ipfNum}>{v.toFixed(3)}</text></g>)}
      <text x={gx0} y={18} className={styles.areaLabel}>Largest gap to a target</text>
      {[-2, -4, -6, -8, -10].map(e => <g key={e}><line x1={gx0} x2={gx1} y1={gyv(10 ** e)} y2={gyv(10 ** e)} className={styles.grid} />
        <text x={gx0 - 6} y={gyv(10 ** e) + 4} textAnchor="end" className={styles.tick}>1e{e}</text></g>)}
      <line x1={gx0} x2={gx1} y1={gyv(IPF_EPS)} y2={gyv(IPF_EPS)} className={styles.threshold} />
      <text x={gx1} y={gyv(IPF_EPS) - 5} textAnchor="end" className={styles.thresholdText}>ε = 1e-4</text>
      <path d={run.gaps.slice(0, k + 1).map((g, i) => `${i ? 'L' : 'M'}${gxv(i)},${gyv(g)}`).join(' ')} className={styles.ipfLine} />
      {run.gaps.slice(0, k + 1).map((g, i) => <circle key={i} cx={gxv(i)} cy={gyv(g)} r={i === k ? 4.5 : 3} className={i % 2 ? styles.ipfDotAge : styles.ipfDot} />)}
      {[0, 2, 4, 6, 8, 10, 12].filter(i => i <= last).map(i => <text key={i} x={gxv(i)} y={gy1 + 16} textAnchor="middle" className={styles.tick}>{i / 2}</text>)}
      <text x={(gx0 + gx1) / 2} y={gy1 + 32} textAnchor="middle" className={styles.tick}>cycle</text>
    </svg>
    <Equation label={k === 0 ? 'start' : `cycle ${Math.ceil(k / 2)}`}>{k === 0 ? <>largest gap {run.gaps[0]!.toExponential(1)}</> : <>
      {kind === 'row' ? 'rows' : 'columns'} × {run.factors[k - 1]!.f.map(f => f.toFixed(3)).join(', ')}<span className={styles.arrow}>→</span>largest gap <b>{run.gaps[k]!.toExponential(1)}</b>{run.gaps[k]! <= IPF_EPS && <> ≤ ε: converged</>}</>}
    </Equation>
  </>;
}

function rng(seed: number) {
  let t = seed >>> 0;
  return () => {
    t += 0x6d2b79f5;
    let r = Math.imul(t ^ (t >>> 15), 1 | t);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r);
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}
const gauss = (r: () => number) => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(2 * Math.PI * r());
const CLUSTER_POS: Record<string, [number, number]> = {
  'Cheap flights': [62, 84], Baggage: [160, 72], 'Delays and cancellations': [262, 88], 'Loyalty programs': [70, 172],
  'Seat comfort': [262, 176], 'Family travel': [96, 252], 'Flights to Europe': [196, 236], 'Pets and assistance': [284, 262],
};
const OVERVIEW_DOTS = 620;
const OVERVIEW = (() => {
  const r = rng(7);
  const names = Object.keys(CLUSTER_POS);
  return Array.from({ length: OVERVIEW_DOTS }, (_, i) => {
    const matched = i % 5 === 0;
    const c = CLUSTER_POS[names[i % names.length]!]!;
    const spread = matched ? 13 : 30;
    return { x: c[0] + gauss(r) * spread, y: c[1] + gauss(r) * spread * 0.8, matched, topic: names[i % names.length]! };
  }).filter(d => d.x > 10 && d.x < 328 && d.y > 44 && d.y < 290);
})();

const ZOOM_POOL = (() => {
  const r = rng(23);
  const pts: { dx: number; dy: number; d: number; key: number }[] = [];
  while (pts.length < 260) {
    const dx = gauss(r) * 0.36, dy = gauss(r) * 0.36;
    const d = Math.hypot(dx, dy);
    if (d < 0.1 || d > 0.92) continue;
    pts.push({ dx, dy, d, key: d + (r() - 0.5) * 0.35 });
  }
  return pts;
})();

function Clusters({ eligible, assigned, topic, matchedOnly }: { eligible: number; assigned: number; topic: string; matchedOnly: boolean }) {
  const w = 720, h = 318;
  const candidates = assigned / ACCEPT_RATE;
  const per = Math.max(1, Math.ceil((assigned / eligible) * 50000 / ACCEPT_RATE / ZOOM_POOL.length));
  const nCand = Math.round(candidates / per);
  const nAcc = Math.round(assigned / per);
  const [px, py] = CLUSTER_POS[topic]!;
  const shown = Math.min(OVERVIEW.length, Math.round(eligible / 100));
  const zx = 548, zy = 166, zr = 124;
  const pool = ZOOM_POOL.slice(0, nCand);
  const order = pool.map((p, i) => ({ i, key: p.key })).sort((a, b) => a.key - b.key);
  const accepted = new Set(order.slice(0, nAcc).map(o => o.i));
  return <svg viewBox={`0 0 ${w} ${h}`} className={styles.chart} role="img" aria-label="Messages by meaning, and the candidates retrieved for the prompt">
    <text x={8} y={14} className={styles.areaLabel}>Eligible messages, by meaning</text>
    {!matchedOnly && <><rect x={2} y={26} width={334} height={272} rx={8} className={styles.denomFrame} /><text x={336} y={14} textAnchor="end" className={styles.fTag}>denominator: all eligible</text></>}
    {matchedOnly && <text x={336} y={14} textAnchor="end" className={styles.fTag}>denominator: matched only</text>}
    {OVERVIEW.slice(0, shown).map((d, i) => <circle key={i} cx={d.x} cy={d.y} r={d.matched ? 2.3 : 2} className={`${d.matched ? (matchedOnly ? styles.dotMatchedDenom : styles.dotMatched) : (matchedOnly ? styles.dotOut : styles.dotPlain)} ${styles.dotIn}`} />)}
    <circle cx={px} cy={py} r={22} className={styles.retrieve} />
    <path d={`M${px + 16} ${py - 16} L${zx - zr * 0.7} ${zy - zr * 0.7} M${px + 16} ${py + 16} L${zx - zr * 0.7} ${zy + zr * 0.7}`} className={styles.fLeader} />
    <text x={zx - zr} y={14} className={styles.areaLabel}>Inside the circle: candidates for this prompt</text>
    <circle cx={zx} cy={zy} r={zr} className={styles.zoomRing} />
    {pool.map((p, i) => <circle key={i} cx={zx + p.dx * zr} cy={zy + p.dy * zr} r={3.4} className={`${accepted.has(i) ? styles.dotAccepted : styles.dotRejected} ${styles.dotIn}`} />)}
    <path d={`M${zx} ${zy - 8} L${zx + 2.4} ${zy - 2.4} L${zx + 8} ${zy - 2} L${zx + 3.6} ${zy + 1.8} L${zx + 5} ${zy + 8} L${zx} ${zy + 4.4} L${zx - 5} ${zy + 8} L${zx - 3.6} ${zy + 1.8} L${zx - 8} ${zy - 2} L${zx - 2.4} ${zy - 2.4} Z`} className={styles.star} />
    {Object.entries(CLUSTER_POS).map(([name, [x, y]]) => <text key={name} x={x} y={y - 36} textAnchor="middle" className={name === topic ? styles.clusterOn : styles.clusterName}>{name}</text>)}
    <text x={8} y={h - 4} className={styles.tick}>each dot 100 messages</text>
    <text x={zx - zr} y={h - 4} className={styles.tick}>{whole.format(Math.round(candidates))} candidates · {whole.format(Math.round(assigned))} verified · each dot {per === 1 ? 'one message' : `${per} messages`}</text>
  </svg>;
}

function EventKey() {
  return <ul className={styles.events}>{EVENTS.map(e => <li key={e.week}><b>{e.n}</b>{e.name}</li>)}</ul>;
}

function StateBars({ counts, selected, onSelect, labels, focus }: { counts: number[][]; selected: number; onSelect: (i: number) => void; labels: string[]; focus: number | null }) {
  const w = 720, h = 190, left = 48, right = 8, top = 12, bottom = 24;
  const step = (w - left - right) / counts.length;
  const unit = (h - bottom - top) / 7;
  return <svg viewBox={`0 0 ${w} ${h}`} className={styles.chart} role="img" aria-label="Answer states per week">
    {[0, 7].map(v => <text key={v} x={left - 8} y={h - bottom - v * unit + 4} textAnchor="end" className={styles.tick}>{v}</text>)}
    {counts.map((row, i) => {
      const n = row.reduce((a, b) => a + b, 0);
      let yTop = h - bottom;
      return <g key={i} onClick={() => onSelect(i)} className={styles.hit}>
        {i === selected && <rect x={left + step * i} y={top - 6} width={step} height={h - bottom - top + 6} rx={4} className={styles.focus} />}
        <rect x={left + step * i} y={top} width={step} height={h - bottom - top} fill="transparent" />
        {n === 0 ? <text x={left + step * (i + 0.5)} y={h - bottom - 5} textAnchor="middle" className={styles.missing}>–</text>
          : row.map((v, s) => {
            if (!v) return null;
            yTop -= v * unit;
            return <rect key={s} x={left + step * i + 2} y={yTop + 0.5} width={step - 4} height={v * unit - 1} rx={1.5} className={STATES[s]!.cls} opacity={focus === null || focus === s ? 1 : 0.18} />;
          })}
        <title>{n === 0 ? 'no answers' : row.map((v, s) => `${STATES[s]!.key} ${v}`).join(' · ')}</title>
      </g>;
    })}
    <line x1={left} x2={w - right} y1={h - bottom} y2={h - bottom} className={styles.axis} />
    {labels.map((l, i) => l ? <text key={i} x={left + step * (i + 0.5)} y={h - 7} textAnchor="middle" className={styles.tick}>{l}</text> : null)}
  </svg>;
}

function Slider({ label, value, min, max, step, onChange, format, hint }: { label: string; value: number; min: number; max: number; step: number; onChange: (v: number) => void; format: (v: number) => string; hint?: string }) {
  return <label className={styles.slider}>
    <span>{label}</span><output>{format(value)}</output>
    <input type="range" min={min} max={max} step={step} value={value} onChange={e => onChange(Number(e.target.value))} />
    {hint && <small>{hint}</small>}
  </label>;
}

function Kpis({ items }: { items: { label: string; value: string; note?: string }[] }) {
  return <div className={styles.kpis}>
    {items.map(k => <div key={k.label} className={styles.kpi}>
      <span>{k.label}</span><strong>{k.value}</strong>{k.note && <small>{k.note}</small>}
    </div>)}
  </div>;
}

function Equation({ label, children }: { label: string; children: ReactNode }) {
  return <div className={styles.equation}><span className={styles.eqLabel}>{label}</span><div className={styles.eqBody}>{children}</div></div>;
}

export function Walkthrough() {
  const id = useId();
  const [step, setStep] = useState(0);
  const [seen, setSeen] = useState(0);
  const methodHref = useDocsHref(methodStages[step]!.href);
  const go = (i: number) => { setStep(i); setSeen(v => Math.max(v, i)); };
  const [promptId, setPromptId] = useState('p31');
  const [week, setWeek] = useState(25);
  const [s, setS] = useState<Settings>({ ...defaults, minAnswers: MIN_ANSWERS });
  const [precision, setPrecision] = useState(0.9);
  const [recall, setRecall] = useState(0.75);
  const [panelSize, setPanelSize] = useState(PANEL_MESSAGES);
  const [matchedOnly, setMatchedOnly] = useState(false);
  const [focusState, setFocusState] = useState<number | null>(null);
  const [slice, setSlice] = useState<'prompt' | 'topic'>('prompt');
  const [view5, setView5] = useState<'area' | 'ipf'>('area');
  const [urban, setUrban] = useState(0.4);
  const setPR = (p: number, r: number) => { setPrecision(p); setRecall(r); set({ correction: p / r }); };
  const set = (patch: Partial<Settings>) => setS(prev => {
    const next = { ...prev, ...patch };
    if (next.neutral > next.positive) next.neutral = next.positive;
    return next;
  });

  const prompt = data.prompts.find(p => p.id === promptId)!;
  const labels = monthLabels();
  const start = data.weekStarts[week]!;
  const month = new Date(`${start}T00:00:00Z`).getUTCMonth();
  const shares = useMemo(() => panelShares(prompt), [prompt]);
  const months = useMemo(() => monthlyDemand(prompt, s), [prompt, s]);
  const weeks = useMemo(() => weeklyDemand(months, data, s.timing), [months, s.timing]);
  const evenWeeks = useMemo(() => weeklyDemand(months, data, 0), [months]);
  const topicImp = useMemo(() => topicImpressions(prompt.topic, data, s), [prompt, s]);
  const rawS = useMemo(() => rawScores(prompt.weeklyCounts, s), [prompt, s]);
  const smooth = useMemo(() => smoothedScores(prompt.weeklyCounts, s), [prompt, s]);
  const imp = useMemo(() => promptImpressions(prompt, data, s), [prompt, s]);
  const category = useMemo(() => categorySeries(data, s), [s]);
  const counts = prompt.weeklyCounts;
  const answered = counts.map(r => r.reduce((a, b) => a + b, 0));
  const scheduled = SCHEDULE.find(p => p.id === promptId)!.weeklyCounts.map(r => r.reduce((a, b) => a + b, 0));
  const setAside = scheduled.reduce((a, b) => a + b, 0) - answered.reduce((a, b) => a + b, 0);
  const usable = answered.filter(n => n >= s.minAnswers).length;
  const c = credits(s);
  const row = counts[week]!;
  const n = answered[week]!;
  const sum = (xs: (number | null)[]) => xs.reduce<number>((a, v) => a + (v ?? 0), 0);
  const current = steps[step]!;
  const is = (x: StepId) => current.id === x;
  const endDate = new Date(`${weekEnd(start)}T00:00:00Z`);
  const weekName = `${data.months[month]} ${Number(start.slice(8))} – ${data.months[endDate.getUTCMonth()]} ${endDate.getUTCDate()}`;
  const monthName = data.months[month]!;
  const pieces = weekDays(start, data);
  const corrected = shares[month]! * s.correction;

  const download = () => {
    const url = URL.createObjectURL(new Blob([weeklyCsv(data, s)], { type: 'text/csv;charset=utf-8;' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'air-travel-weekly-ai-search-impressions.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  return <section className={`${styles.walk} not-prose`} aria-labelledby={`${id}-title`}>
    <header className={styles.top}>
      <div className={`${trail.trail} ${styles.map}`}>
        <StageMap index={step} reached={seen} onSelect={go} names={MAP_NAMES} />
      </div>
    </header>

    <div className={styles.body} data-lane={current.lane}>
      <div className={styles.head}>
        <div>
          <h3 id={`${id}-title`}>{current.title}<a href={methodHref} className={styles.method}>Method</a></h3>
          <p className={styles.lead}>{current.text}</p>
        </div>
        {!is('prompt') && <p className={styles.prompt}><span>{prompt.topic} · {prompt.stage}</span>{prompt.text}</p>}
      </div>

      {is('prompt') && <>
        <div className={styles.pickGroup}>
          <p className={styles.pickLabel}>Question area</p>
          <div className={styles.topics} role="group" aria-label="Question area">
            {topics.map(topic => <button key={topic} type="button" aria-pressed={topic === prompt.topic} onClick={() => setPromptId(data.prompts.find(p => p.topic === topic)!.id)}>
              {topic}
            </button>)}
          </div>
        </div>
        <div className={styles.pickGroup}>
          <p className={styles.pickLabel}>Prompt</p>
          <div className={styles.topic} role="group" aria-label="Prompt">
            {data.prompts.filter(p => p.topic === prompt.topic).map(p => <button key={p.id} type="button" aria-pressed={p.id === promptId} onClick={() => setPromptId(p.id)}>
              <span>{p.text}</span><em><b className={styles.stageTag}>{p.stage}</b>{short(p.monthlyVolume.reduce((a, b) => a + b, 0))} requests</em>
            </button>)}
          </div>
        </div>
      </>}

      {is('freeze') && <>
        <div className={styles.controls}>
          <Slider label="Minimum usable answers per week q" value={s.minAnswers} min={1} max={7} step={1} onChange={v => set({ minAnswers: v })} format={v => `${v} of 7`} />
        </div>
        <Kpis items={[
          { label: 'Weeks measured', value: `${usable} of ${data.weekStarts.length}` },
          { label: 'Usable answers', value: whole.format(answered.reduce((a, b) => a + b, 0)) },
          { label: 'Set aside', value: whole.format(setAside) },
        ]} />
        <Bars values={answered.map(v => v)} outline={scheduled} below={s.minAnswers} selected={week} onSelect={setWeek} labels={labels} format={v => whole.format(v)} max={8.4}
          threshold={{ value: s.minAnswers, label: `minimum ${s.minAnswers}` }} titleOf={i => `${answered[i]} of ${scheduled[i]} usable`} />
        <ul className={styles.legend}><li><i className={styles.barKey} />usable</li><li><i className={styles.outlineKey} />scheduled ({scheduledAnswers})</li><li><i className={styles.offKey} />below the minimum: left empty</li><li><i className={styles.thresholdKey} />minimum {s.minAnswers}</li></ul>
        <Equation label={weekName}>{n} of {scheduled[week]} usable {n >= s.minAnswers ? <>≥ {s.minAnswers}: <b>measured</b></> : <>&lt; {s.minAnswers}: <b>left empty</b></>}</Equation>
      </>}

      {is('match') && <>
        <div className={styles.controls}>
          <Slider label="Eligible panel messages per month" value={panelSize} min={5000} max={50000} step={1000} onChange={setPanelSize} format={v => whole.format(v)} />
          <label className={styles.toggle}>
            <input type="checkbox" checked={matchedOnly} onChange={e => setMatchedOnly(e.target.checked)} />
            <span>Divide by matched messages only</span>
          </label>
        </div>
        <Clusters eligible={panelSize} assigned={shares[month]! * panelSize} topic={prompt.topic} matchedOnly={matchedOnly} />
        <ul className={styles.legend}>
          <li><i className={styles.kDot} />no match</li>
          <li><i className={styles.kMatched} />matched some tracked prompt</li>
          <li><i className={styles.kAccepted} />verified: assigned to this prompt</li>
          <li><i className={styles.kRejected} />rejected by the verifier</li>
        </ul>
        <Kpis items={[
          { label: `Eligible messages, ${monthName}`, value: whole.format(panelSize) },
          { label: 'Candidates retrieved', value: whole.format(Math.round(shares[month]! * panelSize / ACCEPT_RATE)) },
          { label: 'Verified and assigned', value: whole.format(Math.round(shares[month]! * panelSize)) },
        ]} />
        <Equation label={monthName}>{whole.format(Math.round(shares[month]! * panelSize))} ÷ {whole.format(matchedOnly ? panelSize * MATCHED_ANY : panelSize)} = <b>{pct(shares[month]! * (matchedOnly ? 1 / MATCHED_ANY : 1), 3)}</b>{matchedOnly && <> <span className={styles.arrow}>·</span> five times too high</>}</Equation>
        <Bars values={shares.map(v => v * 10000 * (matchedOnly ? 1 / MATCHED_ANY : 1))} selected={month} labels={data.months} format={v => v.toFixed(0)} max={Math.max(...shares) * 10000 * 5 * 1.12}
          onSelect={m => setWeek(Math.max(0, data.weekStarts.findIndex(ws => new Date(`${ws}T00:00:00Z`).getUTCMonth() === m && Number(ws.slice(8)) <= 7)))}
          titleOf={i => `${data.months[i]}: ${(shares[i]! * 10000 * (matchedOnly ? 1 / MATCHED_ANY : 1)).toFixed(1)} per 10,000`} />
        <ul className={styles.legend}><li><i className={styles.barKey} />assigned messages per 10,000 {matchedOnly ? 'matched' : 'eligible'}, by month</li></ul>
      </>}

      {is('correct') && <>
        <div className={styles.controls}>
          <Slider label="Precision π" value={precision} min={0.5} max={1} step={0.01} onChange={v => setPR(v, recall)} format={v => v.toFixed(2)} />
          <Slider label="Recall ρ" value={recall} min={0.5} max={1} step={0.01} onChange={v => setPR(precision, v)} format={v => v.toFixed(2)} />
        </div>
        <Bars values={shares.map(v => v * s.correction)} inner={shares} selected={month} labels={data.months} format={v => pct(v, 2)} max={Math.max(...shares) * 2 * 1.12}
          onSelect={m => setWeek(Math.max(0, data.weekStarts.findIndex(ws => new Date(`${ws}T00:00:00Z`).getUTCMonth() === m)))}
          titleOf={i => `${data.months[i]}: ${pct(shares[i]!, 3)} assigned, ${pct(shares[i]! * s.correction, 3)} corrected`} />
        <ul className={styles.legend}><li><i className={styles.innerKey} />assigned share</li><li><i className={styles.barKey} />corrected share</li></ul>
        <Equation label={monthName}>κ = {precision.toFixed(2)} ÷ {recall.toFixed(2)} = {s.correction.toFixed(2)}<span className={styles.arrow}>→</span>{pct(shares[month]!, 3)} × {s.correction.toFixed(2)} = <b>{pct(corrected, 3)}</b></Equation>
      </>}

      {is('scale') && <>
        <div className={styles.segmented} role="group" aria-label="View">
          <button type="button" aria-pressed={view5 === 'area'} onClick={() => setView5('area')}>Reweight and scale</button>
          <button type="button" aria-pressed={view5 === 'ipf'} onClick={() => setView5('ipf')}>IPF fit</button>
        </div>
        <div className={styles.controls}>
          <Slider label="Target share of messages from ages 18–44" value={s.young} min={0.3} max={0.9} step={0.05} onChange={v => set({ young: v })} format={v => `${Math.round(v * 100)}%`} />
          {view5 === 'area'
            ? <Slider label="Population total T" value={s.population} min={20} max={100} step={5} onChange={v => set({ population: v })} format={v => `${v}M messages a month`} />
            : <Slider label="Target share of messages from urban areas" value={urban} min={0.25} max={0.6} step={0.05} onChange={setUrban} format={v => `${Math.round(v * 100)}%`} />}
        </div>
        {view5 === 'area' ? <>
          <AreaDiagram young={s.young} sy={ageShares(corrected, prompt).young} so={ageShares(corrected, prompt).old} observed={panelAgeMix()[0]!} population={s.population} />
          <Equation label={monthName}>
            ({s.young.toFixed(2)} × {pct(ageShares(corrected, prompt).young, 3)} + {(1 - s.young).toFixed(2)} × {pct(ageShares(corrected, prompt).old, 3)}) × {s.population}M = <b>{whole.format(months[month]!)}</b> requests
          </Equation>
          <Bars values={months} selected={month} labels={data.months} format={short}
            max={Math.max(...monthlyDemand(prompt, { ...s, population: 100, young: ageRatio(prompt) > 1 ? 0.9 : 0.3 })) * 1.12}
            onSelect={m => setWeek(Math.max(0, data.weekStarts.findIndex(ws => new Date(`${ws}T00:00:00Z`).getUTCMonth() === m && Number(ws.slice(8)) <= 7)))}
            titleOf={i => `${data.months[i]}: ${whole.format(months[i]!)} requests`} />
          <ul className={styles.legend}><li><i className={styles.barKey} />requests per month</li></ul>
        </> : <IpfView key={`${s.young}-${urban}`} young={s.young} urban={urban} />}
      </>}

      {is('weeks') && <>
        <div className={styles.controls}>
          <Slider label="Weight on the daily pattern λ" value={s.timing} min={0} max={1} step={0.05} onChange={v => set({ timing: v })} format={v => v.toFixed(2)} />
        </div>
        <Kpis items={[
          { label: 'Requests, Jan to Aug', value: whole.format(sum(months)) },
          { label: `Week of ${weekName}`, value: whole.format(weeks[week]!) },
          { label: 'Busiest week', value: whole.format(Math.max(...weeks)) },
        ]} />
        <Bars values={weeks} events max={Math.max(...evenWeeks) * 1.3} ghost={s.timing ? evenWeeks : undefined} selected={week} onSelect={setWeek} labels={labels} boundaries titleOf={i => `${whole.format(weeks[i]!)} requests`} />
        <ul className={styles.legend}><li><i className={styles.barKey} />week inside one month</li><li><i className={styles.crossKey} />week across two months</li>{s.timing > 0 && <li><i className={styles.ghostKey} />even split</li>}</ul>
        <EventKey />
        <Equation label={weekName}>
          {pieces.map((p, k) => <span key={p.month}>{k > 0 && ' + '}{p.days} {p.days === 1 ? 'day' : 'days'} of {data.months[p.month]} ({whole.format(months[p.month]!)})</span>)} = <b>{whole.format(weeks[week]!)}</b>
        </Equation>
      </>}

      {is('answers') && <>
        <div className={styles.segmented} role="group" aria-label="Highlight a state">
          <button type="button" aria-pressed={focusState === null} onClick={() => setFocusState(null)}>All states</button>
          {STATES.map((st, i) => <button key={st.key} type="button" aria-pressed={focusState === i} onClick={() => setFocusState(focusState === i ? null : i)}><i className={st.cls} />{st.name}</button>)}
        </div>
        <StateBars counts={counts} selected={week} onSelect={setWeek} labels={labels} focus={focusState} />
        <Equation label={weekName}>{n === 0 ? 'no usable answers: the week stays empty' : <>
          {STATES.map((st, i) => <span key={st.key} className={styles.chip}><i className={st.cls} />{row[i]}</span>)}
          <span>of {n} answers</span></>}
        </Equation>
      </>}

      {is('score') && <>
        <div className={styles.controls}>
          <Slider label="Positive mention credit α₊" value={s.positive} min={0} max={1} step={0.05} onChange={v => set({ positive: v })} format={v => v.toFixed(2)} />
          <Slider label="Neutral mention credit α₀" value={s.neutral} min={0} max={1} step={0.05} onChange={v => set({ neutral: Math.min(v, s.positive) })} format={v => v.toFixed(2)} />
          <Slider label="Prior strength τ" value={s.tau} min={0} max={20} step={1} onChange={v => set({ tau: v })} format={v => `${v} answers`} />
        </div>
        <Bars values={rawS} events selected={week} onSelect={setWeek} labels={labels} line={smooth} format={v => v.toFixed(2)} max={1.12}
          titleOf={i => rawS[i] === null ? 'no answers' : `raw ${rawS[i]!.toFixed(2)} · smoothed ${smooth[i]!.toFixed(2)}`} />
        <ul className={styles.legend}><li><i className={styles.barKey} />raw weekly score</li><li><i className={styles.lineKey} />smoothed score</li>{rawS.some(v => v === null) && <li><i className={styles.emptyKey} />fewer than {s.minAnswers} usable answers: no score</li>}</ul>
        <EventKey />
        <Equation label={weekName}>{rawS[week] === null ? 'no answers this week' : <>
          ({row[0]} × 1 + {row[1]} × {c[1].toFixed(2)} + {row[2]} × {c[2].toFixed(2)}) ÷ {n} = {rawS[week]!.toFixed(3)}
          <span className={styles.arrow}>→</span> smoothed <b>{smooth[week]!.toFixed(3)}</b></>}
        </Equation>
      </>}

      {is('combine') && <>
        <Kpis items={[
          { label: 'This prompt, Jan to Aug', value: whole.format(sum(imp)) },
          { label: 'All 40 prompts', value: whole.format(sum(category.total)) },
          { label: slice === 'prompt' ? 'This prompt\'s share' : `${prompt.topic}'s share`, value: pct(sum(slice === 'prompt' ? imp : topicImp) / sum(category.total), 1) },
        ]} />
        <div className={styles.segmented} role="group" aria-label="Slice inside the category">
          <button type="button" aria-pressed={slice === 'prompt'} onClick={() => setSlice('prompt')}>This prompt</button>
          <button type="button" aria-pressed={slice === 'topic'} onClick={() => setSlice('topic')}>Its area: {prompt.topic}</button>
        </div>
        <Bars values={category.total} inner={slice === 'prompt' ? imp : topicImp} selected={week} onSelect={setWeek} labels={labels} events
          titleOf={i => `category ${whole.format(category.total[i]!)} · this prompt ${imp[i] === null ? 'none' : whole.format(imp[i]!)}`} />
        <ul className={styles.legend}><li><i className={styles.combineKey} />all 40 prompts</li><li><i className={styles.innerKey} />{slice === 'prompt' ? 'this prompt' : prompt.topic}</li></ul>
        <EventKey />
        <Equation label={weekName}>{smooth[week] === null ? 'no score this week, so no impressions from this prompt' : <>
          {whole.format(weeks[week]!)} requests × {smooth[week]!.toFixed(3)} = <b>{whole.format(imp[week]!)}</b> for this prompt
          <span className={styles.arrow}>→</span> <b>{whole.format(category.total[week]!)}</b> for the category</>}
        </Equation>
        <div className={styles.csv}>
          <div className={styles.csvHead}><span>weekly.csv</span>
            <button type="button" className={styles.download} onClick={download}><Download size={14} aria-hidden="true" />Download all {data.weekStarts.length} weeks</button>
          </div>
          <table>
            <thead><tr><th>granularity</th><th>period_start_date</th><th>period_end_date</th><th>ai_search_impressions</th></tr></thead>
            <tbody>
              {[week - 1, week, week + 1].filter(i => i >= 0 && i < data.weekStarts.length).map(i => <tr key={i} className={i === week ? styles.rowOn : undefined}>
                <td>weekly</td><td>{data.weekStarts[i]}</td><td>{weekEnd(data.weekStarts[i]!)}</td><td>{category.total[i]!.toFixed(2)}</td>
              </tr>)}
            </tbody>
          </table>
        </div>
      </>}
    </div>

    <div className={styles.nav}>
      <button type="button" onClick={() => go(step - 1)} disabled={step === 0}><ArrowLeft size={15} aria-hidden="true" />Back</button>
      <span>Step {step + 1} of {steps.length} · {current.title}</span>
      <button type="button" onClick={() => go(step + 1)} disabled={step === steps.length - 1}>Next<ArrowRight size={15} aria-hidden="true" /></button>
    </div>
  </section>;
}
