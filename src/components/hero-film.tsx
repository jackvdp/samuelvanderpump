"use client";

import { useEffect, useRef } from "react";
import { motion, useMotionValueEvent, useScroll, useTransform } from "framer-motion";
import { HERO_FRAMES, heroFrame } from "@/data/films";

// Opening film: a Blender camera move played frame-by-frame as you scroll.
// The section is several screens tall; the film stays pinned while the
// scroll position picks which of the rendered frames is on screen.
export default function HeroFilm() {
  const sectionRef = useRef<HTMLElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const frames = useRef<(HTMLImageElement | null)[]>([]);
  const current = useRef(0);
  const raf = useRef(0);

  const { scrollYProgress } = useScroll({ target: sectionRef, offset: ["start start", "end end"] });

  // draw the requested frame, or the nearest one that has loaded so far
  const draw = (index: number) => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx) return;
    let img: HTMLImageElement | null = null;
    for (let d = 0; d < HERO_FRAMES && !img; d++) {
      img = frames.current[index - d] ?? frames.current[index + d] ?? null;
    }
    if (!img) return;
    const { width: cw, height: ch } = canvas;
    const scale = Math.max(cw / img.naturalWidth, ch / img.naturalHeight);
    const w = img.naturalWidth * scale;
    const h = img.naturalHeight * scale;
    ctx.drawImage(img, (cw - w) / 2, (ch - h) / 2, w, h);
  };

  const schedule = (index: number) => {
    current.current = index;
    cancelAnimationFrame(raf.current);
    raf.current = requestAnimationFrame(() => draw(index));
  };

  useMotionValueEvent(scrollYProgress, "change", (p) => {
    schedule(Math.min(HERO_FRAMES - 1, Math.max(0, Math.round(p * (HERO_FRAMES - 1)))));
  });

  // size the canvas to the screen at device resolution
  useEffect(() => {
    const resize = () => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(window.innerWidth * dpr);
      canvas.height = Math.round(window.innerHeight * dpr);
      draw(current.current);
    };
    resize();
    window.addEventListener("resize", resize);
    return () => window.removeEventListener("resize", resize);
  }, []);

  // load frames coarse-to-fine so scrubbing works before everything arrives
  useEffect(() => {
    const big = window.innerWidth * Math.min(window.devicePixelRatio || 1, 2) > 1000;
    const width = big ? 1600 : 800;
    const order: number[] = [];
    for (const step of [16, 8, 4, 2, 1]) {
      for (let i = 0; i < HERO_FRAMES; i += step) if (!order.includes(i)) order.push(i);
    }
    order.push(HERO_FRAMES - 1);
    let cancelled = false;
    frames.current = new Array(HERO_FRAMES).fill(null);
    let next = 0;
    const loadNext = () => {
      if (cancelled || next >= order.length) return;
      const i = order[next++];
      if (frames.current[i]) return loadNext();
      const img = new Image();
      img.decoding = "async";
      img.onload = () => {
        if (cancelled) return;
        frames.current[i] = img;
        if (Math.abs(i - current.current) <= 2 || i === 0) draw(current.current);
        loadNext();
      };
      img.onerror = loadNext;
      img.src = heroFrame(i, width);
    };
    // a few parallel lanes
    for (let lane = 0; lane < 4; lane++) loadNext();
    return () => {
      cancelled = true;
      cancelAnimationFrame(raf.current);
    };
  }, []);

  const titleOpacity = useTransform(scrollYProgress, [0, 0.22], [1, 0]);
  const titleY = useTransform(scrollYProgress, [0, 0.22], [0, -80]);
  const cueOpacity = useTransform(scrollYProgress, [0, 0.06], [1, 0]);
  const outroOpacity = useTransform(scrollYProgress, [0.72, 0.92], [0, 1]);
  const outroY = useTransform(scrollYProgress, [0.72, 0.92], [40, 0]);
  const progress = useTransform(scrollYProgress, [0, 1], ["0%", "100%"]);

  return (
    <section ref={sectionRef} className="relative h-[320vh] md:h-[420vh]" aria-label="Opening film">
      <div className="sticky top-0 h-screen overflow-hidden">
        {/* first frame as a background so something shows before the canvas paints */}
        <div
          className="absolute inset-0 bg-cover bg-center"
          style={{ backgroundImage: `url(${heroFrame(0, 800)})` }}
        />
        <canvas ref={canvasRef} className="absolute inset-0 h-full w-full" />
        <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-transparent to-black/50" />

        <motion.div
          style={{ opacity: titleOpacity, y: titleY }}
          className="absolute inset-x-0 bottom-0 px-8 pb-24 md:px-16 md:pb-28"
        >
          <p className="mb-4 text-xs uppercase tracking-[0.3em] text-white/60">A film rendered in Blender</p>
          <h1 className="font-serif-display text-[56px] italic leading-[0.9] md:text-[160px]">Samuel</h1>
          <p className="text-[56px] font-bold leading-[0.9] tracking-tight md:text-[160px]">Vanderpump</p>
        </motion.div>

        <motion.div
          style={{ opacity: outroOpacity, y: outroY }}
          className="absolute inset-x-0 top-0 px-8 pt-28 md:px-16 md:pt-36"
        >
          <p className="max-w-3xl text-2xl leading-snug text-white md:text-4xl">
            <span className="font-serif-display italic">Founder</span> of Vanderpump FX.{" "}
            <span className="font-serif-display italic">Host</span> of Vanderpod.{" "}
            <span className="font-serif-display italic">Face</span> of Made in Chelsea.{" "}
            <span className="font-serif-display italic">Ambassador</span> for organ donation.
          </p>
        </motion.div>

        <motion.div
          style={{ opacity: cueOpacity }}
          className="absolute bottom-8 right-8 hidden text-xs uppercase tracking-[0.3em] text-white/60 md:right-16 md:block"
        >
          Scroll to play ↓
        </motion.div>

        {/* film timeline */}
        <div className="absolute inset-x-8 bottom-6 h-px bg-white/15 md:inset-x-16 md:bottom-8 md:right-56">
          <motion.div className="h-px bg-[var(--flame)]" style={{ width: progress }} />
        </div>
      </div>
    </section>
  );
}
