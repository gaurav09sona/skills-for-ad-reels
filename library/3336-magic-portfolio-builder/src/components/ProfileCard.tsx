"use client";

import { useRef, useState } from "react";

interface ProfileCardProps {
    imageSrc?: string;
}

export default function ProfileCard({ imageSrc = "/myPic.jpg" }: ProfileCardProps) {
    const cardRef = useRef<HTMLDivElement>(null);
    const [transform, setTransform] = useState("perspective(800px) rotateX(0deg) rotateY(0deg)");
    const [glare, setGlare] = useState({ x: 50, y: 50, opacity: 0 });

    const handleMouseMove = (e: React.MouseEvent) => {
        const card = cardRef.current;
        if (!card) return;
        const rect = card.getBoundingClientRect();
        const x = (e.clientX - rect.left) / rect.width;
        const y = (e.clientY - rect.top) / rect.height;
        const rotateY = (x - 0.5) * 24;
        const rotateX = (0.5 - y) * 24;
        setTransform(`perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.04, 1.04, 1.04)`);
        setGlare({ x: x * 100, y: y * 100, opacity: 0.15 });
    };

    const handleMouseLeave = () => {
        setTransform("perspective(800px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)");
        setGlare({ x: 50, y: 50, opacity: 0 });
    };

    return (
        <div
            ref={cardRef}
            onMouseMove={handleMouseMove}
            onMouseLeave={handleMouseLeave}
            className="relative group"
            style={{
                transform,
                transition: "transform 0.15s ease-out",
                transformStyle: "preserve-3d",
            }}
        >
            {/* Animated glow ring behind the card */}
            <div
                className="absolute -inset-[3px] rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 blur-sm"
                style={{
                    background: "conic-gradient(from 0deg, #CEC2CE, #6b6b6b, #CEC2CE, #9ca3af, #CEC2CE)",
                    animation: "spinBorder 4s linear infinite",
                }}
            />

            {/* Card body */}
            <div className="relative rounded-2xl overflow-hidden bg-zinc-900 border border-zinc-700/50">
                {/* Profile image */}
                <div className="w-56 h-64 sm:w-64 sm:h-72 lg:w-72 lg:h-80 overflow-hidden">
                    <img
                        src={imageSrc}
                        alt="Profile"
                        className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                    />
                </div>

                {/* Glare overlay */}
                <div
                    className="absolute inset-0 pointer-events-none rounded-2xl transition-opacity duration-300"
                    style={{
                        background: `radial-gradient(circle at ${glare.x}% ${glare.y}%, rgba(255,255,255,${glare.opacity}), transparent 60%)`,
                    }}
                />

                {/* Bottom fade */}
                <div className="absolute bottom-0 left-0 right-0 h-16 bg-gradient-to-t from-zinc-900/80 to-transparent" />

                {/* Subtle inner border glow */}
                <div className="absolute inset-0 rounded-2xl border border-white/[0.08] pointer-events-none" />
            </div>
        </div>
    );
}
