import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import { lanes, methodStages, type StageId } from '@docs/lib/method-steps';
import { resolveDocsHref, type DocsVersion } from '@docs/lib/versions';
import styles from './step-trail.module.css';

const ROW = { demand: 50, answers: 132, middle: 91 } as const;
const LABEL_GAP = 22;
const START = 46;
const FREEZE = 150;
const COL = [278, 376, 474, 572];
const MERGE = 694;
const position = [
  [START, ROW.middle], [FREEZE, ROW.middle],
  [COL[0], ROW.demand], [COL[1], ROW.demand], [COL[2], ROW.demand], [COL[3], ROW.demand],
  [COL[2], ROW.answers], [COL[3], ROW.answers],
  [MERGE, ROW.middle],
] as const;
const labels = [
  ['Map topics', 'and prompts'], ['Freeze prompts', 'and period'],
  ['Match and', 'assign'], ['Correct', 'matching'], ['Combine panels', 'and scale'], ['Split into', 'weeks'],
  ['Collect and', 'classify'], ['Score and', 'smooth'],
  ['Aggregate', 'and export'],
] as const;

const TRACK_START = FREEZE + 106;
const gradients = [
  { id: 'trail-topics-demand', from: 'topics', to: 'demand', x1: FREEZE + 50, x2: TRACK_START },
  { id: 'trail-topics-answers', from: 'topics', to: 'answers', x1: FREEZE + 50, x2: TRACK_START },
  { id: 'trail-demand-combine', from: 'demand', to: 'combine', x1: MERGE - 80, x2: MERGE - 8 },
  { id: 'trail-answers-combine', from: 'answers', to: 'combine', x1: MERGE - 80, x2: MERGE - 8 },
] as const;
const laneLabels = [
  { id: 'topics', x: (START + FREEZE) / 2, y: ROW.middle - LABEL_GAP, anchor: 'middle' },
  { id: 'demand', x: TRACK_START, y: ROW.demand - 12, anchor: 'start' },
  { id: 'answers', x: TRACK_START, y: ROW.answers + 22, anchor: 'start' },
  { id: 'combine', x: MERGE, y: ROW.middle - LABEL_GAP, anchor: 'middle' },
] as const;

type Track = { key: string; d: string; to: number; lane?: string; gradient?: string };

type MapProps = { index: number; reached?: number; onSelect?: (i: number) => void; names?: readonly (readonly [string, string])[]; version?: DocsVersion };

export function StageMap({ index, reached: upTo = index, onSelect, names = labels, version }: MapProps) {
  const reached = (i: number) => i <= upTo;
  const track = (to: number) => reached(to) ? styles.trackDone : styles.track;
  const branch = (y: number, x: number) => `M${FREEZE + 10} ${ROW.middle} H${FREEZE + 50} C${FREEZE + 80} ${ROW.middle} ${FREEZE + 80} ${y} ${TRACK_START} ${y} H${x}`;
  const merge = (y: number) => `M${COL[3]} ${y} H${MERGE - 72} C${MERGE - 34} ${y} ${MERGE - 34} ${ROW.middle} ${MERGE - 10} ${ROW.middle}`;
  const tracks: Track[] = [
    { key: 'answers-branch', d: branch(ROW.answers, COL[2]), to: 6, gradient: 'trail-topics-answers' },
    { key: 'answers-row', d: `M${COL[2]} ${ROW.answers} H${COL[3]}`, to: 7, lane: 'answers' },
    { key: 'answers-merge', d: merge(ROW.answers), to: 8, gradient: 'trail-answers-combine' },
    { key: 'topics', d: `M${START} ${ROW.middle} H${FREEZE}`, to: 1, lane: 'topics' },
    { key: 'demand-branch', d: branch(ROW.demand, COL[0]), to: 2, gradient: 'trail-topics-demand' },
    ...COL.slice(0, 3).map((x, i) => ({ key: `demand-${x}`, d: `M${x} ${ROW.demand} H${COL[i + 1]}`, to: i + 3, lane: 'demand' })),
    { key: 'demand-merge', d: merge(ROW.demand), to: 8, gradient: 'trail-demand-combine' },
  ];
  return <svg viewBox="0 0 760 184" className={styles.map} role="list">
      <defs>
        {gradients.map(g => <linearGradient key={g.id} id={g.id} gradientUnits="userSpaceOnUse" x1={g.x1} y1="0" x2={g.x2} y2="0">
          <stop offset="0" style={{ stopColor: `var(--lane-${g.from})` }} />
          <stop offset="1" style={{ stopColor: `var(--lane-${g.to})` }} />
        </linearGradient>)}
      </defs>
      {laneLabels.map(l => <text key={l.id} x={l.x} y={l.y} textAnchor={l.anchor} className={styles.lane} data-lane={l.id}>
        {lanes.find(x => x.id === l.id)!.title}<title>{lanes.find(x => x.id === l.id)!.detail}</title>
      </text>)}
      {tracks.filter(tr => !reached(tr.to)).concat(tracks.filter(tr => reached(tr.to))).map(tr =>
        <path key={tr.key} d={tr.d} className={track(tr.to)} data-lane={tr.lane}
          style={reached(tr.to) && tr.gradient ? { stroke: `url(#${tr.gradient})` } : undefined} />)}
      {methodStages.map((s, i) => {
        const [x, y] = position[i]!;
        const state = i === index ? 'current' : reached(i) ? 'done' : 'next';
        const body = <>
          {i === index && <circle cx={x} cy={y} r="13" className={styles.halo} />}
          <circle cx={x} cy={y} r={i === index ? 7.5 : 6} className={styles.node} />
          <rect x={x - 48} y={y - 14} width="96" height="62" className={styles.hit} />
          <text x={x} y={y + 26} textAnchor="middle" className={styles.name}>{names[i]![0]}</text>
          <text x={x} y={y + 41} textAnchor="middle" className={styles.name}>{names[i]![1]}</text>
        </>;
        return onSelect
          ? <g key={s.id} role="listitem" tabIndex={0} aria-label={`${names[i]!.join(' ')}`} aria-current={i === index ? 'step' : undefined} className={styles.stop} data-state={state} data-lane={s.lane}
              onClick={() => onSelect(i)} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onSelect(i); } }}>{body}</g>
          : <a key={s.id} href={resolveDocsHref(s.href, version)} role="listitem" aria-label={s.title} aria-current={i === index ? 'page' : undefined} className={styles.stop} data-state={state} data-lane={s.lane}>{body}</a>;
      })}
    </svg>;
}

export function StepTrail({ current, version }: { current: StageId; version?: DocsVersion }) {
  const index = methodStages.findIndex(s => s.id === current);
  const stage = methodStages[index]!;
  const lane = lanes.find(l => l.id === stage.lane)!;
  const next = methodStages[index + 1];
  return <nav className={`${styles.trail} not-prose`} aria-label="Where this page sits in the methodology">
    <StageMap index={index} version={version} />
    <div className={styles.compact}>
      <p><span>{lane.title}</span>{stage.title}</p>
      {next && <Link href={resolveDocsHref(next.href, version)}>{next.title}<ArrowRight size={14} aria-hidden="true" /></Link>}
    </div>
  </nav>;
}
