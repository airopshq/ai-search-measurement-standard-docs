export type StateCounts = [number, number, number, number, number];

export type Prompt = {
  id: string;
  text: string;
  topic: string;
  stage: string;
  monthlyVolume: number[];
  weeklyCounts: StateCounts[];
};

export type Category = {
  category: string;
  engine: string;
  months: string[];
  daysInMonth: number[];
  year: number;
  weekStarts: string[];
  prompts: Prompt[];
};

export type Settings = {
  population: number;
  correction: number;
  positive: number;
  neutral: number;
  tau: number;
  minAnswers: number;
  timing: number;
  young: number;
};

export const defaults: Settings = { population: 50, correction: 1.2, positive: 0.25, neutral: 0.1, tau: 3, minAnswers: 1, timing: 0, young: 0.6 };

const WEEKDAY = 1.15;
const WEEKEND = 0.6;

const ETA = 0.5;
const DAY = 86_400_000;

const AGE_SKEW: Record<string, number> = {
  'Cheap flights': 1.6, 'Family travel': 1.5, Baggage: 1.15, 'Pets and assistance': 1.0, 'Delays and cancellations': 0.9,
  'Flights to Europe': 0.85, 'Seat comfort': 0.75, 'Loyalty programs': 0.6,
};

export function ageRatio(prompt: Prompt) {
  return AGE_SKEW[prompt.topic] ?? 1;
}

export function ageShares(share: number, prompt: Prompt) {
  const r = ageRatio(prompt);
  const base = defaults.young * r + 1 - defaults.young;
  return { young: (share * r) / base, old: share / base };
}

export function ageFactor(prompt: Prompt, young: number) {
  const r = ageRatio(prompt);
  return (young * r + 1 - young) / (defaults.young * r + 1 - defaults.young);
}

export function monthlyDemand(prompt: Prompt, s: Settings) {
  const factor = (s.population / defaults.population) * (s.correction / defaults.correction) * ageFactor(prompt, s.young ?? defaults.young);
  return prompt.monthlyVolume.map(v => v * factor);
}

function dayWeight(day: Date) {
  const wd = day.getUTCDay();
  return wd === 0 || wd === 6 ? WEEKEND : WEEKDAY;
}

function monthWeight(year: number, month: number, days: number) {
  let total = 0;
  for (let d = 1; d <= days; d++) total += dayWeight(new Date(Date.UTC(year, month, d)));
  return total;
}

export function dayShare(day: Date, data: Pick<Category, 'daysInMonth' | 'year'>, timing = 0) {
  const m = day.getUTCMonth();
  const days = data.daysInMonth[m]!;
  const curve = dayWeight(day) / monthWeight(data.year, m, days);
  return (1 - timing) / days + timing * curve;
}

export function weeklyDemand(monthly: number[], data: Pick<Category, 'weekStarts' | 'daysInMonth' | 'year'>, timing = 0) {
  return data.weekStarts.map(start => {
    const first = Date.parse(`${start}T00:00:00Z`);
    let total = 0;
    for (let d = 0; d < 7; d++) {
      const day = new Date(first + d * DAY);
      if (day.getUTCFullYear() !== data.year) continue;
      const m = day.getUTCMonth();
      if (m >= monthly.length) continue;
      total += monthly[m]! * dayShare(day, data, timing);
    }
    return total;
  });
}

export function credits(s: Settings) {
  if (!(s.neutral <= s.positive && s.positive <= 1 && s.neutral >= 0)) throw new Error('Credits must satisfy 0 <= neutral <= positive <= 1.');
  return [1, s.positive, s.neutral, 0, 0] as const;
}

export function rawScores(counts: StateCounts[], s: Settings) {
  const c = credits(s);
  const min = Math.max(1, s.minAnswers ?? 1);
  return counts.map(row => {
    const n = row.reduce((a, b) => a + b, 0);
    return n < min ? null : row.reduce((a, v, i) => a + v * c[i]!, 0) / n;
  });
}

export function smoothedScores(counts: StateCounts[], s: Settings) {
  if (!(s.tau >= 0)) throw new Error('Prior strength must be nonnegative.');
  const c = credits(s);
  const totals = counts.reduce<number[]>((acc, row) => acc.map((v, i) => v + row[i]!), [0, 0, 0, 0, 0]);
  const min = Math.max(1, s.minAnswers ?? 1);
  return counts.map(row => {
    const n = row.reduce((a, b) => a + b, 0);
    if (n < min) return null;
    const other = totals.map((v, i) => v - row[i]!);
    const otherN = other.reduce((a, b) => a + b, 0);
    const prior = other.map(v => (v + ETA) / (otherN + 5 * ETA));
    const theta = row.map((v, i) => (v + s.tau * prior[i]!) / (n + s.tau));
    return theta.reduce((a, v, i) => a + v * c[i]!, 0);
  });
}

export function promptImpressions(prompt: Prompt, data: Category, s: Settings) {
  const weekly = weeklyDemand(monthlyDemand(prompt, s), data, s.timing);
  const score = smoothedScores(prompt.weeklyCounts, s);
  return weekly.map((v, w) => (score[w] === null ? null : v * score[w]!));
}

