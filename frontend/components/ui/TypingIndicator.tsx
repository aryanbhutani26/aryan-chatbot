"use client";

// ── TypingIndicator ────────────────────────────────────────────────────────────
// WhatsApp-style animated three-dot "typing…" bubble.

import React from "react";

export default function TypingIndicator() {
  return (
    <div className="flex justify-start px-[5%] sm:px-[8%] lg:px-[12%] mb-1">
      <div className="bg-wa-bubble-incoming rounded-lg rounded-tl-none px-4 py-2.5 shadow-sm relative bubble-tail-incoming">
        <div className="flex items-center gap-1.5">
          <span className="typing-dot w-2 h-2 rounded-full bg-wa-text-secondary inline-block" />
          <span className="typing-dot w-2 h-2 rounded-full bg-wa-text-secondary inline-block" />
          <span className="typing-dot w-2 h-2 rounded-full bg-wa-text-secondary inline-block" />
        </div>
      </div>
    </div>
  );
}
