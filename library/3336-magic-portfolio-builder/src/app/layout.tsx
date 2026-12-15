import type { Metadata } from "next";
import { Inter, Cinzel } from "next/font/google";
import "./globals.css";
import MagicCursor from "@/components/MagicCursor";
import ParticleBackground from "@/components/ParticleBackground";
import { ThemeProvider } from "@/components/ThemeProvider";
import Loader from "@/components/Loader";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const cinzel = Cinzel({
  subsets: ["latin"],
  variable: "--font-cinzel",
  weight: ["400", "500", "600", "700", "800", "900"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "Fatima-Zahrae Bazaz | Software Engineer",
  description:
    "Portfolio of Fatima-Zahrae Bazaz — Software Engineer specializing in full-stack development, systems programming, and DevOps infrastructure.",
  keywords: [
    "Fatima-Zahrae Bazaz",
    "Software Engineer",
    "Full-Stack Developer",
    "Portfolio",
    "Next.js",
    "TypeScript",
    "C++",
    "Docker",
  ],
  openGraph: {
    title: "Fatima-Zahrae Bazaz | Software Engineer",
    description:
      "Software Engineer specializing in full-stack development, systems programming, and DevOps.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${cinzel.variable}`}>
      <body className="antialiased">
        {/* <Loader /> */}
        <ThemeProvider>
          <div className="aura-bg" />
          <ParticleBackground />
          <MagicCursor />
          <main className="relative z-10">{children}</main>
        </ThemeProvider>
      </body>
    </html>
  );
}

