"use client";

import React, { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useTheme } from "@/components/ThemeProvider";
import { LuBriefcase } from "react-icons/lu";

gsap.registerPlugin(ScrollTrigger);

type Experience = {
    company: string;
    role: string;
    when: string;
    location?: string;
    details?: string[];
    accentColor?: string;
    gradient?: string;
};

const experiences: Experience[] = [
    {
        company: "Moddakir",
        role: "Social Media Designer & Virtual Assistante",
        when: "September 2025 - Present",
        location: "Remote",
        details: [
            "Created visual campaigns, templates and motion assets.",
            "Managed inboxes, scheduling and client communications.",
        ],
        accentColor: "#a78bfa",
        gradient: "linear-gradient(135deg,#a78bfa22,#f472b622)",
    },
    {
        company: "MiChess Club",
        role: "Lead Designer & Product Owner",
        when: "December 2025 - Present",
        location: "Remote",
        details: [
            "Led design for the product roadmap and feature prioritization.",
            "Coordinated cross-functional teams and shipped releases.",
        ],
        accentColor: "#06b6d4",
        gradient: "linear-gradient(135deg,#06b6d422,#3b82f622)",
    },
    {
        company: "Freelance project",
        role: "UI/UX Designer",
        when: "October 2025 - December 2025",
        location: "Remote",
        details: [
            "Designed UI for SoloSpin website including responsive layouts.",
            "Delivered high-fidelity prototypes.",
        ],
        // warm magenta accent for SoloSpin
        accentColor: "#fb7185",
        gradient: "linear-gradient(135deg,#fb718522,#f9731622)",
    },
];

