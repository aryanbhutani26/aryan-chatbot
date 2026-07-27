"use client";

// ── MessageBubble ──────────────────────────────────────────────────────────────
// Renders a single message with WhatsApp-style alignment, colors, tail, and timestamp.

import React from "react";
import { motion } from "framer-motion";
import { CheckIcon } from "@/components/icons/WhatsAppIcons";
import type { Message } from "@/types";

interface MessageBubbleProps {
  message: Message;
  showTail?: boolean;
}

function formatTime(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export default function MessageBubble({ message, showTail = false }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2, ease: "easeOut" }}
      className={`flex ${isUser ? "justify-end" : "justify-start"} px-[5%] sm:px-[8%] lg:px-[12%] mb-[2px]`}
    >
      <div
        className={`
          relative max-w-[85%] sm:max-w-[75%] lg:max-w-[65%]
          rounded-lg px-2.5 py-1.5 shadow-sm
          ${isUser
            ? `bg-wa-bubble-outgoing rounded-tr-none ${showTail ? "bubble-tail-outgoing" : ""}`
            : `bg-wa-bubble-incoming rounded-tl-none ${showTail ? "bubble-tail-incoming" : ""}`
          }
        `}
      >
        {/* Message text */}
        <span className="text-wa-text-primary text-[14.2px] leading-[19px] whitespace-pre-wrap break-words">
          {message.content}
        </span>

        {/* Timestamp + check marks */}
        <span className="float-right ml-2 mt-1 flex items-center gap-0.5 translate-y-[2px]">
          <span className="text-[11px] text-wa-text-timestamp leading-none">
            {formatTime(message.created_at)}
          </span>
          {isUser && (
            <CheckIcon size={16} className="text-[#53bdeb] ml-0.5" />
          )}
        </span>
      </div>
    </motion.div>
  );
}
