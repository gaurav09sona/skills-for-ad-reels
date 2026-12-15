"use client";

import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { FaGithub, FaLinkedin } from "react-icons/fa";
import { HiMail, HiPaperAirplane, HiSparkles } from "react-icons/hi";
import { useTheme } from "@/components/ThemeProvider";

gsap.registerPlugin(ScrollTrigger);

export default function Contact() {
    const sectionRef = useRef<HTMLElement>(null);
    const formRef = useRef<HTMLFormElement>(null);
    const [formState, setFormState] = useState({
        name: "",
        email: "",
        message: "",
    });
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [submitted, setSubmitted] = useState(false);
    const [error, setError] = useState("");
    const { theme } = useTheme();
    const isDark = theme === "dark";

    useEffect(() => {
        const el = sectionRef.current;
        if (!el) return;

        const ctx = gsap.context(() => {
            gsap.fromTo(
                ".contact-card",
                { y: 50, opacity: 0 },
                {
                    y: 0,
                    opacity: 1,
                    duration: 0.8,
                    scrollTrigger: {
                        trigger: el,
                        start: "top 75%",
                        toggleActions: "play none none none",
                    },
                }
            );

            gsap.fromTo(
                ".contact-info-item",
                { x: -30, opacity: 0 },
                {
                    x: 0,
                    opacity: 1,
                    duration: 0.5,
                    stagger: 0.1,
                    scrollTrigger: {
                        trigger: el,
                        start: "top 75%",
                        toggleActions: "play none none none",
                    },
                }
            );
        }, el);

        return () => ctx.revert();
    }, []);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError("");
        setSubmitted(false);

        try {
            const response = await fetch('/api/contact', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formState),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to send message');
            }

            setSubmitted(true);
            setFormState({ name: "", email: "", message: "" });

            // Hide success message after 5 seconds
            setTimeout(() => setSubmitted(false), 5000);
        } catch (err: any) {
            setError(err.message || 'Something went wrong. Please try again.');
        } finally {
            setIsSubmitting(false);
        }
    };

    const inputClasses = isDark
        ? "w-full px-4 py-3 rounded-xl bg-white/5 border border-zinc-700/50 text-white placeholder-zinc-600 focus:outline-none focus:border-zinc-500 focus:ring-1 focus:ring-zinc-600/30 transition-all text-sm"
        : "w-full px-4 py-3 rounded-xl bg-black/[0.03] border border-zinc-300 text-zinc-900 placeholder-zinc-400 focus:outline-none focus:border-zinc-400 focus:ring-1 focus:ring-zinc-300/50 transition-all text-sm";

    return (
        <section ref={sectionRef} id="contact" className="py-24 px-6 flex flex-col items-center justify-center">
            <div className="max-w-6xl mx-auto">
                <h2 className="section-heading text-zinc-900 dark:text-zinc-100">Get in touch</h2>
                <p className="section-subtitle text-zinc-600 dark:text-zinc-400">
                    Have a project in mind or just want to chat? I&apos;d love to hear from you.
                </p>

                <div className="grid grid-cols-1 lg:grid-cols-5 gap-10 mt-8">
                    {/* Contact Info */}
                    <div className="lg:col-span-2 space-y-6">
                        <div className={`contact-info-item rounded-2xl p-6 ${isDark ? "bg-zinc-900/40 border border-zinc-800/40" : "bg-white/70 border border-zinc-100"} shadow-md`}>
                            <h3 className={`text-2xl font-semibold mb-3 ${isDark ? "text-white" : "text-zinc-900"}`}>
                                <HiSparkles className={`inline mr-3 ${isDark ? "text-[#c7b2ff]" : "text-[#c7b2ff]"}`} />
                                Let&apos;s create something amazing
                            </h3>
                            <p className={`text-sm leading-relaxed ${isDark ? "text-zinc-400" : "text-zinc-600"}`}>
                                I&apos;m open to new opportunities, collaborations, and interesting conversations. Whether you have a project or just want to say hi — I&apos;d love to hear from you.
                            </p>
                        </div>

                        <div className="contact-info-item space-y-4">
                            <a
                                href="mailto:fatimazahraebazaz1@gmail.com"
                                className={`group flex items-center gap-4 transition-transform transform hover:scale-[1.02] ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                            >
                                <span className={`w-12 h-12 rounded-xl flex items-center justify-center transition-colors ${isDark ? "bg-zinc-800/60 border border-zinc-700/50 text-zinc-200 group-hover:bg-[#a78bfa]/40 group-hover:border-[#8b5cf6]" : "bg-white border border-zinc-200 text-zinc-700 group-hover:bg-[#f3e8ff] group-hover:border-[#c4b5fd]"}`}>
                                    <HiMail className="text-xl transition-colors group-hover:text-[#7c3aed] dark:group-hover:text-[#c7b2ff]" />
                                </span>
                                <div>
                                    <div className="text-sm font-medium">Email</div>
                                    <div className="text-xs text-zinc-500">fatimazahraebazaz1@gmail.com</div>
                                </div>
                            </a>

                            <a
                                href="https://github.com/fateemaazaahraae"
                                target="_blank"
                                rel="noopener noreferrer"
                                className={`group flex items-center gap-4 transition-transform transform hover:scale-[1.02] ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                            >
                                <span className={`w-12 h-12 rounded-xl flex items-center justify-center transition-colors ${isDark ? "bg-zinc-800/60 border border-zinc-700/50 text-zinc-200 group-hover:bg-[#a78bfa]/40 group-hover:border-[#8b5cf6]" : "bg-white border border-zinc-200 text-zinc-700 group-hover:bg-[#f3e8ff] group-hover:border-[#c4b5fd]"}`}>
                                    <FaGithub className="text-xl transition-colors group-hover:text-[#7c3aed] dark:group-hover:text-[#c7b2ff]" />
                                </span>
                                <div>
                                    <div className="text-sm font-medium">GitHub</div>
                                    <div className="text-xs text-zinc-500">github.com/fateemaazaahraae</div>
                                </div>
                            </a>

                            <a
                                href="https://www.linkedin.com/in/fatima-zahrae-bazaz/"
                                target="_blank"
                                rel="noopener noreferrer"
                                className={`group flex items-center gap-4 transition-transform transform hover:scale-[1.02] ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                            >
                                <span className={`w-12 h-12 rounded-xl flex items-center justify-center transition-colors ${isDark ? "bg-zinc-800/60 border border-zinc-700/50 text-zinc-200 group-hover:bg-[#a78bfa]/40 group-hover:border-[#8b5cf6]" : "bg-white border border-zinc-200 text-zinc-700 group-hover:bg-[#f3e8ff] group-hover:border-[#c4b5fd]"}`}>
                                    <FaLinkedin className="text-xl transition-colors group-hover:text-[#7c3aed] dark:group-hover:text-[#c7b2ff]" />
                                </span>
                                <div>
                                    <div className="text-sm font-medium">LinkedIn</div>
                                    <div className="text-xs text-zinc-500">Fatima-Zahrae Bazaz</div>
                                </div>
                            </a>
                        </div>
                    </div>

                    {/* Contact Form */}
                    <div className="lg:col-span-3 contact-card">
                        <form
                            ref={formRef}
                            onSubmit={handleSubmit}
                            className={`rounded-2xl p-8 space-y-6 ${isDark ? "dark:bg-zinc-900/50" : "bg-white/70"}  backdrop-blur-md border border-zinc-100/60 dark:border-zinc-800/40 shadow-lg`}
                        >
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                                <div>
                                    <label
                                        htmlFor="name"
                                        className={`block text-sm font-medium mb-2 ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                                    >
                                        Name
                                    </label>
                                    <input
                                        type="text"
                                        id="name"
                                        required
                                        value={formState.name}
                                        onChange={(e) =>
                                            setFormState((s) => ({ ...s, name: e.target.value }))
                                        }
                                        className={inputClasses}
                                        placeholder="Your name"
                                    />
                                </div>
                                <div>
                                    <label
                                        htmlFor="email"
                                        className={`block text-sm font-medium mb-2 ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                                    >
                                        Email
                                    </label>
                                    <input
                                        type="email"
                                        id="email"
                                        required
                                        value={formState.email}
                                        onChange={(e) =>
                                            setFormState((s) => ({ ...s, email: e.target.value }))
                                        }
                                        className={inputClasses}
                                        placeholder="your@email.com"
                                    />
                                </div>
                            </div>

                            <div>
                                <label
                                    htmlFor="message"
                                    className={`block text-sm font-medium mb-2 ${isDark ? "text-zinc-300" : "text-zinc-700"}`}
                                >
                                    Message
                                </label>
                                <textarea
                                    id="message"
                                    required
                                    rows={5}
                                    value={formState.message}
                                    onChange={(e) =>
                                        setFormState((s) => ({ ...s, message: e.target.value }))
                                    }
                                    className={`${inputClasses} resize-none`}
                                    placeholder="Tell me about your project..."
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={isSubmitting}
                                className="w-full !py-3.5 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-white bg-gradient-to-r from-[#a78bfa] to-[#7c3aed] hover:from-[#8b5cf6] hover:to-[#6d28d9] shadow-md flex items-center justify-center gap-3 transform-gpu active:scale-95 transition-all"
                            >
                                <span className="flex items-center gap-2">
                                    {isSubmitting ? (
                                        <>
                                            <svg
                                                className="animate-spin w-4 h-4"
                                                viewBox="0 0 24 24"
                                            >
                                                <circle
                                                    className="opacity-25"
                                                    cx="12"
                                                    cy="12"
                                                    r="10"
                                                    stroke="currentColor"
                                                    strokeWidth="4"
                                                    fill="none"
                                                />
                                                <path
                                                    className="opacity-75"
                                                    fill="currentColor"
                                                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
                                                />
                                            </svg>
                                            Sending...
                                        </>
                                    ) : submitted ? (
                                        <>
                                            <HiSparkles />
                                            Message Sent!
                                        </>
                                    ) : (
                                        <>
                                            <HiPaperAirplane className="rotate-90" />
                                            Send Message
                                        </>
                                    )}
                                </span>
                            </button>

                            {submitted && (
                                <p className="text-center text-sm font-medium text-[#c7b2ff] animate-in fade-in slide-in-from-top-2">
                                    ✨ Thank you! I&apos;ll get back to you soon.
                                </p>
                            )}

                            {error && (
                                <p className="text-center text-sm font-medium text-rose-400 animate-in fade-in slide-in-from-top-2">
                                    ⚠️ {error}
                                </p>
                            )}
                        </form>
                    </div>
                </div>
            </div>
        </section>
    );
}
