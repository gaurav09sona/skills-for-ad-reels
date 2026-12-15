"use client";

import { useEffect, useRef } from "react";
import { useTheme } from "@/components/ThemeProvider";
import {
    SiReact,
    SiC,
    SiCplusplus,
    SiJavascript,
    SiTypescript,
    SiNodedotjs,
    SiLinux,
    SiDocker,
    SiSqlite,
    SiGnubash,
    SiHtml5,
    SiCss3,
    SiTailwindcss,
    SiFastify,
    SiSocketdotio,
} from "react-icons/si";

const skills = [
    { icon: SiReact, color: "#61DAFB", name: "React" },
    { icon: SiC, color: "#A8B9CC", name: "C" },
    { icon: SiCplusplus, color: "#00599C", name: "C++" },
    { icon: SiJavascript, color: "#F7DF1E", name: "JavaScript" },
    { icon: SiTypescript, color: "#3178C6", name: "TypeScript" },
    { icon: SiNodedotjs, color: "#339933", name: "Node.js" },
    { icon: SiLinux, color: "#FCC624", name: "Linux" },
    { icon: SiDocker, color: "#2496ED", name: "Docker" },
    { icon: SiSqlite, color: "#003B57", name: "SQLite" },
    { icon: SiGnubash, color: "#4EAA25", name: "Shell" },
    { icon: SiHtml5, color: "#E34F26", name: "HTML" },
    { icon: SiCss3, color: "#1572B6", name: "CSS" },
    { icon: SiTailwindcss, color: "#06B6D4", name: "Tailwind" },
    { icon: SiFastify, color: "#FFFFFF", name: "Fastify" },
    { icon: SiSocketdotio, color: "#010101", name: "Socket.io" },
];

// Split into two orbits
const outerOrbit = skills.slice(0, 8);
const innerOrbit = skills.slice(8);

