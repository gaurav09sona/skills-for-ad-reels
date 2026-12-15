"use client";

import { useTheme } from "@/components/ThemeProvider";
import { HiSun, HiMoon } from "react-icons/hi";

export default function ThemeToggle() {
    const { theme, toggleTheme } = useTheme();

    return (
        <button
            onClick={toggleTheme}
            className="relative w-11 h-11 rounded-full flex items-center justify-center transition-all duration-300 hover:scale-110"
            style={{
                background: theme === "dark"
                    ? "rgba(161,161,170,0.15)"
                    : "rgba(0,0,0,0.08)",
                border: theme === "dark"
                    ? "1px solid rgba(255,255,255,0.1)"
                    : "1px solid rgba(0,0,0,0.12)",
            }}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
        >
            <div className="relative w-5 h-5">
                {/* Sun icon */}
                <HiSun
                    className="absolute inset-0 w-5 h-5 transition-all duration-300"
                    style={{
                        color: theme === "dark" ? "#a1a1aa" : "#0a0a0a",
                        opacity: theme === "dark" ? 0.6 : 1,
                        transform: theme === "dark" ? "rotate(-90deg) scale(0)" : "rotate(0deg) scale(1)",
                    }}
                />
                {/* Moon icon */}
                <HiMoon
                    className="absolute inset-0 w-5 h-5 transition-all duration-300"
                    style={{
                        color: theme === "dark" ? "#CEC2CE" : "#64748b",
                        opacity: theme === "dark" ? 1 : 0,
                        transform: theme === "dark" ? "rotate(0deg) scale(1)" : "rotate(90deg) scale(0)",
                    }}
                />
            </div>
        </button>
    );
}
