import React from 'react';
import { ArrowUpRight, Shield, Mail, Globe } from 'lucide-react';

/**
 * Reveal-from-Underneath Fixed Curtain Footer
 * Note for Implementing Engineers: The parent `<main>` wrapping content element MUST
 * bear a margin-bottom precisely equalling the height of this component (`mb-[470px]`)
 * so that as `<main>` scrolls upward, this fixed container is gracefully uncurtained beneath it.
 */
export const FooterCurtain: React.FC = () => {
  return (
    <footer
      id="footer-curtain"
      className="fixed bottom-0 left-0 right-0 z-0 h-[470px] bg-[#050505] text-[#FAF9F6] border-t border-white/10 flex flex-col justify-between p-8 md:p-14 overflow-hidden select-none"
    >
      {/* Background Subtle Watermark Typography */}
      <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 text-[14vw] font-headline font-black text-white/[0.02] tracking-widest uppercase pointer-events-none whitespace-nowrap">
        AETHER · MOTION
      </div>

      {/* Top Action Layer */}
      <div className="relative z-10 grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
        <div className="md:col-span-8">
          <span className="text-xs uppercase tracking-[0.3em] text-[var(--accent)] font-mono block mb-2">
            04 // COMMISSION // BESPOKE ACCESS
          </span>
          <h2 className="text-3xl md:text-6xl font-headline font-light tracking-tight text-white leading-tight">
            Initiate Your Private Stratospheric Commission.
          </h2>
          <p className="mt-3 text-sm md:text-base text-white/60 max-w-lg font-light">
            Bespoke autonomous kinetic engineering tailored to elite institutional and private expedition mandates worldwide.
          </p>
        </div>

        <div className="md:col-span-4 flex md:justify-end items-start">
          <a
            href="mailto:concierge@aether-motion.com?subject=Bespoke%20Access%20Inquiry"
            className="group px-8 py-4 rounded-full bg-white text-black font-semibold uppercase text-xs tracking-widest hover:bg-[var(--accent)] hover:text-black transition-all duration-300 flex items-center gap-2 shadow-[0_0_20px_rgba(255,255,255,0.2)] hover:shadow-[0_0_35px_rgba(212,175,55,0.6)] cursor-pointer"
          >
            <Mail className="w-4 h-4 text-black" />
            <span>Connect Concierge</span>
            <ArrowUpRight className="w-4 h-4 text-black transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </a>
        </div>
      </div>

      {/* Bottom Legal & Telemetry Metadata Layer */}
      <div className="relative z-10 grid grid-cols-1 sm:grid-cols-3 gap-4 pt-6 border-t border-white/10 text-xs text-white/50 uppercase tracking-widest font-mono">
        <div className="flex items-center gap-2">
          <Shield className="w-3.5 h-3.5 text-[var(--accent)]" />
          <span>ISO-9001 AEROSPACE CERTIFIED</span>
        </div>
        
        <div className="flex sm:justify-center items-center gap-2">
          <Globe className="w-3.5 h-3.5 text-white/60" />
          <span>GLOBAL AUTONOMOUS FLIGHT OPERATIONS</span>
        </div>

        <div className="sm:text-right text-white/40">
          <span>&copy; {new Date().getFullYear()} AETHER KINETICS CORP. ALL RIGHTS RESERVED.</span>
        </div>
      </div>
    </footer>
  );
};
