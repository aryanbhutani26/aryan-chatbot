"use client";

// ── MessageList ────────────────────────────────────────────────────────────────
// Scrollable container that renders all messages and handles auto-scroll.
// Shows an empty state when there are no messages.

import React, { useRef, useEffect, useState, useCallback } from "react";
import { AnimatePresence } from "framer-motion";
import MessageBubble from "@/components/ui/MessageBubble";
import TypingIndicator from "@/components/ui/TypingIndicator";
import EmptyState from "@/components/ui/EmptyState";
import { ArrowDownIcon } from "@/components/icons/WhatsAppIcons";
import type { Message } from "@/types";

interface MessageListProps {
  messages: Message[];
  isTyping: boolean;
}

function getDateLabel(isoString: string): string {
  const date = new Date(isoString);
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const msgDate = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  const diffDays = Math.floor((today.getTime() - msgDate.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  return date.toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export default function MessageList({ messages, isTyping }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [showScrollBtn, setShowScrollBtn] = useState(false);

  // Auto-scroll to bottom when messages change or typing starts
  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, isTyping]);

  // Detect scroll position to show/hide scroll-to-bottom button
  const handleScroll = useCallback(() => {
    const container = containerRef.current;
    if (!container) return;
    const { scrollTop, scrollHeight, clientHeight } = container;
    const isNearBottom = scrollHeight - scrollTop - clientHeight < 100;
    setShowScrollBtn(!isNearBottom);
  }, []);

  const scrollToBottom = useCallback(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, []);

  if (messages.length === 0 && !isTyping) {
    return (
      <div className="flex-1 wa-chat-bg overflow-y-auto scrollbar-thin flex items-center justify-center">
        <EmptyState />
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      onScroll={handleScroll}
      className="flex-1 wa-chat-bg overflow-y-auto scrollbar-thin py-2 relative"
    >
      {/* Date separator */}
      <div className="flex justify-center mb-2 mt-1">
        <span className="bg-white/90 text-wa-text-secondary text-[12.5px] px-3 py-1 rounded-lg shadow-sm select-none">
          Today
        </span>
      </div>

      {/* Messages */}
      {messages.map((message, index) => {
        const prevMessage = index > 0 ? messages[index - 1] : null;
        const showTail = !prevMessage || prevMessage.role !== message.role;

        // Insert date separator when messages span multiple days
        const showDateSep =
          prevMessage &&
          new Date(message.created_at).toDateString() !==
            new Date(prevMessage.created_at).toDateString();

        return (
          <React.Fragment key={message.id}>
            {/* Date separator between days */}
            {showDateSep && (
              <div className="flex justify-center my-3">
                <span className="bg-white/90 text-wa-text-secondary text-[12.5px] px-3 py-1 rounded-lg shadow-sm select-none">
                  {getDateLabel(message.created_at)}
                </span>
              </div>
            )}
            {/* Spacing between sender groups */}
            {showTail && index > 0 && !showDateSep && <div className="h-[3px]" />}
            <MessageBubble message={message} showTail={showTail} />
          </React.Fragment>
        );
      })}

      {/* Typing indicator (only while streaming AND assistant content is empty) */}
      {isTyping && messages.length > 0 && messages[messages.length - 1]?.content === "" && (
        <>
          <div className="h-[3px]" />
          <TypingIndicator />
        </>
      )}

      {/* Invisible anchor for auto-scroll */}
      <div ref={bottomRef} className="h-1" />

      {/* Scroll to bottom button */}
      <AnimatePresence>
        {showScrollBtn && (
          <button
            type="button"
            aria-label="Scroll to bottom"
            onClick={scrollToBottom}
            className="scroll-bottom-btn sticky bottom-2 left-1/2 -translate-x-1/2 ml-auto mr-auto z-10
              w-10 h-10 rounded-full bg-white shadow-md border border-wa-border/50
              flex items-center justify-center hover:bg-gray-50 transition-colors cursor-pointer"
          >
            <ArrowDownIcon className="text-wa-text-secondary" size={22} />
          </button>
        )}
      </AnimatePresence>
    </div>
  );
}
