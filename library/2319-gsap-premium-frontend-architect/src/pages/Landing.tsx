import { useEffect, useState } from "react";
import { ScrollTrigger } from "../lib/gsap";
import { Preloader } from "../components/Preloader";
import { Navbar } from "../components/Navbar";
import { Hero } from "../components/Hero";
import { LogoStrip } from "../components/LogoStrip";
import { HowItWorks } from "../components/HowItWorks";
import { TextMarquee } from "../components/TextMarquee";
import { EconomyCalculator } from "../components/EconomyCalculator";
import { ScrollProgress } from "../components/ScrollProgress";
import { Features } from "../components/Features";
import { Metrics } from "../components/Metrics";
import { Testimonials } from "../components/Testimonials";
import { Pricing } from "../components/Pricing";
import { Comparison } from "../components/Comparison";
import { Faq } from "../components/Faq";
import { Footer } from "../components/Footer";
import { Cursor } from "../components/Cursor";
import { BackToTop } from "../components/BackToTop";

export function Landing() {
  const [ready, setReady] = useState(false);

  // Recalcula triggers após o carregamento das fontes
  // (references/gsap-best-practices.md → dynamic content)
  useEffect(() => {
    void document.fonts.ready.then(() => {
      ScrollTrigger.refresh();
    });
  }, []);

  return (
    <>
      <a href="#conteudo" className="skip-link">
        Pular para o conteúdo
      </a>
      <Preloader onComplete={() => setReady(true)} />
      <Navbar />
      <ScrollProgress />
      <main id="conteudo">
        <Hero ready={ready} />
        <LogoStrip />
        <HowItWorks />
        <Features />
        <TextMarquee />
        <Metrics />
        <EconomyCalculator />
        <Testimonials />
        <Pricing />
        <Comparison />
        <Faq />
      </main>
      <Footer />
      <BackToTop />
      <Cursor />
    </>
  );
}
