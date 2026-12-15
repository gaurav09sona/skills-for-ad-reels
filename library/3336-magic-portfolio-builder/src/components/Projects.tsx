"use client";

import React, { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { FaGithub } from "react-icons/fa";
import { HiArrowUpRight } from "react-icons/hi2";
import {
    SiTypescript,
    SiCplusplus,
    SiC,
    SiDocker,
    SiNginx,
    SiWordpress,
    SiMariadb,
    SiTailwindcss,
    SiSqlite,
    SiNodedotjs,
    SiFastify,
    SiReact,
    SiExpress,
    SiMongodb,
    SiJsonwebtokens,
    SiHtml5,
} from "react-icons/si";
import { HiGlobeAlt } from "react-icons/hi";
import { useTheme } from "@/components/ThemeProvider";
import { motion, AnimatePresence, useMotionValue, useSpring } from "framer-motion";

gsap.registerPlugin(ScrollTrigger);

interface ProjectData {
    number: string;
    title: string;
    hook: string;
    description: string;
    techStack: { name: string; icon: React.ReactNode }[];
    github?: string;
    gradient: string;
    accentColor: string;
    demoUrl?: string;
    pic?: string;
    comingSoon?: boolean;
}

const projects: ProjectData[] = [
    {
        number: "01",
        title: "ft_transcendence",
        hook: "Where strangers become rivals — all inside a browser.",
        description:
            "A full-stack multiplayer Pong platform with real-time WebSocket gameplay, OAuth authentication, ELO matchmaking, live chat, and friend systems. Built as a living room for competition.",
        techStack: [
            { name: "HTML5", icon: <SiHtml5 /> },
            { name: "Tailwind", icon: <SiTailwindcss /> },
            { name: "Node.js", icon: <SiNodedotjs /> },
            { name: "Fastify", icon: <SiFastify /> },
            { name: "SQLite", icon: <SiSqlite /> },
            { name: "TypeScript", icon: <SiTypescript /> },
            { name: "Docker", icon: <SiDocker /> },
            { name: "JWT & Authentication", icon: <SiJsonwebtokens /> },
        ],
        github: "https://github.com/fateemaazaahraae/ft_transcendence-42/",
        gradient: "from-violet-500/20 via-fuchsia-500/20 to-pink-500/20",
        accentColor: "#a78bfa",
        demoUrl: "/videos/transcendence.mp4",
    },
    {
        number: "02",
        title: "ft_irc",
        hook: "The protocol that taught machines to carry human conversation.",
        description:
            "A C++98 IRC server built from the socket layer up. Non-blocking I/O via poll(), hand-parsed RFC 2812 commands, multi-client concurrency, channel permissions, and operator controls — compatible with real IRC clients.",
        techStack: [
            { name: "C++98", icon: <SiCplusplus /> },
            { name: "Sockets", icon: <HiGlobeAlt /> },
        ],
        github: "https://github.com/fateemaazaahraae/ft_irc",
        gradient: "from-cyan-500/20 via-blue-500/20 to-indigo-500/20",
        accentColor: "#67e8f9",
        // demoUrl: "/videos/irc.mp4",
    },
    {
        number: "03",
        title: "Inception",
        hook: "Containers within containers — each one knowing its purpose.",
        description:
            "A production-grade containerized infrastructure with custom Dockerfiles for NGINX, WordPress, and MariaDB. TLS encryption, persistent volumes, Docker Compose orchestration — every brick built from first principles.",
        techStack: [
            { name: "Docker", icon: <SiDocker /> },
            { name: "NGINX", icon: <SiNginx /> },
            { name: "WordPress", icon: <SiWordpress /> },
            { name: "MariaDB", icon: <SiMariadb /> },
        ],
        github: "https://github.com/fateemaazaahraae/inception-42",
        gradient: "from-emerald-500/20 via-teal-500/20 to-cyan-500/20",
        accentColor: "#6ee7b7",
        pic: "/inception.jpeg",
    },
    {
        number: "04",
        title: "minishell",
        hook: "Rebuilding the interface between human intention and machine execution.",
        description:
            "A custom Unix shell built in C — parsing commands, managing processes, handling pipes, redirections, and signals. A deep dive into how every terminal session you've ever used actually works under the hood.",
        techStack: [
            { name: "C", icon: <SiC /> },
            { name: "POSIX", icon: <HiGlobeAlt /> },
        ],
        github: "https://github.com/fateemaazaahraae/Bourne-Again-Shell",
        gradient: "from-amber-500/20 via-orange-500/20 to-red-500/20",
        accentColor: "#fbbf24",
        demoUrl: "/videos/minishell.mp4",
    },
    {
        number: "05",
        title: "cub3d",
        hook: "Turning flat maps into 3D worlds — one ray at a time.",
        description:
            "A raycasting engine inspired by Wolfenstein 3D, built with miniLibX. Renders a dynamic first-person perspective from a 2D map, with textured walls, player movement, and collision detection — the birth of the FPS, recreated from scratch.",
        techStack: [
            { name: "C", icon: <SiC /> },
            { name: "miniLibX", icon: <HiGlobeAlt /> },
        ],
        github: "https://github.com/fateemaazaahraae/cub3D_42",
        gradient: "from-rose-500/20 via-pink-500/20 to-fuchsia-500/20",
        accentColor: "#fb7185",
        demoUrl: "/videos/cub3d.mp4",
    },
    {
        number: "06",
        title: "MiBlog",
        hook: "A space for ideas, reflections, and everything in between.",
        description:
            "A modern blog and article platform — clean reading experience, markdown support, and thoughtful design. A home for long-form writing on code, craft, and creative engineering.",
        techStack: [
            { name: "HTML5", icon: <SiHtml5 /> },
            { name: "React.js", icon: <SiReact /> },
            { name: "TypeScript", icon: <SiTypescript /> },
            { name: "TailwindCSS", icon: <SiTailwindcss /> },
            { name: "Node.js", icon: <SiNodedotjs /> },
            { name: "Express.js", icon: <SiExpress /> },
            { name: "MongoDB", icon: <SiMongodb /> },
            { name: "Docker", icon: <SiDocker /> },
            { name: "JWT & Authentication", icon: <SiJsonwebtokens /> },
        ],
        gradient: "from-sky-500/20 via-indigo-500/20 to-violet-500/20",
        accentColor: "#818cf8",
        demoUrl: "/videos/miblog.mp4",
        comingSoon: true,
    },
];

// Map technology names to brand colors
const TECH_COLORS: Record<string, string> = {
    Tailwind: "#06B6D4",
    TailwindCSS: "#06B6D4",
    "Tailwind CSS": "#06B6D4",
    "Node.js": "#339933",
    Nodedotjs: "#339933",
    Fastify: "#F2F2F2",
    SQLite: "#003B57",
    TypeScript: "#3178C6",
    Docker: "#2496ED",
    "JWT & Authentication": "#334155",
    "C++98": "#00599C",
    "C++": "#00599C",
    C: "#A8B9CC",
    Sockets: "#9CA3AF",
    POSIX: "#9CA3AF",
    miniLibX: "#9CA3AF",
    "React.js": "#61DAFB",
    React: "#61DAFB",
    "Express.js": "#f2f2f2",
    MongoDB: "#47A248",
    NGINX: "#009639",
    WordPress: "#21759B",
    MariaDB: "#21759B",
    HTML: "#E34F26",
    HTML5: "#E34F26",
    Html: "#E34F26",
};

function ProjectCard({ project, index }: { project: ProjectData; index: number }) {
    const cardRef = useRef<HTMLDivElement>(null);
    const videoRef = useRef<HTMLVideoElement>(null);
    const { theme } = useTheme();
    const isDark = theme === "dark";
    const [isHovered, setIsHovered] = React.useState(false);

    const mouseX = useMotionValue(0);
    const mouseY = useMotionValue(0);

    const springConfig = { damping: 25, stiffness: 150 };
    const x = useSpring(mouseX, springConfig);
    const y = useSpring(mouseY, springConfig);

    useEffect(() => {
        const el = cardRef.current;
        if (!el) return;

        gsap.fromTo(
            el,
            { y: 60, opacity: 0, scale: 0.96 },
            {
                y: 0,
                opacity: 1,
                scale: 1,
                duration: 0.8,
                ease: "power3.out",
                delay: index * 0.15,
                scrollTrigger: {
                    trigger: el,
                    start: "top 85%",
                    toggleActions: "play none none none",
                },
            }
        );
    }, [index]);

    const handleMouseEnter = () => {
        setIsHovered(true);
        if (videoRef.current) {
            videoRef.current.play().catch(() => { });
        }
    };

    const handleMouseLeave = () => {
        setIsHovered(false);
        if (videoRef.current) {
            videoRef.current.pause();
            videoRef.current.currentTime = 0;
        }
    };

    const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
        if (!cardRef.current) return;
        const rect = cardRef.current.getBoundingClientRect();
        mouseX.set(e.clientX - rect.left);
        mouseY.set(e.clientY - rect.top);
    };

    return (
        <div
            ref={cardRef}
            className="group relative flex flex-col h-full cursor-none"
            onMouseEnter={handleMouseEnter}
            onMouseLeave={handleMouseLeave}
            onMouseMove={handleMouseMove}
        >
            {/* Glow effect on hover */}
            <div
                className={`absolute -inset-0.5 rounded-2xl bg-gradient-to-br ${project.gradient} opacity-0 group-hover:opacity-100 blur-xl transition-all duration-700 pointer-events-none`}
            />

            {/* Demo Floating Preview */}
            <AnimatePresence>
                {isHovered && (project.demoUrl || project.pic) && !project.comingSoon && (
                    <motion.div
                        initial={{ opacity: 0, scale: 0.5 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.5 }}
                        style={{
                            x,
                            y,
                            translateX: "-50%",
                            translateY: "-50%",
                        }}
                        className="absolute pointer-events-none z-[100] w-80 h-56 overflow-hidden rounded-xl border-2 border-zinc-100/20 shadow-2xl bg-zinc-900"
                    >
                        {project.demoUrl ? (
                            <video
                                ref={videoRef}
                                src={project.demoUrl}
                                autoPlay
                                loop
                                muted
                                playsInline
                                className="absolute inset-0 w-full h-full object-cover brightness-100 contrast-125"
                            />
                        ) : project.pic ? (
                            <img
                                src={project.pic}
                                alt={project.title}
                                className="absolute inset-0 w-full h-full object-cover brightness-100 contrast-125"
                            />
                        ) : null}
                        <div className={`absolute inset-0 bg-gradient-to-tr ${project.gradient} animate-pulse opacity-40`} />
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Card */}
            <div
                className={`relative flex flex-col h-full rounded-2xl overflow-hidden border transition-all duration-500 group-hover:-translate-y-2 group-hover:shadow-2xl ${isDark
                    ? "bg-zinc-900/70 border-zinc-800/60 group-hover:border-zinc-700/80 backdrop-blur-sm"
                    : "bg-white/80 border-zinc-200 group-hover:border-zinc-300 backdrop-blur-sm shadow-sm"
                    }`}
            >

                {/* Content */}
                <div className="relative z-10 flex flex-col flex-1 p-8">
                    {/* Project Number */}
                    <div
                        className={`text-[10px] font-bold tracking-[0.2em] mb-6 ${isDark ? "text-zinc-600" : "text-zinc-400"}`}
                        style={{ fontFamily: "var(--font-heading)" }}
                    >
                        PROJECT {project.number}
                    </div>

                    {/* Title */}
                    <h3
                        className={`text-2xl font-bold mb-3 tracking-tight transition-colors duration-300 ${isDark ? "text-zinc-100 group-hover:text-white" : "text-zinc-900"}`}
                        style={{ fontFamily: "var(--font-heading)" }}
                    >
                        {project.title}
                    </h3>

                    {/* Hook */}
                    <p
                        className={`text-sm italic mb-6 leading-relaxed transition-colors duration-300 ${isDark ? "text-zinc-500 group-hover:text-zinc-300" : "text-zinc-500 group-hover:text-zinc-700"}`}
                    >
                        {project.hook}
                    </p>

                    {/* Description */}
                    <p
                        className={`text-sm leading-[1.7] mb-8 flex-1 transition-colors duration-300 ${isDark ? "text-zinc-400 group-hover:text-zinc-200" : "text-zinc-600 group-hover:text-zinc-800"}`}
                    >
                        {project.description}
                    </p>

                    {/* Tech stack */}
                    <div className="flex flex-wrap gap-1.5 mb-8">
                        {project.techStack.map((tech) => {
                            const rawColor = TECH_COLORS[tech.name] || TECH_COLORS[tech.name.replace(/\s+JSX?$/i, "")] || null;
                            const color = rawColor ?? (isDark ? "#9ca3af" : "#374151");
                            const bg = `${color}15`;
                            const border = `${color}33`;

                            let iconNode: React.ReactNode = tech.icon;
                            if (React.isValidElement(tech.icon)) {
                                try {
                                    iconNode = React.cloneElement(tech.icon as any, { size: 12, color } as any);
                                } catch (e) {
                                    iconNode = tech.icon;
                                }
                            }

                            return (
                                <span
                                    key={tech.name}
                                    className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[10px] font-medium transition-all duration-300 border backdrop-blur-[2px]`}
                                    style={{
                                        color: isHovered ? (isDark ? "#fff" : "#000") : color,
                                        background: isHovered ? `${color}30` : bg,
                                        borderColor: isHovered ? `${color}60` : border
                                    }}
                                >
                                    <span className="text-xs opacity-90" style={{ display: "inline-flex", alignItems: "center", justifyContent: "center" }}>
                                        {iconNode}
                                    </span>
                                    {tech.name}
                                </span>
                            );
                        })}
                    </div>

                    {/* Bottom row: GitHub link */}
                    <div className="mt-auto">
                        {project.github && (
                            <a
                                href={project.github}
                                target="_blank"
                                rel="noopener noreferrer"
                                className={`inline-flex items-center gap-2 text-[10px] font-bold tracking-widest uppercase transition-all duration-300 group/link ${isDark
                                    ? "text-zinc-600 hover:text-white"
                                    : "text-zinc-400 hover:text-zinc-900"
                                    }`}
                            >
                                <FaGithub className="text-lg" />
                                <span>View Source</span>
                                <HiArrowUpRight className="text-xs transition-transform duration-300 group-hover/link:translate-x-0.5 group-hover/link:-translate-y-0.5" />
                            </a>
                        )}

                        {project.comingSoon && (
                            <div className={`inline-flex items-center gap-2 text-[10px] font-bold tracking-widest uppercase ${isDark ? "text-zinc-700" : "text-zinc-300"}`}>
                                <span className="w-1.5 h-1.5 rounded-full bg-current animate-pulse" />
                                Coming soon
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default function Projects() {
    const sectionRef = useRef<HTMLElement>(null);
    const { theme } = useTheme();
    const isDark = theme === "dark";

    useEffect(() => {
        const el = sectionRef.current;
        if (!el) return;

        const headerEls = el.querySelectorAll(".section-header-anim");
        gsap.fromTo(
            headerEls,
            { y: 40, opacity: 0 },
            {
                y: 0,
                opacity: 1,
                duration: 0.8,
                ease: "power3.out",
                stagger: 0.15,
                scrollTrigger: {
                    trigger: el,
                    start: "top 80%",
                    toggleActions: "play none none none",
                },
            }
        );
    }, []);

    return (
        <section ref={sectionRef} id="projects" className="py-10 px-8 flex flex-col items-center">
            <div className="max-w-7xl mx-auto flex flex-col items-center">
                {/* Section header */}
                <div className="mb-16 text-center">
                    <span
                        className={`section-header-anim block text-[10px] uppercase tracking-[0.4em] font-semibold mb-2 ${isDark ? "text-zinc-600" : "text-zinc-400"}`}
                    >
                        Selected Work
                    </span>
                    <h2 className="section-header-anim section-heading text-[#CEC2CE]">
                        Featured Projects
                    </h2>
                    <p
                        className={`section-header-anim mt-6 text-base sm:text-lg max-w-2xl mx-auto leading-relaxed ${isDark ? "text-zinc-500" : "text-zinc-500"}`}
                    >
                        Each project began as a question. What follows are the stories of
                        finding the answers — through code, architecture, and craft.
                    </p>
                </div>

                {/* 3-column grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
                    {projects.map((project, index) => (
                        <ProjectCard key={project.title} project={project} index={index} />
                    ))}
                </div>
            </div>
        </section>
    );
}
