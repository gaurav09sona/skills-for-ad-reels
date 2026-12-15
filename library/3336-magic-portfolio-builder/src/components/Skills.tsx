"use client";

import React, { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import {
    SiTypescript,
    SiJavascript,
    SiCplusplus,
    SiReact,
    SiNodedotjs,
    SiTailwindcss,
    SiDocker,
    SiNginx,
    SiGit,
    SiSqlite,
    SiLinux,
    SiHtml5,
    SiCss3,
    SiFigma,
    SiFastify,
} from "react-icons/si";
import { HiTerminal, HiGlobeAlt } from "react-icons/hi";
import { useTheme } from "@/components/ThemeProvider";

gsap.registerPlugin(ScrollTrigger);

interface Skill {
    name: string;
    icon: React.ReactNode;
    color: string;
}

interface SkillCategory {
    title: string;
    skills: Skill[];
}

const skillCategories: SkillCategory[] = [
    {
        title: "Languages",
        skills: [
            { name: "TypeScript", icon: <SiTypescript />, color: "#3178C6" },
            { name: "JavaScript", icon: <SiJavascript />, color: "#F7DF1E" },
            { name: "C/C++", icon: <SiCplusplus />, color: "#00599C" },
            { name: "HTML5", icon: <SiHtml5 />, color: "#E34F26" },
            { name: "CSS3", icon: <SiCss3 />, color: "#1572B6" },
            { name: "Shell", icon: <HiTerminal />, color: "#4EAA25" },
        ],
    },
    {
        title: "Frameworks",
        skills: [
            { name: "React", icon: <SiReact />, color: "#61DAFB" },
            { name: "Fastify", icon: <SiFastify />, color: "#000000" },
            { name: "Node.js", icon: <SiNodedotjs />, color: "#339933" },
            { name: "REST API", icon: <HiGlobeAlt />, color: "#00A3E0" },
            { name: "Tailwind CSS", icon: <SiTailwindcss />, color: "#06B6D4" },
        ],
    },
    {
        title: "DevOps & Databases",
        skills: [
            { name: "Docker", icon: <SiDocker />, color: "#2496ED" },
            { name: "NGINX", icon: <SiNginx />, color: "#009639" },
            { name: "SQLite", icon: <SiSqlite />, color: "#336791" },
            { name: "Linux", icon: <SiLinux />, color: "#FCC624" },
        ],
    },
    {
        title: "Tools",
        skills: [
            { name: "Git", icon: <SiGit />, color: "#F05032" },
            { name: "Figma", icon: <SiFigma />, color: "#F24E1E" },
        ],
    },
];

function SkillCard({
    skill,
    index,
    catIndex,
}: {
    skill: Skill;
    index: number;
    catIndex: number;
}) {
    const cardRef = useRef<HTMLDivElement>(null);
    const { theme } = useTheme();
    const isDark = theme === "dark";

    useEffect(() => {
        const el = cardRef.current;
        if (!el) return;

        gsap.fromTo(
            el,
            { y: 30, opacity: 0, scale: 0.9 },
            {
                y: 0,
                opacity: 1,
                scale: 1,
                duration: 0.5,
                delay: catIndex * 0.15 + index * 0.05,
                scrollTrigger: {
                    trigger: el,
                    start: "top 90%",
                    toggleActions: "play none none none",
                },
            }
        );
    }, [index, catIndex]);

    // Build a subtle transparent background from the hex color (append alpha). If the color is provided as rgb(...) this will fallback to css directly.
    const shadowColor = skill.color.startsWith("#") ? `${skill.color}33` : `${skill.color}33`;

    // Clone icon and set color to white for contrast inside circle
    let iconNode: React.ReactNode = skill.icon;
    if (React.isValidElement(skill.icon)) {
        try {
            iconNode = React.cloneElement(skill.icon as any, { size: 32, color: "#fff" } as any);
        } catch (e) {
            iconNode = skill.icon;
        }
    }

    // Use the real tech icon colored in its brand color (no circle background)
    let iconColored: React.ReactNode = skill.icon;
    if (React.isValidElement(skill.icon)) {
        try {
            iconColored = React.cloneElement(skill.icon as any, { size: 48, color: skill.color } as any);
        } catch (e) {
            iconColored = skill.icon;
        }
    }

    return (
        <div
            ref={cardRef}
            className={`group flex flex-col items-center gap-2 transition-transform duration-300 cursor-default p-2 rounded-lg ${isDark ? "hover:-translate-y-0.5" : "hover:-translate-y-0.5"}`}
            style={{ minWidth: 128 }}
        >
            <div className="flex items-center justify-center" style={{ minHeight: 56 }}>
                {iconColored}
            </div>

            <div className="text-center">
                <span className={`block text-sm font-medium ${isDark ? "text-zinc-100" : "text-zinc-900"}`}>{skill.name}</span>
            </div>
        </div>
    );
}

export default function Skills() {
    const sectionRef = useRef<HTMLElement>(null);
    const { theme } = useTheme();
    const isDark = theme === "dark";

    // Flatten all skills into a single list for the carousel
    const allSkills: Skill[] = skillCategories.flatMap((c) => c.skills);
    // trackRef points to the inner duplicated track we translate with CSS transform
    const trackRef = useRef<HTMLDivElement | null>(null);

    // Seamless autoplay using requestAnimationFrame and CSS transform for smooth GPU-accelerated motion.
    // We render the track twice ([...allSkills, ...allSkills]) and translate the track left.
    // When offset >= halfWidth we subtract halfWidth to loop seamlessly.
    useEffect(() => {
        const track = trackRef.current;
        if (!track) return;

        let rafId = 0;
        let last = performance.now();
        const speed = 100; // pixels per second (much faster)
        let offset = 0;

        // compute half width once after layout
        const halfWidth = track.scrollWidth / 2;

        function step(now: number) {
            const currentTrack = trackRef.current;
            if (!currentTrack) return;
            const dt = (now - last) / 1000;
            last = now;

            if (document.visibilityState === "visible") {
                offset += speed * dt;
                if (offset >= halfWidth) {
                    offset -= halfWidth;
                }
                // use transform for smooth GPU-accelerated animation
                currentTrack.style.transform = `translate3d(${-offset}px,0,0)`;
            }

            rafId = requestAnimationFrame(step);
        }

        rafId = requestAnimationFrame(step);

        return () => cancelAnimationFrame(rafId);
    }, []);

    useEffect(() => {
        const el = sectionRef.current;
        if (!el) return;

        gsap.fromTo(
            el.querySelector(".section-heading"),
            { y: 30, opacity: 0 },
            {
                y: 0,
                opacity: 1,
                duration: 0.6,
                scrollTrigger: {
                    trigger: el,
                    start: "top 80%",
                    toggleActions: "play none none none",
                },
            }
        );
    }, []);

    return (
        <section ref={sectionRef} id="skills" className="py-24 px-4 sm:px-6 flex flex-col items-center justify-center overflow-hidden">
            <div className="max-w-7xl w-full mx-auto">
                <div className="text-center mb-16">
                    <h2 className="section-heading text-[#CEC2CE] mb-4">Skills & Technologies</h2>
                    <p className="max-w-2xl mx-auto text-zinc-500 text-lg">
                        The tools and technologies I use to bring ideas to life.
                    </p>
                </div>

                <div className="relative group">
                    {/* Fades for smooth edges */}
                    <div className="absolute left-0 top-0 bottom-0 w-20 sm:w-40 z-10 bg-gradient-to-r from-transparent to-transparent pointer-events-none"
                        style={{ background: isDark ? 'linear-gradient(to right, #09090b, transparent)' : 'linear-gradient(to right, #fff, transparent)' }} />
                    <div className="absolute right-0 top-0 bottom-0 w-20 sm:w-40 z-10 bg-gradient-to-l from-transparent to-transparent pointer-events-none"
                        style={{ background: isDark ? 'linear-gradient(to left, #09090b, transparent)' : 'linear-gradient(to left, #fff, transparent)' }} />

                    <div className="overflow-hidden">
                        <div
                            ref={trackRef}
                            className="flex gap-4 sm:gap-8 py-10"
                            style={{ willChange: "transform", display: "flex" }}
                        >
                            {[...allSkills, ...allSkills].map((skill, i) => (
                                <div key={`${skill.name}-${i}`} className="flex-shrink-0">
                                    <SkillCard skill={skill} index={i} catIndex={0} />
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </section>
    );
}
