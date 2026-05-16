"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

const bars = [36, 54, 42, 72, 48, 88, 64, 44, 78, 58, 92, 52, 66, 38, 74, 46, 82, 60, 40, 70, 50, 86, 62, 44];

export function Waveform({ className, active = true }: { className?: string; active?: boolean }) {
  return (
    <div className={cn("flex h-20 items-center gap-1.5", className)} aria-hidden="true">
      {bars.map((height, index) => (
        <motion.span
          key={`${height}-${index}`}
          className="w-1.5 rounded-full bg-gradient-to-t from-sunrise to-mint"
          initial={{ height: `${height * 0.45}%`, opacity: 0.45 }}
          animate={
            active
              ? {
                  height: [`${height * 0.45}%`, `${height}%`, `${height * 0.62}%`],
                  opacity: [0.45, 0.95, 0.7]
                }
              : undefined
          }
          transition={{
            duration: 1.8,
            repeat: active ? Infinity : 0,
            repeatType: "mirror",
            delay: index * 0.035,
            ease: "easeInOut"
          }}
        />
      ))}
    </div>
  );
}
