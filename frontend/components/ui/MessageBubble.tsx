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

function renderContent(content: string): React.ReactNode {
  // Basic link detection + simple markdown (bold, italic, code)
  const urlRegex = /(https?:\/\/[^\s]+)/g;
  const parts = content.split(urlRegex);

  return parts.map((part, i) => {
    if (urlRegex.test(part)) {
      return (
        <a
          key={i}
          href={part}
          target="_blank"
          rel="noopener noreferrer"
          className="text-[#027EB5] hover:underline"
        >
          {part}
        </a>
      );
    }
    // Bold: *text*
    // Italic: _text_
    // Code: `text`
    const formatted = part
      .replace(/\*([^*]+)\*/g, '<strong>$1</strong>')
      .replace(/_([^_]+)_/g, '<em>$1</em>')
      .replace(/`([^`]+)`/g, '<code class="bg-black/5 px-1 rounded text-[13px]">$1</code>');

    if (formatted !== part) {
      return (
        <span
          key={i}
          dangerouslySetInnerHTML={{ __html: formatted }}
        />
      );
    }

    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

export default function MessageBubble({ message, showTail = false }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.15, ease: "easeOut" }}
      className={`flex ${isUser ? "justify-end" : "justify-start"} px-[4%] sm:px-[5%] lg:px-[7%] mb-[3px]`}
    >
      <div
        className={`
          relative max-w-[85%] sm:max-w-[75%] lg:max-w-[65%]
          rounded-lg px-[9px] pt-[6px] pb-[8px] shadow-sm
          
          ${isUser
            ? `bg-wa-bubble-outgoing rounded-tr-none ${showTail ? "bubble-tail-outgoing" : ""}`
            : `bg-wa-bubble-incoming rounded-tl-none ${showTail ? "bubble-tail-incoming" : ""}`
          }
        `}
      >
        {/* Message text */}
        <span className="text-wa-text-primary text-[14.2px] leading-[19px] whitespace-pre-wrap break-words">
          {renderContent(message.content)}
        </span>

        {/* Timestamp + check marks */}
        <span className="float-right ml-2 mt-1 flex items-center gap-0.5 translate-y-[2px]">
          <span className="text-[11px] text-wa-text-timestamp leading-none select-none">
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
