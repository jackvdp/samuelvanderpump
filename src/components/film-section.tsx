"use client";

import { motion } from "framer-motion";
import type { ReactNode } from "react";
import LazyFilm from "./lazy-film";
import { FILMS, type FilmId } from "@/data/films";

type Props = {
  id: string;
  number: string;
  title: string;
  film?: FilmId;
  children: ReactNode;
};

const reveal = {
  initial: { opacity: 0, y: 40 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, amount: 0.3 },
  transition: { duration: 0.9, ease: [0.22, 1, 0.36, 1] as const },
};

// One chapter of the page. Chapters with a film play it full-bleed behind
// the copy; the rest sit on black.
export default function FilmSection({ id, number, title, film, children }: Props) {
  const meta = film ? FILMS[film] : null;

  return (
    <section
      id={id}
      data-section={id}
      className={`relative flex scroll-mt-0 items-end overflow-hidden ${meta ? "min-h-[100svh]" : "min-h-[70svh]"}`}
    >
      {meta && (
        <>
          <LazyFilm src={meta.src} poster={meta.poster} className="absolute inset-0 h-full w-full object-cover" />
          {/* keep the copy legible over the film (copy spans the full width on phones) */}
          <div className="absolute inset-0 bg-black/45 md:hidden" />
          <div className="absolute inset-0 bg-gradient-to-r from-black/90 via-black/55 to-transparent" />
          <div className="absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-black to-transparent" />
          <div className="absolute inset-x-0 top-0 h-32 bg-gradient-to-b from-black to-transparent" />
        </>
      )}

      <div className="relative z-10 w-full px-8 pb-20 pt-32 md:px-16 md:pb-24">
        <motion.div {...reveal} className="mb-8 flex items-center gap-4 text-sm text-white/60">
          <span className="tabular-nums">{number}</span>
          <span className="h-px w-16 bg-white/40" />
          <span className="uppercase tracking-[0.3em]">Chapter</span>
        </motion.div>
        <motion.h2
          {...reveal}
          className="font-serif-display mb-10 text-[56px] italic leading-[0.95] md:text-[128px]"
        >
          {title}
        </motion.h2>
        <motion.div {...reveal} className="max-w-xl space-y-5">
          {children}
        </motion.div>
      </div>

      {meta && (
        <div className="absolute bottom-6 right-8 z-10 hidden items-center gap-3 text-[11px] uppercase tracking-[0.25em] text-white/50 md:right-16 md:flex">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-[var(--flame)]" />
          <span>
            {meta.title} · Blender / Cycles · {meta.seconds}s loop
          </span>
        </div>
      )}
    </section>
  );
}
