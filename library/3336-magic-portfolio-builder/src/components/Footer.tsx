"use client";

import { FaGithub, FaLinkedin } from "react-icons/fa";
import { HiHeart } from "react-icons/hi";
import { useTheme } from "@/components/ThemeProvider";

export default function Footer() {
    const { theme } = useTheme();
    const isDark = theme === "dark";

    return (
        <footer className={`py-8 px-6 border-t ${isDark ? "border-zinc-800/50" : "border-zinc-200"}`}>
            <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
                <div className={`flex items-center gap-1 text-sm ${isDark ? "text-zinc-500" : "text-zinc-500"}`}>
                    <span>Built with</span>
                    <HiHeart className={`mx-1 ${isDark ? "text-zinc-400" : "text-zinc-500"}`} />
                    <span>by</span>
                    <span className={`font-medium ml-1 ${isDark ? "text-zinc-200" : "text-zinc-800"}`}>
                        Fatima-Zahrae Bazaz
                    </span>
                </div>

                <div className="flex items-center gap-4">
                    <a
                        href="https://github.com/fateemaazaahraae"
                        target="_blank"
                        rel="noopener noreferrer"
                        className={`transition-colors ${isDark ? "text-zinc-600 hover:text-zinc-300" : "text-zinc-400 hover:text-zinc-700"}`}
                        aria-label="GitHub"
                    >
                        <FaGithub className="text-2xl" />
                    </a>
                    <a
                        href="https://www.linkedin.com/in/fatima-zahrae-bazaz/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className={`transition-colors ${isDark ? "text-zinc-600 hover:text-blue-500" : "text-zinc-400 hover:text-zinc-700"}`}
                        aria-label="LinkedIn"
                    >
                        <FaLinkedin className="text-2xl" />
                    </a>
                    {/* <a
                        href="https://wa.me/+212704756917"
                        target="_blank"
                        rel="noopener noreferrer"
                        className={`transition-colors ${isDark ? "text-zinc-600 hover:text-emerald-300" : "text-zinc-400 hover:text-emerald-600"}`}
                        aria-label="WhatsApp"
                    >
                        <FaWhatsapp className="text-2xl" />
                    </a> */}
                </div>

                <p className={`text-xs ${isDark ? "text-zinc-600" : "text-zinc-400"}`}>
                    © {new Date().getFullYear()} All rights reserved.
                </p>
            </div>
        </footer>
    );
}
