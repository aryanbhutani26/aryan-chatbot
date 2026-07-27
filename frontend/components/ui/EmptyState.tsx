"use client";

// ── EmptyState ─────────────────────────────────────────────────────────────────
// Shown when no messages exist. Calm, warm greeting.

import React from "react";
import { motion } from "framer-motion";
import { CONTACT } from "@/lib/constants";

export default function EmptyState() {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="flex flex-col items-center justify-center text-center px-8 max-w-md"
    >
      {/* Large avatar */}
      <div className="w-20 h-20 rounded-full bg-wa-green-secondary flex items-center justify-center mb-5 shadow-lg">
        <span className="text-white text-3xl font-semibold leading-none">
          {CONTACT.avatarFallback}
        </span>
      </div>

      {/* Greeting */}
      <h2 className="text-wa-text-primary text-xl font-medium mb-2">
        {CONTACT.name}
      </h2>
      <p className="text-wa-text-secondary text-[15px] leading-relaxed">
        Send a message to start a conversation.
        <br />
        <span className="text-[13px] opacity-75">
          I&apos;m always here to listen. 💚
        </span>
      </p>

      {/* Encrypted badge (like WhatsApp) */}
      <div className="mt-6 flex items-center gap-1.5 text-[12px] text-wa-text-secondary/60">
        <svg viewBox="0 0 10 12" width={10} height={12} fill="currentColor" className="opacity-50">
          <path d="M5 0C3.067 0 1.5 1.567 1.5 3.5V5H1a1 1 0 0 0-1 1v5a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1h-.5V3.5C8.5 1.567 6.933 0 5 0zm0 1.5c1.103 0 2 .897 2 2V5H3V3.5c0-1.103.897-2 2-2z" />
        </svg>
        <span>Your messages are private and secure</span>
      </div>
    </motion.div>
  );
}