export function categorySeries(data: Category, s: Settings) {
  const weeks = data.weekStarts.length;
  const total = new Array<number>(weeks).fill(0);
  const covered = new Array<number>(weeks).fill(0);
  const demand = new Array<number>(weeks).fill(0);
  for (const p of data.prompts) {
    const weekly = weeklyDemand(monthlyDemand(p, s), data, s.timing);
    const imp = promptImpressions(p, data, s);
    weekly.forEach((v, w) => {
      demand[w] += v;
      if (imp[w] !== null) {
        total[w] += imp[w]!;
        covered[w] += v;
      }
    });
  }
  return { total, observedDemand: covered.map((v, w) => (demand[w] ? v / demand[w]! : 0)) };
}

export function weeklyCsv(data: Category, s: Settings) {
  const { total } = categorySeries(data, s);
  const rows = data.weekStarts.map((start, w) => {
    const end = new Date(Date.parse(`${start}T00:00:00Z`) + 6 * DAY).toISOString().slice(0, 10);
    return `weekly,${start},${end},${total[w]!.toFixed(2)}`;
  });
  return ['granularity,period_start_date,period_end_date,ai_search_impressions', ...rows].join('\n') + '\n';
}

export const PANEL_MESSAGES = 20_000;
export const MIN_ANSWERS = 5;

export function panelShares(prompt: Prompt) {
  const base = defaults.population * 1e6 * defaults.correction;
  return prompt.monthlyVolume.map(v => v / base);
}

export function panelAssigned(prompt: Prompt) {
  return panelShares(prompt).map(share => share * PANEL_MESSAGES);
}

export function weekDays(start: string, data: Pick<Category, 'year'>) {
  const first = Date.parse(`${start}T00:00:00Z`);
  const byMonth = new Map<number, number>();
  for (let d = 0; d < 7; d++) {
    const day = new Date(first + d * DAY);
    if (day.getUTCFullYear() !== data.year) continue;
    const m = day.getUTCMonth();
    byMonth.set(m, (byMonth.get(m) ?? 0) + 1);
  }
  return [...byMonth.entries()].map(([month, days]) => ({ month, days }));
}

export function weekEnd(start: string) {
  return new Date(Date.parse(`${start}T00:00:00Z`) + 6 * DAY).toISOString().slice(0, 10);
}

export function topicImpressions(topic: string, data: Category, s: Settings) {
  const total = new Array<number>(data.weekStarts.length).fill(0);
  for (const p of data.prompts) {
    if (p.topic !== topic) continue;
    promptImpressions(p, data, s).forEach((v, w) => { total[w] += v ?? 0; });
  }
  return total;
}

const SCHEDULED = 7;
const UPDATE_WEEKS = [26, 27];

function noise(id: string, week: number) {
  let h = 2166136261;
  for (const ch of `${id}:${week}`) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return ((h >>> 0) % 10000) / 10000;
}

export function droppedAnswers(id: string, week: number) {
  const r = noise(id, week);
  let dropped = r < 0.05 ? 3 : r < 0.14 ? 2 : r < 0.36 ? 1 : 0;
  if (UPDATE_WEEKS.includes(week)) dropped += 2;
  return dropped;
}

export function usableCounts(prompt: Prompt): StateCounts[] {
  return prompt.weeklyCounts.map((row, w) => {
    const n = row.reduce((a, b) => a + b, 0);
    if (n === 0) return row;
    let drop = Math.min(droppedAnswers(prompt.id, w), n);
    const out = [...row] as StateCounts;
    for (const i of [4, 3, 2, 1, 0]) {
      const take = Math.min(drop, out[i]!);
      out[i] -= take;
      drop -= take;
    }
    return out;
  });
}

export function withUsableAnswers(data: Category): Category {
  return { ...data, prompts: data.prompts.map(p => ({ ...p, weeklyCounts: usableCounts(p) })) };
}

export const scheduledAnswers = SCHEDULED;

export const AGE_BANDS = ['18–44', '45+'] as const;
export const REGIONS = ['Urban', 'Suburban', 'Rural'] as const;
export const PANEL_TABLE = [[0.36, 0.22, 0.12], [0.10, 0.10, 0.10]];
export const IPF_EPS = 1e-4;

export function regionTargets(urban: number) {
  return [urban, (1 - urban) * 0.6, (1 - urban) * 0.4];
}

export function ipf(start: number[][], rows: number[], cols: number[], cycles = 12) {
  const gap = (q: number[][]) => Math.max(
    ...q.map((r, i) => Math.abs(r.reduce((a, b) => a + b, 0) - rows[i]!)),
    ...cols.map((t, j) => Math.abs(q.reduce((a, r) => a + r[j]!, 0) - t)),
  );
  let q = start.map(r => [...r]);
  const states = [q.map(r => [...r])];
  const gaps = [gap(q)];
  const factors: { kind: 'row' | 'col'; f: number[] }[] = [];
  for (let c = 0; c < cycles; c++) {
    const fr = rows.map((t, i) => t / q[i]!.reduce((a, b) => a + b, 0));
    q = q.map((r, i) => r.map(v => v * fr[i]!));
    states.push(q.map(r => [...r])); gaps.push(gap(q)); factors.push({ kind: 'row', f: fr });
    const fc = cols.map((t, j) => t / q.reduce((a, r) => a + r[j]!, 0));
    q = q.map(r => r.map((v, j) => v * fc[j]!));
    states.push(q.map(r => [...r])); gaps.push(gap(q)); factors.push({ kind: 'col', f: fc });
  }
  return { states, gaps, factors };
}

export function panelAgeMix() {
  return PANEL_TABLE.map(r => r.reduce((a, b) => a + b, 0));
}
