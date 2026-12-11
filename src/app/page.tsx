import Navigation from "@/components/navigation";
import HeroFilm from "@/components/hero-film";
import About from "@/components/about";
import FilmSection from "@/components/film-section";
import SectionBody from "@/components/section-body";
import PlayBanner from "@/components/play-banner";
import Footer from "@/components/footer";
import { contentSections } from "@/data/content";
import type { FilmId } from "@/data/films";

export default function Home() {
  return (
    <>
      <Navigation />
      <main>
        <HeroFilm />
        <About />
        {contentSections.map((section) => (
          <div key={section.id}>
            {section.id === "contact" && <PlayBanner />}
            <FilmSection
              id={section.id}
              number={section.number}
              title={section.title}
              film={"film" in section ? (section.film as FilmId) : undefined}
            >
              <SectionBody section={section} />
            </FilmSection>
          </div>
        ))}
      </main>
      <Footer />
    </>
  );
}
