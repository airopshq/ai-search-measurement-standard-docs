import { BRAND_DOTS, BRAND_TILE } from '@docs/lib/brand-dots';

export function BrandMark({ className = '' }: { className?: string }) {
  return (
    <svg className={className} width="30" height="30" viewBox="0 0 64 64" aria-hidden="true">
      <rect width="64" height="64" rx="16" fill={BRAND_TILE} />
      {BRAND_DOTS.map(([x, y, r, c]) => <circle key={`${x}-${y}`} cx={x} cy={y} r={r} fill={c} />)}
    </svg>
  );
}

export function Brand() {
  return <span className="brand"><BrandMark /><span>AI Search<span className="brand-second">Measurement</span></span></span>;
}
