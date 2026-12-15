"use client";

import { useEffect, useRef, useState } from "react";

export default function MagicCursor() {
    const cursorRef = useRef<HTMLDivElement>(null);
    const trailRef = useRef<HTMLDivElement>(null);
    const [isVisible, setIsVisible] = useState(false);
    const [isHovering, setIsHovering] = useState(false);

    useEffect(() => {
        if (typeof window !== "undefined" && "ontouchstart" in window) {
            return;
        }

        const cursor = cursorRef.current;
        const trail = trailRef.current;
        if (!cursor || !trail) return;

        let mouseX = 0;
        let mouseY = 0;
        let trailX = 0;
        let trailY = 0;

        const handleMouseMove = (e: MouseEvent) => {
            mouseX = e.clientX;
            mouseY = e.clientY;

            if (!isVisible) setIsVisible(true);

            cursor.style.transform = `translate(${mouseX - 8}px, ${mouseY - 8}px)`;
        };

        const handleMouseEnter = () => setIsVisible(true);
        const handleMouseLeave = () => setIsVisible(false);

        const animateTrail = () => {
            trailX += (mouseX - trailX) * 0.15;
            trailY += (mouseY - trailY) * 0.15;

            trail.style.transform = `translate(${trailX - 20}px, ${trailY - 20}px)`;

            requestAnimationFrame(animateTrail);
        };

        const handleHoverCheck = (e: MouseEvent) => {
            const target = e.target as HTMLElement;
            const isInteractive =
                target.closest("a") ||
                target.closest("button") ||
                target.closest("input") ||
                target.closest("textarea") ||
                target.closest("[role='button']");

            setIsHovering(!!isInteractive);
        };

        document.addEventListener("mousemove", handleMouseMove);
        document.addEventListener("mousemove", handleHoverCheck);
        document.addEventListener("mouseenter", handleMouseEnter);
        document.addEventListener("mouseleave", handleMouseLeave);

        const rafId = requestAnimationFrame(animateTrail);

        return () => {
            document.removeEventListener("mousemove", handleMouseMove);
            document.removeEventListener("mousemove", handleHoverCheck);
            document.removeEventListener("mouseenter", handleMouseEnter);
            document.removeEventListener("mouseleave", handleMouseLeave);
            cancelAnimationFrame(rafId);
        };
    }, [isVisible]);

    if (typeof window !== "undefined" && "ontouchstart" in window) {
        return null;
    }

    return (
        <>
            {/* Main cursor dot */}
            <div
                ref={cursorRef}
                className="fixed top-0 left-0 z-[9999] pointer-events-none mix-blend-difference"
                style={{
                    opacity: isVisible ? 1 : 0,
                    transition: "opacity 0.3s ease",
                }}
            >
                <div
                    className={`rounded-full bg-zinc-200 transition-all duration-200 ${isHovering ? "w-6 h-6 opacity-80" : "w-4 h-4 opacity-100"
                        }`}
                />
            </div>

            {/* Trail glow */}
            <div
                ref={trailRef}
                className="fixed top-0 left-0 z-[9998] pointer-events-none"
                style={{
                    opacity: isVisible ? 1 : 0,
                    transition: "opacity 0.3s ease",
                }}
            >
                <div
                    className={`rounded-full transition-all duration-300 ${isHovering
                        ? "w-14 h-14 bg-zinc-400/10 shadow-[0_0_30px_rgba(200,200,200,0.15)]"
                        : "w-10 h-10 bg-zinc-400/5 shadow-[0_0_20px_rgba(200,200,200,0.1)]"
                        }`}
                />
            </div>
        </>
    );
}
