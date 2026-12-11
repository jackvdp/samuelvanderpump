"use client";

import Image from "next/image";
import { motion } from "framer-motion";
import { aboutContent } from "@/data/content";

export default function About() {
  return (
    <section id="about" data-section="about" className="relative px-8 py-24 md:px-16 md:py-40">
      <div className="grid items-center gap-12 md:grid-cols-[5fr_7fr] md:gap-20">
        {/* the trigger wraps the clipped frame: a fully clipped element never counts as in view */}
        <motion.div initial="hidden" whileInView="shown" viewport={{ once: true, amount: 0.3 }}>
        <motion.div
          variants={{ hidden: { clipPath: "inset(100% 0 0 0)" }, shown: { clipPath: "inset(0% 0 0 0)" } }}
          transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }}
          className="relative aspect-[4/5] w-full overflow-hidden"
        >
          <Image
            src="/photos/main.jpg"
            alt="Samuel Vanderpump"
            fill
            sizes="(min-width: 768px) 40vw, 100vw"
            className="object-cover object-top"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
        </motion.div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}
        >
          <div className="mb-8 flex items-center gap-4 text-sm text-white/60">
            <span className="tabular-nums">{aboutContent.number}</span>
            <span className="h-px w-16 bg-white/40" />
            <span className="uppercase tracking-[0.3em]">{aboutContent.title}</span>
          </div>
          <p className="text-2xl leading-snug md:text-4xl">{aboutContent.description}</p>
        </motion.div>
      </div>
    </section>
  );
}
