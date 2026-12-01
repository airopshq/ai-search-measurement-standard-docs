export type Lane = 'topics' | 'demand' | 'answers' | 'combine';

export type MethodStage = {
  id: string;
  title: string;
  lane: Lane;
  href: string;
};

export const methodStages = [
  { id: 'topic-mapping', title: 'Map topics and generate prompts', lane: 'topics', href: '/docs/technical/topic-mapping' },
  { id: 'question-history', title: 'Freeze prompts and period', lane: 'topics', href: '/docs/technical/question-history' },
  { id: 'matching', title: 'Match and assign messages', lane: 'demand', href: '/docs/technical/matching' },
  { id: 'matching-correction', title: 'Correct matching mistakes', lane: 'demand', href: '/docs/technical/matching-correction' },
  { id: 'panel-normalization', title: 'Combine panels and scale', lane: 'demand', href: '/docs/technical/panel-normalization' },
  { id: 'weekly-allocation', title: 'Split months into weeks', lane: 'demand', href: '/docs/technical/weekly-allocation' },
  { id: 'answer-states', title: 'Collect and classify answers', lane: 'answers', href: '/docs/technical/answer-states' },
  { id: 'answer-scores', title: 'Score and smooth', lane: 'answers', href: '/docs/technical/answer-scores' },
  { id: 'aggregation-export', title: 'Aggregate and export', lane: 'combine', href: '/docs/technical/aggregation-export' },
] as const satisfies readonly MethodStage[];

export type StageId = (typeof methodStages)[number]['id'];

export const lanes = [
  { id: 'topics', title: 'Topics', detail: 'Which questions are measured?' },
  { id: 'demand', title: 'Demand', detail: 'How often is the question asked?' },
  { id: 'answers', title: 'Brand answers', detail: 'How does the brand show up?' },
  { id: 'combine', title: 'Combine', detail: 'Demand times score, added up' },
] as const satisfies readonly { id: Lane; title: string; detail: string }[];
