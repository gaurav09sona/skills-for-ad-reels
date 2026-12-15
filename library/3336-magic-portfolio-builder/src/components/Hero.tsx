"use client";

import { useEffect, useRef } from "react";
import gsap from "gsap";
import { HiArrowDown } from "react-icons/hi";
import { FaGithub, FaLinkedin } from "react-icons/fa";
import TechOrbit from "@/components/TechOrbit";
import { useTheme } from "@/components/ThemeProvider";

export default function Hero() {
    const heroRef = useRef<HTMLElement>(null);
    const titleRef = useRef<HTMLHeadingElement>(null);
    const subtitleRef = useRef<HTMLParagraphElement>(null);
    const ctaRef = useRef<HTMLDivElement>(null);
    const socialRef = useRef<HTMLDivElement>(null);
    const decorRef = useRef<HTMLDivElement>(null);
    const { theme } = useTheme();

    useEffect(() => {
        const ctx = gsap.context(() => {
            const tl = gsap.timeline({ defaults: { ease: "power3.out" } });

            tl.fromTo(
                titleRef.current,
                { y: 80, opacity: 0, scale: 0.9 },
                { y: 0, opacity: 1, scale: 1, duration: 1.2 }
            )
                .fromTo(
                    subtitleRef.current,
                    { y: 40, opacity: 0 },
                    { y: 0, opacity: 1, duration: 0.8 },
                    "-=0.6"
                )
                .fromTo(
                    ctaRef.current,
                    { y: 30, opacity: 0 },
                    { y: 0, opacity: 1, duration: 0.6 },
                    "-=0.4"
                )
                .fromTo(
                    socialRef.current,
                    { y: 20, opacity: 0 },
                    { y: 0, opacity: 1, duration: 0.5 },
                    "-=0.3"
                )
                .fromTo(
                    decorRef.current,
                    { scale: 0, opacity: 0 },
                    { scale: 1, opacity: 1, duration: 1 },
                    "-=0.8"
                );

            // Floating animation for decorative orbs
            gsap.to(".hero-orb", {
                y: -20,
                duration: 3,
                ease: "sine.inOut",
                yoyo: true,
                repeat: -1,
                stagger: { each: 0.5 },
            });
        }, heroRef);

        return () => ctx.revert();
    }, []);

    const isDark = theme === "dark";

    return (
        <section
            ref={heroRef}
            id="home"
            className="relative min-h-screen flex items-center justify-center px-6 overflow-hidden"
        >
            {/* Decorative orbs */}
            <div ref={decorRef} className="absolute inset-0 pointer-events-none">
                <div className={`hero-orb absolute top-[15%] left-[10%] w-72 h-72 rounded-full blur-[100px] ${isDark ? "bg-zinc-500/5" : "bg-zinc-400/10"}`} />
                <div className={`hero-orb absolute bottom-[20%] right-[10%] w-96 h-96 rounded-full blur-[120px] ${isDark ? "bg-zinc-400/5" : "bg-zinc-300/10"}`} />
                <div className={`hero-orb absolute top-[40%] right-[25%] w-48 h-48 rounded-full blur-[80px] ${isDark ? "bg-zinc-600/5" : "bg-zinc-400/10"}`} />
            </div>

            {/* Content — two column: text left, picture right */}
            <div className="relative z-10 flex flex-col lg:flex-row items-center justify-center gap-12 lg:gap-20 max-w-7xl w-full">
                {/* Left: Text content */}
                <div className="text-center lg:text-left flex-1">
                    {/* Greeting Badge */}
                    <div className="inline-flex items-center justify-center gap-2 rounded-full glass-light">
                        <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
                        <span className={`text-sm font-medium tracking-wide ${isDark ? "text-zinc-400" : "text-zinc-600"}`}>
                            Available for opportunities
                        </span>
                    </div>

                    {/* Title */}
                    <h1
                        ref={titleRef}
                        className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-bold leading-tight mb-6"
                        style={{ fontFamily: "var(--font-heading)" }}
                    >
                        <span className={`block ${isDark ? "text-zinc-200" : "text-zinc-700"}`}>Hi there, I&apos;m</span>
                        <span className={`block bg-clip-text text-transparent mt-2 ${isDark ? "bg-gradient-to-r from-white via-zinc-300 to-zinc-400" : "bg-gradient-to-r from-zinc-900 via-zinc-700 to-zinc-500"}`}>
                            Fatima-Zahrae
                        </span>
                        <span className={`block bg-clip-text text-transparent ${isDark ? "bg-gradient-to-r from-zinc-300 via-zinc-100 to-zinc-400" : "bg-gradient-to-r from-zinc-700 via-zinc-800 to-zinc-500"}`}>
                            Bazaz
                        </span>
                    </h1>

                    {/* Subtitle */}
                    <p
                        ref={subtitleRef}
                        className={`text-lg sm:text-xl max-w-2xl mx-auto lg:mx-0 mb-10 leading-relaxed ${isDark ? "text-zinc-500" : "text-zinc-500"}`}
                    >
                        A <span className={`font-semibold ${isDark ? "text-zinc-200" : "text-zinc-800"}`}>Full-stack developer and UI/UX designer</span>{" "}
                        blending {" "}
                        <span className={isDark ? "text-zinc-300" : "text-zinc-700"}>scalable engineering</span> with{" "}
                        <span className={isDark ? "text-zinc-300" : "text-zinc-700"}>thoughtful user experience.</span>.
                    </p>

                    {/* CTA Buttons */}
                    <div ref={ctaRef} className="flex flex-col sm:flex-row items-center lg:items-start justify-center lg:justify-start gap-10">
                        <a href="#projects" className="magic-btn text-lg">
                            <span>View My Work</span>
                            <HiArrowDown className="relative z-10 animate-bounce" />
                        </a>
                        <a
                            href="#contact"
                            className={`px-10 py-[0.9rem] rounded-full flex items-center justify-center font-semibold transition-all duration-300 ${isDark
                                ? "border border-[#CEC2CE] text-[#CEC2CE] hover:bg-zinc-800 hover:text-zinc-300 hover:border-zinc-500"
                                : "border border-zinc-400 text-zinc-600 hover:bg-zinc-200 hover:text-zinc-800 hover:border-zinc-500"
                                }`}
                        >
                            Get In Touch
                        </a>
                    </div>

                    {/* Social Links */}
                    <div ref={socialRef} className="flex items-center justify-center lg:justify-start gap-6 mt-12">
                        <a
                            href="https://github.com/fateemaazaahraae"
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`transition-all duration-300 hover:scale-110 text-2xl ${isDark ? "text-zinc-300 hover:text-zinc-200" : "text-zinc-600 hover:text-zinc-800"}`}
                            aria-label="GitHub"
                        >
                            <FaGithub />
                        </a>
                        <a
                            href="https://www.linkedin.com/in/fatima-zahrae-bazaz/"
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`transition-all duration-300 hover:scale-110 text-2xl ${isDark ? "text-zinc-300 hover:text-blue-500" : "text-zinc-600 hover:text-blue-600"}`}
                            aria-label="LinkedIn"
                        >
                            <FaLinkedin />
                        </a>
                        {/* <a
                            href="https://wa.me/+212704756917"
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`transition-all duration-300 hover:scale-110 text-2xl ${isDark ? "text-zinc-300 hover:text-green-400" : "text-zinc-600 hover:text-green-600"}`}
                            aria-label="WhatsApp"
                        >
                            <FaWhatsapp />
                        </a> */}
                    </div>
                </div>

                {/* Right: Orbiting Tech Skills */}
                <div className="flex-shrink-0 hidden lg:flex items-center justify-center">
                    <TechOrbit />
                </div>
            </div>

            {/* Scroll Indicator */}
            <div className={`group absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2 ${isDark ? "text-zinc-700" : "text-zinc-400"}`}>
                <span className="text-xs tracking-widest uppercase group-hover:text-[#CEC2CE] transition-all duration-300">Scroll</span>
                <div className={`w-5 h-8 rounded-full flex items-start justify-center p-1 group-hover:border-[#CEC2CE] transition-all duration-300 ${isDark ? "border border-zinc-800" : "border border-zinc-300"}`}>
                    <div className={`w-1 h-2 rounded-full animate-bounce group-hover:bg-[#CEC2CE] transition-all duration-300 ${isDark ? "bg-zinc-400" : "bg-zinc-500"}`} />
                </div>
            </div>

        </section>
    );
}
