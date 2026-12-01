export type Panel = { name: string; messages: number[]; matches: number[] };

export const examplePanels: Panel[] = [
  { name: 'Panel A', messages: [800, 200], matches: [96, 8] },
  { name: 'Panel B', messages: [200, 800], matches: [12, 80] },
];

export function normalizePanels(panels: Panel[], targets: number[], populationTotal: number) {
  if (!panels.length || !targets.length || !Number.isFinite(populationTotal) || populationTotal < 0 ||
    targets.some(t => !Number.isFinite(t) || t < 0) || Math.abs(targets.reduce((a, b) => a + b, 0) - 1) > 1e-10) {
    throw new Error('Use nonnegative targets summing to one and a finite population total.');
  }
  for (const panel of panels) {
    if (panel.messages.length !== targets.length || panel.matches.length !== targets.length ||
      panel.messages.some((m, b) => !Number.isFinite(m) || m < 0 || !Number.isFinite(panel.matches[b]) || panel.matches[b] < 0 || panel.matches[b] > m)) {
      throw new Error('Each cell needs eligible counts and matches between zero and its eligible count.');
    }
  }
  const counts = targets.map((_, b) => panels.reduce((sum, panel) => sum + panel.messages[b], 0));
  const total = counts.reduce((a, b) => a + b, 0);
  if (total <= 0 || counts.some((m, b) => targets[b] > 0 && m === 0)) {
    throw new Error('Every positive target needs observed support.');
  }
  const factors = counts.map((m, b) => m > 0 ? targets[b] * total / m : 0);
  const sourceMass = panels.map(panel => panel.messages.reduce((sum, m, b) => sum + m * factors[b], 0) / total);
  const pooledShare = panels.reduce((sum, panel) => sum + panel.matches.reduce((n, a, b) => n + a * factors[b], 0), 0) / total;
  const separateShares = panels.map(panel => {
    if (panel.messages.some((m, b) => targets[b] > 0 && m === 0)) return null;
    return targets.reduce((sum, t, b) => sum + (panel.messages[b] > 0 ? t * panel.matches[b] / panel.messages[b] : 0), 0);
  });
  return { counts, total, factors, sourceMass, pooledShare, separateShares, pooledVolume: pooledShare * populationTotal };
}

export function blendShares(shares: (number | null)[], weights: number[]) {
  if (shares.length !== weights.length || !shares.length || weights.some(w => !Number.isFinite(w) || w < 0) || Math.abs(weights.reduce((a, b) => a + b, 0) - 1) > 1e-10) {
    throw new Error('Blend weights must be finite, nonnegative, and sum to one.');
  }
  let result = 0;
  for (let i = 0; i < shares.length; i++) {
    if (weights[i] === 0) continue;
    const share = shares[i];
    if (share === null) return null;
    if (!Number.isFinite(share) || share < 0 || share > 1) throw new Error('Invalid source share.');
    result += share * weights[i];
  }
  return result;
}
