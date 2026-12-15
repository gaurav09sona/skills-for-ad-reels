"use client";
import React from "react";
import { useTheme } from "@/components/ThemeProvider";

type Cert = {
  title: string;
  issuer: string;
  status: "completed" | "in-progress";
  issuerLogo?: string; // path under /public
  url?: string;
};

const certs: Cert[] = [
  {
    title: "Intro to the Web",
    issuer: "Manara",
    status: "completed",
  },
  {
    title: "Frontend Engineering with React",
    issuer: "Manara",
    status: "completed",
  },
  {
    title: "Backend Engineering with Node.js",
    issuer: "Manara",
    status: "in-progress",
  },
  {
    title: "React & TypeScript v3",
    issuer: "Frontend Masters",
    status: "in-progress",
  },
];

export default function Certificates() {
  const { theme } = useTheme();
  const isDark = theme === "dark";
  return (
    <section id="certificates" className="py-12 px-6 my-10">
      <div className="max-w-6xl mx-auto">
        <h2 className="section-heading mb-2">Certificates</h2>
        <p className="section-subtitle mb-6">Professional certificates — completed and in-progress.</p>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {certs.map((c) => (
            <article
              key={c.title}
              className={`group relative rounded-2xl p-4 ${isDark ? "dark:bg-zinc-900/50" : "bg-white/70"} shadow-md border border-zinc-100/60 dark:border-zinc-800/40 hover:shadow-lg transition-shadow duration-200`}
            >
              <div className="flex items-center gap-4">
                
                <div className="flex-1">
                  <div className="text-sm text-zinc-500 dark:text-zinc-400">{c.issuer}</div>
                  <div className={`mt-1 font-semibold text-lg ${isDark ? "text-zinc-100" : "text-zinc-900"}`}>{c.title}</div>
                </div>

                <div className="ml-3 flex-shrink-0">
                  {c.status === "completed" ? (
                    <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 text-sm font-medium border border-emerald-100">
                      <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" aria-hidden>
                        <path d="M20 6L9 17l-5-5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                      </svg>
                      Completed
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-50 text-amber-700 text-sm font-medium border border-amber-100">
                      <svg className="w-4 h-4 animate-pulse" viewBox="0 0 24 24" fill="none" aria-hidden>
                        <circle cx="12" cy="12" r="6" stroke="currentColor" strokeWidth="2" />
                      </svg>
                      In progress
                    </span>
                  )}
                </div>
              </div>

              <div className="mt-4 flex items-center justify-between">
                <div className="text-sm text-zinc-500 dark:text-zinc-400">Issued by {c.issuer}</div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
