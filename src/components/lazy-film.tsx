"use client";

import { useEffect, useRef, useState } from "react";
import { useReducedMotion } from "framer-motion";

type Props = { src: string; poster: string; className?: string };

// Muted looping film that only downloads near the viewport and only plays
// while on screen. With reduced motion it stays on its poster frame.
export default function LazyFilm({ src, poster, className }: Props) {
  const ref = useRef<HTMLVideoElement>(null);
  const [near, setNear] = useState(false);
  const reduce = useReducedMotion();

  useEffect(() => {
    const video = ref.current;
    if (!video) return;
    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setNear(true);
          if (!reduce) video.play().catch(() => {});
        } else {
          video.pause();
        }
      },
      { rootMargin: "300px 0px" },
    );
    io.observe(video);
    return () => io.disconnect();
  }, [reduce]);

  return (
    <video
      ref={ref}
      className={className}
      src={near && !reduce ? src : undefined}
      poster={poster}
      muted
      loop
      playsInline
      autoPlay={!reduce}
      preload="none"
      aria-hidden
    />
  );
}