export default function Work() {
    const { theme } = useTheme();
    const isDark = theme === "dark";
    const containerRef = useRef<HTMLElement | null>(null);

    useEffect(() => {
        const root = containerRef.current;
        if (!root) return;

        const items = root.querySelectorAll(".timeline-item");
        const center = root.querySelector(".center-line");

        gsap.fromTo(
            items,
            { y: 40, opacity: 0, scale: 0.98 },
            {
                y: 0,
                opacity: 1,
                scale: 1,
                duration: 0.8,
                ease: "power3.out",
                stagger: 0.15,
                scrollTrigger: {
                    trigger: root,
                    start: "top 85%",
                },
            }
        );

        if (center) {
            gsap.fromTo(
                center,
                { scaleY: 0 },
                {
                    scaleY: 1,
                    transformOrigin: "top center",
                    ease: "power2.out",
                    duration: 1.2,
                    scrollTrigger: {
                        trigger: root,
                        start: "top 90%",
                    },
                }
            );
        }

        const connectors = root.querySelectorAll<HTMLDivElement>(".timeline-connector");

        const updateConnectors = () => {
            const centerRect = center!.getBoundingClientRect();
            const centerX = centerRect.left + centerRect.width / 2;
            const isMobile = window.innerWidth < 768;

            connectors.forEach((c, i) => {
                const item = c.closest('.timeline-item') as HTMLElement | null;
                let targetW = 0;
                if (item) {
                    const card = item.querySelector('.inline-block') as HTMLElement | null;
                    if (card) {
                        const cardRect = card.getBoundingClientRect();
                        if (isMobile) {
                            // On mobile, card is to the right of the line
                            targetW = Math.max(0, Math.round(cardRect.left - centerX));
                        } else {
                            const isLeft = item.classList.contains('md:justify-end');
                            if (isLeft) {
                                targetW = Math.max(0, Math.round(centerX - cardRect.right));
                            } else {
                                targetW = Math.max(0, Math.round(cardRect.left - centerX));
                            }
                        }
                    }
                }
                gsap.to(c, { width: targetW + 'px', opacity: 1, duration: 0.9, delay: 0.2 + i * 0.08, ease: 'power2.out' });
            });
        };

        if (center) {
            updateConnectors();
            window.addEventListener('resize', updateConnectors);
        }

        const dots = root.querySelectorAll(".timeline-dot");
        dots.forEach((d, i) => {
            gsap.fromTo(
                d,
                { scale: 0.8, opacity: 0.7 },
                { scale: 1.05, opacity: 1, duration: 1.6, repeat: -1, yoyo: true, delay: i * 0.15 }
            );
        });

        return () => {
            ScrollTrigger.getAll().forEach((t) => t.kill());
            window.removeEventListener('resize', updateConnectors);
        };
    }, []);

    return (
        <section ref={containerRef} id="work" className="py-24 px-6 my-10 relative overflow-hidden">
            <div className="max-w-6xl mx-auto">
                <h2 className="section-heading mb-6">Career Journey</h2>
                <p className="section-subtitle mb-8">A short timeline of roles and projects — the path I've traveled so far.</p>

                <div className="relative pt-10">
                    {/* Center line */}
                    <div className={`center-line absolute left-4 md:left-1/2 top-0 md:-translate-x-1/2 h-full w-[2px] rounded-full ${isDark ? "bg-zinc-800" : "bg-zinc-200"}`}></div>

                    <div className="space-y-16">
                        {experiences.map((exp, idx) => {
                            const side = idx % 2 === 0 ? "left" : "right";
                            const accent = (exp as any).accentColor || (isDark ? "#9ca3af" : "#a78bfa");
                            const grad = (exp as any).gradient || "linear-gradient(135deg,#ffffff08,#ffffff00)";
                            return (
                                <div key={exp.company} className={`timeline-item relative flex items-start justify-start ${side === "left" ? "md:justify-end" : "md:justify-start"}`}>
                                    <div className={`w-full md:w-1/2 pl-12 md:pl-0 ${side === "left" ? "md:pr-12 md:text-right" : "md:pl-12 md:text-left"}`}>
                                        <div className={`inline-block rounded-2xl p-6 transition-all duration-300 ${isDark ? "hover:bg-white/[0.04]" : "hover:bg-white/80"}`} style={{ background: isDark ? "rgba(255,255,255,0.02)" : "rgba(255,255,255,0.6)", boxShadow: isDark ? "0 4px 20px rgba(0,0,0,0.2)" : "0 4px 20px rgba(0,0,0,0.02)", border: isDark ? "1px solid rgba(255,255,255,0.05)" : "1px solid rgba(0,0,0,0.05)" }}>
                                            <div className={`inline-flex items-center gap-3 mb-3 ${isDark ? "text-zinc-100" : "text-zinc-900"}`}>
                                                <div style={{ color: accent }} className="w-8 h-8 flex items-center justify-center rounded-lg bg-current/10">
                                                    <LuBriefcase className="w-5 h-5" />
                                                </div>
                                                <h3 className="text-xl font-bold tracking-tight">{exp.role}</h3>
                                            </div>

                                            <div className={`space-y-4 ${isDark ? "text-zinc-400" : "text-zinc-600"}`}>
                                                <div className="flex flex-col sm:flex-row sm:items-center gap-1 sm:gap-2">
                                                    <span className={`font-semibold ${isDark ? "text-zinc-200" : "text-zinc-800"}`}>{exp.company}</span>
                                                    <span className="hidden sm:inline opacity-30">•</span>
                                                    <span className="text-sm opacity-80">{exp.when}</span>
                                                </div>

                                                <ul className="space-y-2 text-sm">
                                                    {exp.details?.map((d, i) => (
                                                        <li key={i} className="flex items-start gap-2">
                                                            <span className="mt-1.5 w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ backgroundColor: accent }} />
                                                            <span>{d}</span>
                                                        </li>
                                                    ))}
                                                </ul>
                                            </div>
                                            {/* subtle line */}
                                            <div className="mt-6 h-px w-full" style={{ background: `linear-gradient(90deg, ${accent}44, transparent)` }} />
                                        </div>
                                    </div>

                                    {/* Dot on the timeline */}
                                    <div className="absolute left-4 md:left-1/2 -translate-x-1/2 top-8 z-10">
                                        <div className="timeline-dot w-4 h-4 rounded-full border-4 shadow-xl" style={{
                                            background: isDark ? "#09090b" : "#fff",
                                            borderColor: accent,
                                            boxShadow: `0 0 15px ${accent}44`
                                        }} />
                                    </div>

                                    {/* Connector line */}
                                    <div className={`absolute top-10 hidden md:block ${side === "left" ? "right-1/2" : "left-1/2"} h-px bg-transparent overflow-hidden`}>
                                        <div className="timeline-connector h-px" style={{ background: `linear-gradient(${side === 'left' ? '270deg' : '90deg'}, ${accent}66, transparent)`, width: 0 }} />
                                    </div>
                                    <div className={`absolute top-10 md:hidden left-4 h-px bg-transparent overflow-hidden`}>
                                        <div className="timeline-connector h-px" style={{ background: `linear-gradient(90deg, ${accent}66, transparent)`, width: 0 }} />
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </div>
            </div>
        </section>
    );
}
