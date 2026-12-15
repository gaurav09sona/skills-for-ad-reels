import { motion } from "motion/react";

// ===== BASIC ANIMATIONS =====

// 1. Simple animation
export function SimpleAnimation() {
    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1 }}
        >
            Fade in
        </motion.div>
    );
}

// 2. Multiple properties
export function MultipleProperties() {
    return (
        <motion.div
            initial={{ opacity: 0, scale: 0.5, y: 50 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 0.5 }}
        >
            Fade, scale, and slide up
        </motion.div>
    );
}

// 3. Spring animation
export function SpringAnimation() {
    return (
        <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            transition={{ type: "spring", stiffness: 400, damping: 17 }}
        >
            Click me
        </motion.button>
    );
}

// 4. Keyframes
export function KeyframeAnimation() {
    return (
        <motion.div
            animate={{
                x: [0, 100, 100, 0, 0],
                y: [0, 0, 100, 100, 0],
                rotate: [0, 0, 180, 180, 0]
            }}
            transition={{
                duration: 4,
                repeat: Infinity,
                ease: "easeInOut"
            }}
        >
            Square path
        </motion.div>
    );
}

// 5. Staggered children
export function StaggeredList() {
    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.1
            }
        }
    };

    const itemVariants = {
        hidden: { opacity: 0, y: 20 },
        visible: { opacity: 1, y: 0 }
    };

    return (
        <motion.ul
            variants={containerVariants}
            initial="hidden"
            animate="visible"
        >
            {[1, 2, 3, 4, 5].map((item) => (
                <motion.li key={item} variants={itemVariants}>
                    Item {item}
                </motion.li>
            ))}
        </motion.ul>
    );
}

// 6. Hover card
export function HoverCard() {
    return (
        <motion.div
            className="card"
            whileHover={{
                scale: 1.05,
                boxShadow: "0px 10px 30px rgba(0,0,0,0.2)",
                transition: { type: "spring", stiffness: 300 }
            }}
        >
            Hover over me
        </motion.div>
    );
}

// 7. Drag animation
export function DragBox() {
    return (
        <motion.div
            drag
            dragConstraints={{ left: 0, right: 300, top: 0, bottom: 300 }}
            dragElastic={0.2}
            whileDrag={{ scale: 1.1, cursor: "grabbing" }}
            style={{ width: 100, height: 100, background: "#FF0088" }}
        />
    );
}

// 8. Gesture combination
export function InteractiveButton() {
    return (
        <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            whileFocus={{
                boxShadow: "0 0 0 3px rgba(66, 153, 225, 0.5)"
            }}
            transition={{ type: "spring", stiffness: 500, damping: 30 }}
        >
            Interactive Button
        </motion.button>
    );
}
