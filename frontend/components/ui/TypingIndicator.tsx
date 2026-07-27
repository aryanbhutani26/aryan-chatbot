"use client";

// ── TypingIndicator ────────────────────────────────────────────────────────────
// WhatsApp-style animated three-dot "typing…" bubble.

import React from "react";

export default function TypingIndicator() {
  return (
    <div className="flex justify-start px-[4%] sm:px-[5%] lg:px-[7%] mb-1">
      <div className="bg-wa-bubble-incoming rounded-lg rounded-tl-none px-4 py-2 shadow-sm relative bubble-tail-incoming">
        <div className="flex items-center gap-1.5">
          <span className="typing-dot w-[7px] h-[7px] rounded-full bg-wa-text-secondary inline-block" />
          <span className="typing-dot w-[7px] h-[7px] rounded-full bg-wa-text-secondary inline-block" />
          <span className="typing-dot w-[7px] h-[7px] rounded-full bg-wa-text-secondary inline-block" />
        </div>
      </div>
    </div>
  );
}
