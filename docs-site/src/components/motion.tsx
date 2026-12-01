'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { Pause, Play } from 'lucide-react';
import Image from 'next/image';
import styles from './motion.module.css';

type Step = { label: string; at: number; until: number };

type Props = { name: string; still: string; alt: string; width: number; height: number };

export function Motion({ steps, plays = 1, controls = false, ...props }: Props & { steps?: [Step, ...Step[]]; plays?: number; controls?: boolean }) {
  return steps ? <StepMotion {...props} steps={steps} /> : <AutoMotion {...props} plays={plays} controls={controls} />;
}

function StepMotion({ name, still, alt, width, height, steps }: Props & { steps: [Step, ...Step[]] }) {
  const refs = useRef<(HTMLVideoElement | null)[]>([]);
  const stopAt = useRef<number | null>(null);
  const frame = useRef<HTMLDivElement | null>(null);
  const [playing, setPlaying] = useState(false);
  const [active, setActive] = useState(0);
  const videos = () => refs.current.filter((v): v is HTMLVideoElement => v !== null);

  useEffect(() => {
    const [main] = refs.current.filter((v): v is HTMLVideoElement => v !== null);
    if (!main) return;
    const onTime = () => {
      const time = main.currentTime;
      let index = 0;
      steps.forEach((s, i) => { if (time >= s.at) index = i; });
      setActive(index);
      if (main.duration && time >= main.duration - 0.1) {
        for (const v of refs.current) v?.pause();
        stopAt.current = null;
        setActive(steps.length - 1);
        setPlaying(false);
        return;
      }
      if (stopAt.current !== null && time >= stopAt.current) {
        for (const v of refs.current) v?.pause();
        stopAt.current = null;
        setPlaying(false);
      }
    };
    const onEnded = () => {
      stopAt.current = null;
      setActive(steps.length - 1);
      setPlaying(false);
    };
    main.addEventListener('timeupdate', onTime);
    main.addEventListener('ended', onEnded);
    return () => {
      main.removeEventListener('timeupdate', onTime);
      main.removeEventListener('ended', onEnded);
    };
  }, [steps]);

  useEffect(() => {
    const target = frame.current;
    if (!target || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(e => e.isIntersecting)) return;
      observer.disconnect();
      for (const v of refs.current) v?.play().catch(() => undefined);
      setPlaying(true);
    }, { threshold: 0.6 });
    observer.observe(target);
    return () => observer.disconnect();
  }, []);

  const toggle = () => {
    stopAt.current = null;
    for (const v of videos()) {
      if (playing) {
        v.pause();
      } else {
        if (v.ended || v.currentTime >= v.duration - 0.05) v.currentTime = 0;
        v.play().catch(() => undefined);
      }
    }
    setPlaying(!playing);
  };

  const jump = (i: number) => {
    const step = steps[i]!;
    stopAt.current = step.until;
    for (const v of videos()) {
      v.currentTime = step.at;
      v.play().catch(() => undefined);
    }
    setActive(i);
    setPlaying(true);
  };

  return <figure className={`${styles.motion} not-prose`}>
    <div className={styles.frame} ref={frame}>
      {(['', '-dark'] as const).map((suffix, i) => <video
        key={suffix}
        ref={el => { refs.current[i] = el; }}
        className={`${styles.video} ${suffix ? styles.dark : styles.light}`}
        src={`/motion/${name}${suffix}.mp4`}
        width={width}
        height={height}
        muted
        playsInline
        preload="auto"
        aria-label={alt}
      />)}
      <Image unoptimized src={`/figures/${still}.svg`} alt={alt} width={width} height={height} className={`${styles.still} ${styles.light}`} />
      <Image unoptimized src={`/figures/${still}-dark.svg`} alt="" aria-hidden="true" width={width} height={height} className={`${styles.still} ${styles.dark}`} />
    </div>
    <div className={styles.controls}>
      <button type="button" className={styles.toggle} onClick={toggle} aria-label={playing ? 'Pause animation' : 'Play animation'}>
        {playing ? <Pause size={14} aria-hidden="true" /> : <Play size={14} aria-hidden="true" />}
      </button>
      <ol className={styles.steps} aria-label="Animation steps">
        {steps.map((s, i) => <li key={s.label}>
          <button type="button" className={styles.step} data-active={i === active} aria-current={i === active ? 'step' : undefined} onClick={() => jump(i)}>
            <span className={styles.number}>{i + 1}</span>{s.label}
          </button>
        </li>)}
      </ol>
    </div>
  </figure>;
}

const live = (videos: (HTMLVideoElement | null)[]) => videos.filter((v): v is HTMLVideoElement => v !== null);

const restart = (videos: (HTMLVideoElement | null)[]) => {
  for (const v of live(videos)) {
    v.currentTime = 0;
    v.play().catch(() => undefined);
  }
};

function AutoMotion({ name, still, alt, width, height, plays, controls }: Props & { plays: number; controls: boolean }) {
  const refs = useRef<(HTMLVideoElement | null)[]>([]);
  const frame = useRef<HTMLDivElement | null>(null);
  const left = useRef(plays);
  const [playing, setPlaying] = useState(false);
  const start = useCallback(() => {
    left.current = plays;
    restart(refs.current);
    setPlaying(true);
  }, [plays]);

  const toggle = () => {
    const [main] = live(refs.current);
    if (!main) return;
    if (playing) {
      for (const v of live(refs.current)) v.pause();
      setPlaying(false);
    } else if (main.ended || main.currentTime >= main.duration - 0.05) {
      start();
    } else {
      for (const v of live(refs.current)) v.play().catch(() => undefined);
      setPlaying(true);
    }
  };

  useEffect(() => {
    const [main] = live(refs.current);
    if (!main) return;
    const onEnded = () => {
      left.current -= 1;
      if (left.current > 0) restart(refs.current);
      else setPlaying(false);
    };
    main.addEventListener('ended', onEnded);
    return () => main.removeEventListener('ended', onEnded);
  }, []);

  useEffect(() => {
    const target = frame.current;
    if (!target || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(e => e.isIntersecting)) return;
      observer.disconnect();
      start();
    }, { threshold: 0.6 });
    observer.observe(target);
    return () => observer.disconnect();
  }, [start]);

  return <figure className={`${styles.motion} not-prose`}>
    <div className={`${styles.frame} ${styles.solo} ${controls ? styles.manual : ''}`} ref={frame} onClick={controls ? undefined : start} title={controls ? undefined : 'Replay'}>
      {(['', '-dark'] as const).map((suffix, i) => <video
        key={suffix}
        ref={el => { refs.current[i] = el; }}
        className={`${styles.video} ${suffix ? styles.dark : styles.light}`}
        src={`/motion/${name}${suffix}.mp4`}
        width={width}
        height={height}
        muted
        playsInline
        preload="auto"
        aria-label={alt}
      />)}
      <Image unoptimized src={`/figures/${still}.svg`} alt={alt} width={width} height={height} className={`${styles.still} ${styles.light}`} />
      <Image unoptimized src={`/figures/${still}-dark.svg`} alt="" aria-hidden="true" width={width} height={height} className={`${styles.still} ${styles.dark}`} />
      {controls && <button type="button" className={styles.corner} onClick={toggle} aria-label={playing ? 'Pause animation' : 'Play animation'}>
        {playing ? <Pause size={12} aria-hidden="true" /> : <Play size={12} aria-hidden="true" />}
      </button>}
    </div>
  </figure>;
}
