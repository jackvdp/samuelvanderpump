"use client";

import { useEffect, useState } from "react";
import NavItem from "./nav-item";
import { SiFacebook, SiInstagram, SiLinkedin, SiTiktok, SiYoutube } from "react-icons/si";
import { contentSections } from "@/data/content";

const contact = contentSections.find((s) => s.id === "contact");

export default function Navigation() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const socialLinks = [
    { icon: SiInstagram, label: "Instagram" },
    { icon: SiLinkedin, label: "LinkedIn" },
    { icon: SiTiktok, label: "TikTok" },
    { icon: SiFacebook, label: "Facebook" },
    { icon: SiYoutube, label: "Youtube" },
  ].map((s) => ({ ...s, href: contact?.socialLinks?.find((l) => l.platform === s.label)?.url }));

  return (
    <nav
      className={`fixed inset-x-0 top-0 z-50 flex items-center justify-between px-8 py-4 transition-colors duration-500 md:px-16 ${
        scrolled ? "bg-black/40 backdrop-blur-md" : ""
      }`}
    >
      <NavItem onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>Samuel Vanderpump</NavItem>

      <div className="flex items-center gap-6">
        <NavItem href="/kart">Play</NavItem>
        <NavItem href={`mailto:${contact?.email}`}>Contact</NavItem>
        <div className="hidden items-center gap-4 md:flex">
          {socialLinks.map((social) => (
            <a
              key={social.label}
              href={social.href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-white transition-colors hover:text-[var(--flame)]"
              aria-label={social.label}
            >
              <social.icon className="h-5 w-5" />
            </a>
          ))}
        </div>
      </div>
    </nav>
  );
}