export default function TechOrbit() {
    const containerRef = useRef<HTMLDivElement>(null);
    const { theme } = useTheme();

    useEffect(() => {
        // Add a subtle mouse parallax effect to the shape
        const container = containerRef.current;
        if (!container) return;

        const handleMouseMove = (e: MouseEvent) => {
            const rect = container.getBoundingClientRect();
            const cx = rect.left + rect.width / 2;
            const cy = rect.top + rect.height / 2;
            const dx = (e.clientX - cx) / rect.width;
            const dy = (e.clientY - cy) / rect.height;
            const shape = container.querySelector(".center-shape") as HTMLElement;
            if (shape) {
                shape.style.transform = `translate(${dx * 8}px, ${dy * 8}px)`;
            }
        };

        window.addEventListener("mousemove", handleMouseMove);
        return () => window.removeEventListener("mousemove", handleMouseMove);
    }, []);

    const isDark = theme === "dark";
    const iconBg = isDark ? "rgba(24, 24, 27, 0.9)" : "rgba(255, 255, 255, 0.9)";
    const shapeBg = isDark ? "linear-gradient(135deg, #111113, #1c1c1f)" : "linear-gradient(135deg, #e8e8ec, #f0f0f3)";
    const shapeBorder = isDark ? "1px solid rgba(206, 194, 206, 0.25)" : "1px solid rgba(0, 0, 0, 0.1)";
    const shapeShadow = isDark
        ? "0 0 30px rgba(206, 194, 206, 0.15), inset 0 0 20px rgba(206, 194, 206, 0.05)"
        : "0 4px 20px rgba(0, 0, 0, 0.08), inset 0 0 20px rgba(255, 255, 255, 0.5)";

    // Adjust Fastify/Socket.io colors for light mode
    const getIconColor = (skill: typeof skills[0]) => {
        if (!isDark) {
            if (skill.name === "Fastify") return "#333";
            if (skill.name === "Socket.io") return "#333";
        }
        return skill.color;
    };

    return (
        <div
            ref={containerRef}
            className="relative w-[420px] h-[420px] sm:w-[480px] sm:h-[480px] lg:w-[540px] lg:h-[540px] flex-shrink-0"
        >
            {/* Center animated shape */}
            <div className="center-shape absolute inset-0 flex items-center justify-center transition-transform duration-200 ease-out">
                <div className="relative w-32 h-32">
                    {/* Rotating gradient ring */}
                    <div
                        className="absolute -inset-4 rounded-2xl opacity-60"
                        style={{
                            background: "conic-gradient(from 0deg, #CEC2CE, #6b6b6b, #9ca3af, #CEC2CE)",
                            animation: "spinBorder 6s linear infinite",
                            filter: "blur(8px)",
                        }}
                    />
                    {/* Inner shape */}
                    <div
                        className="relative w-full h-full rounded-2xl flex flex-col items-center justify-center gap-1 transition-colors duration-400"
                        style={{
                            background: shapeBg,
                            border: shapeBorder,
                            boxShadow: shapeShadow,
                        }}
                    >
                        <span className={`text-[9px] tracking-[0.2em] uppercase font-medium ${isDark ? "text-zinc-500" : "text-zinc-400"}`}>
                            {'>'} _
                        </span>
                        <span
                            className="text-[13px] font-semibold tracking-wide"
                            style={{
                                fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                                background: isDark
                                    ? "linear-gradient(135deg, #CEC2CE, #fff, #CEC2CE)"
                                    : "linear-gradient(135deg, #3f3f46, #18181b, #3f3f46)",
                                WebkitBackgroundClip: "text",
                                WebkitTextFillColor: "transparent",
                                backgroundSize: "200% 200%",
                                animation: "magic-gradient 4s ease infinite",
                            }}
                        >
                            Hello
                        </span>
                        <span
                            className="text-[13px] font-semibold tracking-wide"
                            style={{
                                fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                                background: isDark
                                    ? "linear-gradient(135deg, #9ca3af, #d4d4d8, #9ca3af)"
                                    : "linear-gradient(135deg, #52525b, #71717a, #52525b)",
                                WebkitBackgroundClip: "text",
                                WebkitTextFillColor: "transparent",
                                backgroundSize: "200% 200%",
                                animation: "magic-gradient 4s ease infinite 0.5s",
                            }}
                        >
                            World!<span className={`inline-block w-[2px] h-[13px] ml-[2px] align-middle ${isDark ? "bg-zinc-400" : "bg-zinc-500"}`} style={{ animation: "blink 1s step-end infinite" }} />
                        </span>
                    </div>
                </div>
            </div>

            {/* Orbit ring visuals */}
            <div
                className={`absolute inset-[75px] rounded-full border pointer-events-none ${isDark ? "border-zinc-700/30" : "border-zinc-300/40"}`}
                style={{ animation: "pulse-glow 4s ease-in-out infinite" }}
            />
            <div className={`absolute inset-[25px] rounded-full border pointer-events-none ${isDark ? "border-zinc-800/20" : "border-zinc-300/20"}`} />

            {/* Outer orbit icons */}
            <div
                className="absolute inset-0"
                style={{ animation: "orbitSpin 35s linear infinite" }}
            >
                {outerOrbit.map((skill, i) => {
                    const angle = (i / outerOrbit.length) * 360;
                    const Icon = skill.icon;
                    const color = getIconColor(skill);
                    return (
                        <div
                            key={skill.name}
                            className="absolute left-1/2 top-1/2 group"
                            style={{
                                transform: `rotate(${angle}deg) translateY(-220px)`,
                                marginLeft: "-20px",
                                marginTop: "-20px",
                            }}
                        >
                            <div
                                className="w-10 h-10 rounded-xl flex items-center justify-center transition-all duration-300 hover:scale-125"
                                style={{
                                    background: iconBg,
                                    border: `1px solid ${color}33`,
                                    boxShadow: `0 0 12px ${color}22`,
                                    transform: `rotate(-${angle}deg)`,
                                    animation: `orbitCounterSpin 35s linear infinite`,
                                }}
                            >
                                <Icon size={20} color={color} />
                            </div>
                            {/* Tooltip */}
                            <div
                                className={`absolute -bottom-7 left-1/2 -translate-x-1/2 text-[10px] font-medium opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none ${isDark ? "text-zinc-400" : "text-zinc-500"}`}
                                style={{ transform: `rotate(-${angle}deg) translateX(-50%)`, transformOrigin: "top center" }}
                            >
                                {skill.name}
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Inner orbit icons */}
            <div
                className="absolute inset-0"
                style={{ animation: "orbitSpin 25s linear infinite reverse" }}
            >
                {innerOrbit.map((skill, i) => {
                    const angle = (i / innerOrbit.length) * 360;
                    const Icon = skill.icon;
                    const color = getIconColor(skill);
                    return (
                        <div
                            key={skill.name}
                            className="absolute left-1/2 top-1/2 group"
                            style={{
                                transform: `rotate(${angle}deg) translateY(-145px)`,
                                marginLeft: "-18px",
                                marginTop: "-18px",
                            }}
                        >
                            <div
                                className="w-9 h-9 rounded-lg flex items-center justify-center transition-all duration-300 hover:scale-125"
                                style={{
                                    background: iconBg,
                                    border: `1px solid ${color}33`,
                                    boxShadow: `0 0 10px ${color}22`,
                                    animation: `orbitCounterSpin 25s linear infinite reverse`,
                                }}
                            >
                                <Icon size={18} color={color} />
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
