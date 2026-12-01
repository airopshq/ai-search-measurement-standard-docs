export const researchPapers = [
  {
    slug: 'prompt-validation',
    title: 'Validating Prompt Instruments for AI Search Measurement',
    byline: 'AirOps research paper',
    pdf: '/papers/prompt-validation.pdf',
  },
  {
    slug: 'prompt-volume',
    title: 'Estimating Question-Level ChatGPT Demand from Behavioral Panels',
    byline: 'AirOps research paper · version 2, September 27, 2026',
    pdf: '/papers/prompt-volume.pdf',
  },
] as const;
export type ResearchSlug = (typeof researchPapers)[number]['slug'];
