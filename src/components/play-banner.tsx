import Link from "next/link";

export default function PlayBanner() {
  return (
    <section className="px-8 py-24 md:px-16">
      <Link
        href="/kart"
        className="group relative block overflow-hidden border border-white/20 px-8 py-14 transition-colors hover:border-[var(--flame)] md:px-14 md:py-20"
      >
        <div className="absolute inset-0 -translate-x-full bg-[var(--flame)] transition-transform duration-700 ease-out group-hover:translate-x-0" />
        <div className="relative flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="mb-4 text-xs uppercase tracking-[0.3em] text-white/60 group-hover:text-white">Interlude · Play</p>
            <p className="font-serif-display text-5xl italic leading-none md:text-8xl">Chelsea Kart</p>
          </div>
          <p className="max-w-sm text-white/75 group-hover:text-white">
            Pick a Made in Chelsea driver and race three laps of a blocky PFI, right in your browser. →
          </p>
        </div>
      </Link>
    </section>
  );
}
