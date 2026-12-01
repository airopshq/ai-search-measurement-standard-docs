import Image from 'next/image';

export function MeasurementGraphic() {
  return (
    <figure className="hero-illustration">
      <Image src="/images/topic-to-evidence.svg" width={680} height={720} priority alt="A topic connects buyer questions to two estimates: how often people ask, and how the brand appears. Their product is AI Search Impressions, which a separate model or experiment must evaluate for business impact." />
      <figcaption>A measurement chain, not a causal shortcut.</figcaption>
    </figure>
  );
}
