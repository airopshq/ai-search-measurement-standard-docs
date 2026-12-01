// Synthetic worked example only; not the complete research pipeline.
// Node.js 24+: node calculate-exposure.mjs prompt-inputs.csv
// Prints weekly CSV to stdout. Diagnostics go to stderr.
import { readFileSync } from 'node:fs';

const inputPath = process.argv[2];
if (!inputPath) throw new Error('Usage: node calculate-exposure.mjs prompt-inputs.csv');
const expectedHeader = 'prompt_id,estimated_volume,recommendation_rate,positive_mention_only_rate,neutral_mention_only_rate';
const [header, ...lines] = readFileSync(inputPath, 'utf8').trim().split(/\r?\n/);
if (header !== expectedHeader) throw new Error('Unexpected CSV schema');
// This teaching example deliberately accepts only the simple unquoted CSV schema above.
const positiveCredit = 0.25;
const neutralCredit = 0.10;
let total = 0;
const ids = new Set();
if (!lines.length) throw new Error('No prompt rows');
for (const line of lines) {
  const fields = line.split(',');
  if (fields.length !== 5 || fields.some(value => value.trim() === '')) throw new Error('Missing or invalid row fields');
  const [id, ...values] = fields;
  if (ids.has(id)) throw new Error(`Duplicate prompt_id: ${id}`);
  ids.add(id);
  const [volume, recommendation, positiveOnly, neutralOnly] = values.map(Number);
  if (![volume, recommendation, positiveOnly, neutralOnly].every(Number.isFinite) || volume < 0) throw new Error(`Invalid values for ${id}`);
  if ([recommendation, positiveOnly, neutralOnly].some(v => v < 0 || v > 1) || recommendation + positiveOnly + neutralOnly > 1 + 1e-10) throw new Error(`Answer states are not valid exclusive rates for ${id}`);
  const score = recommendation + positiveCredit * positiveOnly + neutralCredit * neutralOnly;
  const impressions = volume * score;
  total += impressions;
  console.error(`${id}: score=${score.toFixed(3)}, impressions=${impressions.toFixed(2)}`);
}
console.log('granularity,period_start_date,period_end_date,ai_search_impressions');
console.log(`weekly,2026-01-05,2026-01-11,${total.toFixed(2)}`);
