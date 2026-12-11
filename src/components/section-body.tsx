"use client";

import Image from "next/image";
import type { IconType } from "react-icons";
import { SiApple, SiAudible, SiFacebook, SiInstagram, SiLinkedin, SiSpotify, SiTiktok, SiYoutube } from "react-icons/si";
import type { ContentSection } from "@/data/content";
import NewsFeed from "./news-feed";

const ICONS: Record<string, IconType> = {
  Instagram: SiInstagram,
  LinkedIn: SiLinkedin,
  TikTok: SiTiktok,
  Facebook: SiFacebook,
  Youtube: SiYoutube,
  Apple: SiApple,
  Spotify: SiSpotify,
  Audible: SiAudible,
};

function IconLinks({ links }: { links: { platform: string; url: string }[] }) {
  return (
    <div className="flex items-center gap-5 pt-2">
      {links.map(({ platform, url }) => {
        const Icon = ICONS[platform];
        return Icon ? (
          <a
            key={platform}
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={platform}
            className="text-white transition-colors hover:text-[var(--flame)]"
          >
            <Icon className="h-6 w-6" />
          </a>
        ) : null;
      })}
    </div>
  );
}

function Logo({ src, alt, href, width = 160 }: { src: string; alt: string; href?: string; width?: number }) {
  const img = (
    <Image src={src} alt={alt} width={width * 2} height={width * 2} className="h-auto object-contain" style={{ width }} />
  );
  return href ? (
    <a href={href} target="_blank" rel="noopener noreferrer" className="inline-block transition-opacity hover:opacity-80">
      {img}
    </a>
  ) : (
    img
  );
}

const body = "text-base leading-relaxed text-white/75 md:text-lg";

export default function SectionBody({ section }: { section: ContentSection }) {
  return (
    <>
      {section.logo && <Logo src={section.logo} alt={section.title} href={section.link} />}

      {section.role && <p className="text-sm font-medium uppercase tracking-[0.2em] text-[var(--flame)]">{section.role}</p>}

      {section.description && <p className={body}>{section.description}</p>}

      {section.link && section.linkText && (
        <a
          href={section.link}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 border border-white/40 px-5 py-3 text-sm font-medium uppercase tracking-[0.15em] transition-colors hover:border-[var(--flame)] hover:bg-[var(--flame)]"
        >
          {section.linkText} →
        </a>
      )}

      {section.podcastLinks && <IconLinks links={section.podcastLinks} />}

      {section.shows && (
        <ul className="space-y-6">
          {section.shows.map((show) => (
            <li key={show.name} className="border-l-2 border-white/20 pl-5 transition-colors hover:border-[var(--flame)]">
              <div className="flex flex-wrap items-baseline gap-x-3">
                <h3 className="text-xl font-semibold" style={{ fontFamily: "var(--font-inter)" }}>
                  {show.link ? (
                    <a href={show.link} target="_blank" rel="noopener noreferrer" className="hover:text-[var(--flame)]">
                      {show.name}
                    </a>
                  ) : (
                    show.name
                  )}
                </h3>
                {show.network && <span className="text-sm uppercase tracking-[0.2em] text-white/50">{show.network}</span>}
              </div>
              {show.description && <p className={`${body} mt-2`}>{show.description}</p>}
            </li>
          ))}
        </ul>
      )}

      {section.ambassadorships && (
        <ul className="space-y-6">
          {section.ambassadorships.map((charity) => (
            <li key={charity.organization} className="border-l-2 border-white/20 pl-5 transition-colors hover:border-[var(--flame)]">
              <h3 className="text-xl font-semibold" style={{ fontFamily: "var(--font-inter)" }}>
                <a href={charity.link} target="_blank" rel="noopener noreferrer" className="hover:text-[var(--flame)]">
                  {charity.organization}
                  {charity.division && ` · ${charity.division}`}
                </a>
              </h3>
              {charity.description && <p className={`${body} mt-2`}>{charity.description}</p>}
            </li>
          ))}
        </ul>
      )}

      {section.newsFeed && <NewsFeed />}

      {section.email && (
        <a
          href={`mailto:${section.email}`}
          className="font-serif-display block text-3xl italic underline decoration-white/30 underline-offset-8 transition-colors hover:text-[var(--flame)] md:text-5xl"
        >
          {section.email}
        </a>
      )}

      {section.socialLinks && <IconLinks links={section.socialLinks} />}
    </>
  );
}
