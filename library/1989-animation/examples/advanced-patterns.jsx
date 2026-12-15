import { motion, AnimatePresence, useScroll, useTransform, useSpring, useMotionValue, useInView } from "motion/react";
import { useRef, useState } from "react";

// ===== ADVANCED PATTERNS =====

// 1. Page transition
export function PageTransition({ children, pathname }) {
    return (
        <AnimatePresence mode="wait">
            <motion.div
                key={pathname}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ duration: 0.3 }}
            >
                {children}
            </motion.div>
        </AnimatePresence>
    );
}

// 2. Modal with backdrop
export function Modal({ isOpen, onClose, children }) {
    return (
        <AnimatePresence>
            {isOpen && (
                <>
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={onClose}
                        style={{
                            position: "fixed",
                            inset: 0,
                            background: "rgba(0,0,0,0.5)",
                            zIndex: 50
                        }}
                    />
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95, y: 20 }}
                        animate={{ opacity: 1, scale: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.95, y: 20 }}
                        transition={{ type: "spring", damping: 25 }}
                        style={{
                            position: "fixed",
                            top: "50%",
                            left: "50%",
                            transform: "translate(-50%, -50%)",
                            zIndex: 51
                        }}
                    >
                        {children}
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
}

// 3. Accordion
export function Accordion({ title, children }) {
    const [isOpen, setIsOpen] = useState(false);

    return (
        <motion.div layout>
            <motion.button
                onClick={() => setIsOpen(!isOpen)}
                layout="position"
                style={{ width: "100%", textAlign: "left" }}
            >
                {title}
            </motion.button>
            <AnimatePresence initial={false}>
                {isOpen && (
                    <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.3 }}
                        style={{ overflow: "hidden" }}
                    >
                        {children}
                    </motion.div>
                )}
            </AnimatePresence>
        </motion.div>
    );
}

// 4. Parallax scroll
export function ParallaxSection({ children, speed = 0.5 }) {
    const ref = useRef(null);
    const { scrollYProgress } = useScroll({
        target: ref,
        offset: ["start end", "end start"]
    });

    const y = useTransform(scrollYProgress, [0, 1], [0, -500 * speed]);

    return (
        <div ref={ref} style={{ position: "relative" }}>
            <motion.div style={{ y }}>
                {children}
            </motion.div>
        </div>
    );
}

// 5. Scroll progress bar
export function ScrollProgress() {
    const { scrollYProgress } = useScroll();

    return (
        <motion.div
            style={{
                scaleX: scrollYProgress,
                transformOrigin: "0%",
                position: "fixed",
                top: 0,
                left: 0,
                right: 0,
                height: 4,
                background: "linear-gradient(to right, #FF0088, #7700FF)",
                zIndex: 999
            }}
        />
    );
}

// 6. Scroll-triggered reveal
export function ScrollReveal({ children }) {
    const ref = useRef(null);
    const isInView = useInView(ref, { once: true, amount: 0.3 });

    return (
        <motion.div
            ref={ref}
            initial={{ opacity: 0, y: 50 }}
            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 50 }}
            transition={{ duration: 0.6 }}
        >
            {children}
        </motion.div>
    );
}

// 7. Shared element (tab switcher)
export function TabSwitcher() {
    const [activeTab, setActiveTab] = useState(0);
    const tabs = ["Home", "About", "Contact"];

    return (
        <div>
            <div style={{ display: "flex", gap: "1rem" }}>
                {tabs.map((tab, index) => (
                    <button
                        key={tab}
                        onClick={() => setActiveTab(index)}
                        style={{ position: "relative" }}
                    >
                        {tab}
                        {activeTab === index && (
                            <motion.div
                                layoutId="activeTab"
                                style={{
                                    position: "absolute",
                                    bottom: -2,
                                    left: 0,
                                    right: 0,
                                    height: 2,
                                    background: "#FF0088"
                                }}
                            />
                        )}
                    </button>
                ))}
            </div>
            <AnimatePresence mode="wait">
                <motion.div
                    key={activeTab}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.2 }}
                >
                    Content for {tabs[activeTab]}
                </motion.div>
            </AnimatePresence>
        </div>
    );
}

// 8. Smooth cursor follower
export function CursorFollower() {
    const cursorX = useMotionValue(0);
    const cursorY = useMotionValue(0);

    const springConfig = { damping: 25, stiffness: 300 };
    const smoothX = useSpring(cursorX, springConfig);
    const smoothY = useSpring(cursorY, springConfig);

    const handleMouseMove = (e) => {
        cursorX.set(e.clientX - 12);
        cursorY.set(e.clientY - 12);
    };

    return (
        <>
            <div onMouseMove={handleMouseMove} style={{ minHeight: "100vh" }}>
                Content
            </div>
            <motion.div
                style={{
                    position: "fixed",
                    left: 0,
                    top: 0,
                    width: 24,
                    height: 24,
                    borderRadius: "50%",
                    background: "rgba(255, 0, 136, 0.5)",
                    pointerEvents: "none",
                    x: smoothX,
                    y: smoothY
                }}
            />
        </>
    );
}

// 9. Card stack with physics
export function CardStack() {
    const [cards, setCards] = useState([1, 2, 3, 4]);

    const removeCard = (id) => {
        setCards(cards.filter(c => c !== id));
    };

    return (
        <div style={{ position: "relative", height: 400 }}>
            <AnimatePresence>
                {cards.map((card, index) => (
                    <motion.div
                        key={card}
                        drag="x"
                        dragConstraints={{ left: 0, right: 0 }}
                        onDragEnd={(e, { offset, velocity }) => {
                            if (Math.abs(offset.x) > 100) {
                                removeCard(card);
                            }
                        }}
                        initial={{ scale: 0, y: 100, opacity: 0 }}
                        animate={{
                            scale: 1 - index * 0.05,
                            y: index * -10,
                            opacity: 1,
                            rotate: index * -2,
                            zIndex: cards.length - index
                        }}
                        exit={{
                            x: 500,
                            opacity: 0,
                            rotate: 20,
                            transition: { duration: 0.3 }
                        }}
                        style={{
                            position: "absolute",
                            width: 300,
                            height: 200,
                            background: "#fff",
                            borderRadius: 16,
                            cursor: "grab"
                        }}
                    >
                        Card {card}
                    </motion.div>
                ))}
            </AnimatePresence>
        </div>
    );
}

// 10. Morphing shape
export function MorphingShape() {
    const [isCircle, setIsCircle] = useState(true);

    return (
        <motion.div
            layout
            onClick={() => setIsCircle(!isCircle)}
            style={{
                width: 150,
                height: 150,
                background: "linear-gradient(135deg, #FF0088, #7700FF)",
                borderRadius: isCircle ? "50%" : "20%",
                cursor: "pointer"
            }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
        />
    );
}
