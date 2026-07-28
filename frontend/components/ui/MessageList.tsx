"use client";

// ── MessageList ────────────────────────────────────────────────────────────────
// Scrollable container that renders all messages and handles auto-scroll.
// Shows an empty state when there are no messages.

import React, { useRef, useEffect } from "react";
import MessageBubble from "@/components/ui/MessageBubble";
import TypingIndicator from "@/components/ui/TypingIndicator";
import EmptyState from "@/components/ui/EmptyState";
import type { Message } from "@/types";

interface MessageListProps {
  messages: Message[];
  isTyping: boolean;
}

export default function MessageList({ messages, isTyping }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change or typing starts
  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, isTyping]);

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
      className="flex-1 wa-chat-bg overflow-y-auto scrollbar-thin py-5"
    >
      {/* Date separator (simplified — single session view) */}
      <div className="flex justify-center mb-3 mt-1">
        <span className="bg-white/90 text-wa-text-secondary text-[12.5px] px-3 py-1 rounded-lg shadow-sm">
          Today
        </span>
      </div>

      {/* Messages */}
      {messages.map((message, index) => {
        // Show tail on first message or when sender changes
        const prevMessage = index > 0 ? messages[index - 1] : null;
        const showTail = !prevMessage || prevMessage.role !== message.role;

        return (
          <React.Fragment key={message.id}>
            {/* Add spacing between sender groups */}
            {showTail && index > 0 && <div className="h-2" />}
            <MessageBubble
              message={message}
              showTail={showTail}
            />
          </React.Fragment>
        );
      })}

      {/* Typing indicator (only while streaming AND assistant content is empty) */}
      {isTyping && messages.length > 0 && messages[messages.length - 1]?.content === "" && (
        <>
          <div className="h-2" />
          <TypingIndicator />
        </>
      )}

      {/* Invisible anchor for auto-scroll */}
      <div ref={bottomRef} className="h-1" />
    </div>
  );
}
