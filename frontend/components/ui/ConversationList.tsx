"use client";

// ── ConversationList ───────────────────────────────────────────────────────────
// Overlay panel showing past conversations fetched from the API.
// Tapping a conversation loads its messages into the chat.

import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { fetchConversations } from "@/lib/api/client";
import { SearchIcon } from "@/components/icons/WhatsAppIcons";
import type { Conversation } from "@/types";

interface ConversationListProps {
  onSelect: (conversationId: string) => void;
  onClose: () => void;
}

function formatDate(isoString: string): string {
  const date = new Date(isoString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffDays === 0) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }
  if (diffDays === 1) return "Yesterday";
  if (diffDays < 7) {
    return date.toLocaleDateString([], { weekday: "short" });
  }
  return date.toLocaleDateString([], {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

function getLastMessagePreview(conversation: Conversation): string {
  if (!conversation.messages || conversation.messages.length === 0) {
    return conversation.summary || "No messages";
  }
  const lastMsg = conversation.messages[conversation.messages.length - 1];
  const prefix = lastMsg.role === "assistant" ? "" : "You: ";
  const content = lastMsg.content.length > 55
    ? lastMsg.content.slice(0, 55) + "..."
    : lastMsg.content;
  return prefix + content;
}

export default function ConversationList({ onSelect, onClose }: ConversationListProps) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    let cancelled = false;

    fetchConversations()
      .then((data) => {
        if (!cancelled) {
          setConversations(data);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => { cancelled = true; };
  }, []);

  const filtered = conversations.filter((c) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    const title = (c.title || "").toLowerCase();
    const summary = (c.summary || "").toLowerCase();
    return title.includes(q) || summary.includes(q);
  });

  return (
    <motion.div
      initial={{ x: "-100%" }}
      animate={{ x: 0 }}
      exit={{ x: "-100%" }}
      transition={{ type: "tween", duration: 0.25 }}
      className="absolute inset-0 z-30 flex flex-col bg-wa-bg-panel"
    >
      {/* Header */}
      <header className="flex items-center bg-wa-bg-header px-3 py-2 shadow-sm z-10 select-none"
        style={{ minHeight: "var(--header-height)" }}
      >
        <button
          type="button"
          onClick={onClose}
          aria-label="Back"
          className="p-1.5 rounded-full hover:bg-white/10 transition-colors cursor-pointer mr-3"
        >
          <svg viewBox="0 0 24 24" width={20} height={20} fill="white">
            <path d="M12 4l1.4 1.4L7.8 11H20v2H7.8l5.6 5.6L12 20l-8-8 8-8z" />
          </svg>
        </button>
        <h1 className="text-wa-text-header text-[17px] font-medium leading-tight">
          Conversations
        </h1>
      </header>

      {/* Search bar */}
      <div className="flex items-center gap-2 px-3 py-2 bg-wa-bg-input border-b border-wa-border">
        <SearchIcon className="text-wa-text-secondary flex-shrink-0" size={18} />
        <input
          type="text"
          placeholder="Search conversations..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="flex-1 text-[15px] text-wa-text-primary bg-transparent outline-none placeholder:text-wa-text-secondary/60"
          autoFocus
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => setSearchQuery("")}
            className="text-wa-text-secondary text-sm cursor-pointer"
          >
            Clear
          </button>
        )}
      </div>

      {/* Conversation list */}
      <div className="flex-1 overflow-y-auto scrollbar-thin">
        {loading && (
          <div className="flex items-center justify-center py-12 text-wa-text-secondary text-[14px]">
            Loading conversations...
          </div>
        )}

        {error && (
          <div className="flex items-center justify-center py-12 text-red-500 text-[14px]">
            {error}
          </div>
        )}

        {!loading && !error && filtered.length === 0 && (
          <div className="flex items-center justify-center py-12 text-wa-text-secondary text-[14px]">
            {searchQuery ? "No matching conversations" : "No conversations yet"}
          </div>
        )}

        {!loading && !error && filtered.map((conversation) => (
          <button
            key={conversation.id}
            type="button"
            onClick={() => {
              onSelect(conversation.id);
              onClose();
            }}
            className="w-full flex items-center gap-3 px-4 py-3 hover:bg-wa-bg-input/60 transition-colors cursor-pointer text-left border-b border-wa-border/40"
          >
            {/* Avatar */}
            <div className="flex-shrink-0 w-12 h-12 rounded-full bg-wa-green-secondary/80 flex items-center justify-center">
              <span className="text-white text-lg font-semibold leading-none">
                {conversation.title ? conversation.title.charAt(0).toUpperCase() : "P"}
              </span>
            </div>

            {/* Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between">
                <span className="text-wa-text-primary text-[16px] font-medium truncate">
                  {conversation.title || "Untitled conversation"}
                </span>
                <span className="text-wa-text-secondary text-[12px] flex-shrink-0 ml-2">
                  {formatDate(conversation.updated_at)}
                </span>
              </div>
              <p className="text-wa-text-secondary text-[13px] leading-tight truncate mt-0.5">
                {getLastMessagePreview(conversation)}
              </p>
            </div>
          </button>
        ))}
      </div>
    </motion.div>
  );
}
