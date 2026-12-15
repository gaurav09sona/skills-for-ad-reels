import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import Projects from "@/components/Projects";
import Skills from "@/components/Skills";
import Contact from "@/components/Contact";
import Footer from "@/components/Footer";
import Work from "@/components/Work";
import Certificates from "@/components/Certificates";
// import "./globals.css";

export default function Home() {
  return (
    <>
      <Navbar />
      <Hero />
      <Projects />
      <Work />
      <Skills />
      <Certificates />
      <Contact />
      <Footer />
    </>
  );
}
