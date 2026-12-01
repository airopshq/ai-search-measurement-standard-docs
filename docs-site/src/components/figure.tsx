import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { Download } from 'lucide-react';
import Image from 'next/image';
import styles from './figure.module.css';

const size = (name: string) => {
  const head = readFileSync(join(process.cwd(), 'public', 'figures', `${name}.svg`), 'utf8').slice(0, 400);
  const [, , width, height] = head.match(/viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"/)!.slice(1).map(Number);
  return { width: width!, height: height! };
};

export function Figure({ name, alt, caption, wide = false }: { name: string; alt: string; caption?: string; wide?: boolean }) {
  const { width, height } = size(name);
  return <figure className={`${styles.figure} ${wide ? styles.wide : ''} not-prose`}>
    <div className={styles.art}>
      <Image unoptimized src={`/figures/${name}.svg`} alt={alt} width={width} height={height} className={styles.light} />
      <Image unoptimized src={`/figures/${name}-dark.svg`} alt="" aria-hidden="true" width={width} height={height} className={styles.dark} />
    </div>
    <figcaption className={styles.caption}>
      {caption && <span>{caption}</span>}
      <a href={`/figures/${name}.svg`} download className={styles.download}><Download size={13} aria-hidden="true" />SVG</a>
    </figcaption>
  </figure>;
}
