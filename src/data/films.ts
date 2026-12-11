// The site's Blender films. Sources live in /blender; `npm run films` is not
// needed at build time: the encoded files are committed under public/films.

export type FilmId = "fx" | "podcast" | "television" | "charity";

export type Film = {
  src: string;
  poster: string;
  title: string; // shown in the film credit
  seconds: number;
};

export const FILMS: Record<FilmId, Film> = {
  fx: { src: "/films/fx.mp4", poster: "/films/fx.jpg", title: "Exchange", seconds: 5 },
  podcast: { src: "/films/podcast.mp4", poster: "/films/podcast.jpg", title: "On Air", seconds: 4 },
  television: { src: "/films/television.mp4", poster: "/films/television.jpg", title: "Screen Time", seconds: 5 },
  charity: { src: "/films/charity.mp4", poster: "/films/charity.jpg", title: "Heartbeat", seconds: 4 },
};

// The opening film is an image sequence scrubbed by scroll rather than a video,
// so every frame is addressable instantly in both directions.
export const HERO_FRAMES = 96;
export const heroFrame = (i: number, width: 800 | 1600) =>
  `/films/hero/${width}/${String(i).padStart(3, "0")}.webp`;
