"use client";

import { useEffect, useRef, useCallback } from "react";
import { useTheme } from "@/components/ThemeProvider";

interface Star {
    x: number;
    y: number;
    size: number;
    opacity: number;
    speed: number;
    twinkleSpeed: number;
    twinklePhase: number;
}

export default function ParticleBackground() {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const starsRef = useRef<Star[]>([]);
    const mouseRef = useRef({ x: 0, y: 0 });
    const animationRef = useRef<number>(0);
    const { theme } = useTheme();

    const initStars = useCallback((width: number, height: number) => {
        const starCount = Math.min(Math.floor((width * height) / 8000), 150);
        const stars: Star[] = [];

        for (let i = 0; i < starCount; i++) {
            stars.push({
                x: Math.random() * width,
                y: Math.random() * height,
                size: Math.random() * 2 + 0.5,
                opacity: Math.random() * 0.4 + 0.05,
                speed: Math.random() * 0.3 + 0.1,
                twinkleSpeed: Math.random() * 0.02 + 0.005,
                twinklePhase: Math.random() * Math.PI * 2,
            });
        }

        starsRef.current = stars;
    }, []);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        const setSize = () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
            initStars(canvas.width, canvas.height);
        };

        setSize();

        const handleMouseMove = (e: MouseEvent) => {
            mouseRef.current = { x: e.clientX, y: e.clientY };
        };

        const handleResize = () => {
            setSize();
        };

        window.addEventListener("mousemove", handleMouseMove);
        window.addEventListener("resize", handleResize);

        const isDark = theme === "dark";
        const particleR = isDark ? 200 : 80;
        const particleG = isDark ? 200 : 80;
        const particleB = isDark ? 210 : 100;
        const glowR = isDark ? 180 : 60;
        const glowG = isDark ? 180 : 60;
        const glowB = isDark ? 190 : 80;

        let time = 0;

        const animate = () => {
            time += 1;
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            const stars = starsRef.current;
            const mouse = mouseRef.current;

            for (let i = 0; i < stars.length; i++) {
                const star = stars[i];

                const twinkle =
                    Math.sin(time * star.twinkleSpeed + star.twinklePhase) * 0.3 + 0.7;
                const currentOpacity = star.opacity * twinkle;

                const dx = star.x - mouse.x;
                const dy = star.y - mouse.y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                const maxDist = 150;

                let drawX = star.x;
                let drawY = star.y;

                if (dist < maxDist) {
                    const force = (1 - dist / maxDist) * 15;
                    drawX += (dx / dist) * force;
                    drawY += (dy / dist) * force;
                }

                star.y -= star.speed * 0.2;
                if (star.y < -10) {
                    star.y = canvas.height + 10;
                    star.x = Math.random() * canvas.width;
                }

                ctx.beginPath();
                ctx.arc(drawX, drawY, star.size, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(${particleR}, ${particleG}, ${particleB}, ${currentOpacity})`;
                ctx.fill();

                if (star.size > 1.2) {
                    ctx.beginPath();
                    ctx.arc(drawX, drawY, star.size * 3, 0, Math.PI * 2);
                    ctx.fillStyle = `rgba(${glowR}, ${glowG}, ${glowB}, ${currentOpacity * 0.1})`;
                    ctx.fill();
                }
            }

            animationRef.current = requestAnimationFrame(animate);
        };

        animationRef.current = requestAnimationFrame(animate);

        return () => {
            window.removeEventListener("mousemove", handleMouseMove);
            window.removeEventListener("resize", handleResize);
            cancelAnimationFrame(animationRef.current);
        };
    }, [initStars, theme]);

    return (
        <canvas
            ref={canvasRef}
            className="fixed top-0 left-0 w-full h-full pointer-events-none z-[1]"
            aria-hidden="true"
        />
    );
}
