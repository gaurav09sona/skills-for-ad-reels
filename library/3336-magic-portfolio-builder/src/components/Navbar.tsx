"use client";

import { useState, useEffect } from "react";
import Image from "next/image";
import { HiMenuAlt3, HiX } from "react-icons/hi";
import { LuHouse, LuFolderKanban, LuSparkles, LuMail, LuBriefcase, LuAward } from "react-icons/lu";
import ThemeToggle from "@/components/ThemeToggle";
import { useTheme } from "@/components/ThemeProvider";

const navLinks = [
    { name: "Home", href: "#home", icon: LuHouse, color: "#CEC2CE" },
    { name: "Projects", href: "#projects", icon: LuFolderKanban, color: "#CEC2CE" },
    { name: "Work", href: "#work", icon: LuBriefcase, color: "#CEC2CE" },
    { name: "Skills", href: "#skills", icon: LuSparkles, color: "#CEC2CE" },
    { name: "Certificates", href: "#certificates", icon: LuAward, color: "#CEC2CE" },
    { name: "Contact", href: "#contact", icon: LuMail, color: "#CEC2CE" },
];

export default function Navbar() {
    const [isScrolled, setIsScrolled] = useState(false);
    const [isMobileOpen, setIsMobileOpen] = useState(false);
    const [activeSection, setActiveSection] = useState("home");
    const { theme } = useTheme();

    useEffect(() => {
        const handleScroll = () => {
            setIsScrolled(window.scrollY > 50);
            const sections = navLinks.map((l) => l.href.replace("#", ""));
            for (const section of [...sections].reverse()) {
                const el = document.getElementById(section);
                if (el) {
                    const rect = el.getBoundingClientRect();
                    if (rect.top <= 150) {
                        setActiveSection(section);
                        break;
                    }
                }
            }
        };
        window.addEventListener("scroll", handleScroll);
        return () => window.removeEventListener("scroll", handleScroll);
    }, []);

    const isDark = theme === "dark";

    return (
        <>
            {/* Top bar: Logo — Nav Pill — Resume + Theme Toggle, spread across the top */}
            <div
                className={`fixed top-0 left-4 right-4 md:left-24 lg:left-32 md:right-24 lg:right-32 z-50 flex items-center justify-between px-4 md:px-8 transition-all duration-500 ${isScrolled ? "py-2 md:py-3" : "py-4 md:py-5"
                    }`}
            >
                {/* LEFT: Logo */}
                <a href="#home" className="relative flex-shrink-0 transition-transform duration-300 hover:scale-105" aria-label="Home">
                    <div className="relative w-24 h-24 sm:w-20 sm:h-20 md:w-28 md:h-28 lg:w-36 lg:h-36">
                        <Image
                            src="/logo.png"
                            alt="Logo"
                            fill
                            className="object-contain"
                            priority
                        />
                    </div>
                </a>

                {/* CENTER: Glass pill with icon nav links */}
                <div
                    className="hidden md:flex items-center gap-12 px-4 py-2.5 rounded-full transition-all duration-400"
                    style={{
                        background: isDark ? "rgba(15, 15, 20, 0.55)" : "rgba(255, 255, 255, 0.6)",
                        backdropFilter: "blur(24px) saturate(1.2)",
                        WebkitBackdropFilter: "blur(24px) saturate(1.2)",
                        border: isDark ? "1px solid rgba(255,255,255,0.08)" : "1px solid rgba(0,0,0,0.08)",
                        boxShadow: isDark
                            ? "0 8px 32px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.06)"
                            : "0 8px 32px rgba(0,0,0,0.08), inset 0 1px 0 rgba(255,255,255,0.5)",
                    }}
                >
                    {navLinks.map((link) => {
                        const isActive = activeSection === link.href.replace("#", "");
                        const Icon = link.icon;
                        return (
                            <a
                                key={link.name}
                                href={link.href}
                                className={`group/link relative flex items-center justify-center rounded-full transition-all duration-300 ease-out
                                            w-12 h-12 hover:w-32 hover:gap-3
                                            ${isActive
                                        ? isDark
                                            ? "text-white bg-white/[0.1] hover:text-[#CEC2CE] shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_0_12px_rgba(200,200,200,0.08)]"
                                            : "text-zinc-900 bg-black/[0.08] hover:text-[#6b5b6b]"
                                        : isDark
                                            ? "text-zinc-400 hover:text-[#CEC2CE] hover:bg-white/[0.05]"
                                            : "text-zinc-500 hover:text-zinc-800 hover:bg-black/[0.05]"
                                    }`}
                            >
                                <Icon className="w-5 h-5 flex-shrink-0 transition-transform duration-300 group-hover/link:scale-110" />
                                <span className="max-w-0 overflow-hidden opacity-0 group-hover/link:max-w-[100px] group-hover/link:opacity-100 group-hover/link:ml-2.5 transition-all duration-300 ease-out whitespace-nowrap text-sm font-medium tracking-wide">
                                    {link.name}
                                </span>
                            </a>
                        );
                    })}
                </div>

                {/* RIGHT: Theme Toggle + Resume button */}
                <div className="hidden md:flex items-center gap-3">
                    <ThemeToggle />
                    <a
                        href="/resume.pdf"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center justify-center gap-2 w-44 h-12 px-8 py-4 rounded-full text-sm font-semibold transition-all duration-300"
                        style={{
                            color: isDark ? "white" : "#1a1a2e",
                            background: isDark
                                ? "linear-gradient(135deg, rgba(161,161,170,0.25), rgba(113,113,122,0.15))"
                                : "linear-gradient(135deg, rgba(0,0,0,0.08), rgba(0,0,0,0.04))",
                            border: isDark ? "1px solid rgba(255,255,255,0.1)" : "1px solid rgba(0,0,0,0.1)",
                        }}
                    >
                        Get My Resume
                    </a>
                </div>

                {/* Mobile Toggle */}
                <button
                    className={`md:hidden text-xl p-2 rounded-full transition-colors ${isDark ? "text-zinc-300 hover:bg-white/[0.05]" : "text-zinc-600 hover:bg-black/[0.05]"}`}
                    onClick={() => setIsMobileOpen(!isMobileOpen)}
                    aria-label="Toggle menu"
                >
                    {isMobileOpen ? <HiX /> : <HiMenuAlt3 />}
                </button>
            </div>

            {/* Mobile Menu */}
            <div
                className={`md:hidden fixed inset-0 z-40 flex flex-col items-center justify-center gap-8 transition-all duration-500 ${isMobileOpen ? "opacity-100 pointer-events-auto" : "opacity-0 pointer-events-none"
                    }`}
                style={{
                    background: isDark ? "rgba(0, 0, 0, 0.95)" : "rgba(255, 255, 255, 0.97)",
                    backdropFilter: "blur(24px)",
                }}
            >
                <div className="absolute top-8 right-8">
                    <ThemeToggle />
                </div>
                {navLinks.map((link) => (
                    <a
                        key={link.name}
                        href={link.href}
                        onClick={() => setIsMobileOpen(false)}
                        className={`text-2xl font-semibold transition-colors flex items-center gap-4 ${isDark ? "text-zinc-300 hover:text-[#CEC2CE]" : "text-zinc-700 hover:text-zinc-900"}`}
                        style={{ fontFamily: "var(--font-heading)" }}
                    >
                        <link.icon className="w-6 h-6" />
                        {link.name}
                    </a>
                ))}
                <a
                    href="/resume.pdf"
                    target="_blank"
                    rel="noopener noreferrer"
                    onClick={() => setIsMobileOpen(false)}
                    className="magic-btn mt-4 px-8"
                >
                    <span>Get My Resume</span>
                </a>
            </div>
        </>
    );
}
