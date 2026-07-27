"use client";

import React, { useState, useMemo } from "react";
import { AnimatePresence } from "framer-motion";
import SidebarHeader from "./SidebarHeader";
import ConversationItem from "./ConversationItem";
import { SearchIcon } from "@/components/icons/WhatsAppIcons";
import { useConversationStore } from "@/features/conversation/store/useConversationStore";
import type { Conversation } from "@/types";

interface ConversationSidebarProps {
  onNewChat: () => void;
  onMenuClick: () => void;
  onSelectConversation: (id: string) => void;
  onDeleteConversation: (id: string) => void;
  activeConversationId: string | null;
}

export default function ConversationSidebar({
  onNewChat,
  onMenuClick,
  onSelectConversation,
  onDeleteConversation,
  activeConversationId,
}: ConversationSidebarProps) {
  const conversations = useConversationStore((s) => s.conversations);
  const isLoading = useConversationStore((s) => s.isLoading);
  const [searchQuery, setSearchQuery] = useState("");

  const filtered = useMemo(() => {
    if (!searchQuery.trim()) return conversations;
    const q = searchQuery.toLowerCase();
    return conversations.filter(
      (c) =>
        c.title?.toLowerCase().includes(q) ||
        c.summary?.toLowerCase().includes(q)
    );
  }, [conversations, searchQuery]);

  const getLastMessage = (conv: Conversation): string | undefined => {
    if (conv.messages && conv.messages.length > 0) {
      return conv.messages[conv.messages.length - 1].content;
    }
    return conv.summary || undefined;
  };

  return (
    <div className="flex flex-col h-full bg-wa-bg-panel">
      {/* Header */}
      <SidebarHeader onNewChat={onNewChat} onMenuClick={onMenuClick} />

      {/* Search bar */}
      <div className="px-2.5 py-1.5 bg-white border-b border-wa-border">
        <div className="flex items-center bg-[#F0F2F5] rounded-lg px-3 py-1.5">
          <SearchIcon className="text-wa-text-secondary flex-shrink-0" size={16} />
          <input
            type="text"
            placeholder="Search or start new chat"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="flex-1 bg-transparent ml-4 text-[14px] text-wa-text-primary outline-none placeholder:text-wa-text-secondary/60"
          />
        </div>
      </div>

      {/* Conversation list */}
      <div className="flex-1 overflow-y-auto scrollbar-thin">
        {isLoading && conversations.length === 0 ? (
          // Loading skeleton
          <div className="px-3 py-2">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="flex items-center gap-3 py-3">
                <div className="w-[49px] h-[49px] rounded-full bg-gray-200 animate-pulse" />
                <div className="flex-1">
                  <div className="h-3 bg-gray-200 rounded animate-pulse w-3/4 mb-2" />
                  <div className="h-3 bg-gray-100 rounded animate-pulse w-1/2" />
                </div>
              </div>
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 px-6 text-center">
            <p className="text-wa-text-secondary text-[14px]">
              {searchQuery ? "No conversations found" : "No conversations yet"}
            </p>
            {!searchQuery && (
              <p className="text-wa-text-secondary/60 text-[13px] mt-1">
                Start a new chat with Papa
              </p>
            )}
          </div>
        ) : (
          <AnimatePresence mode="popLayout">
            {filtered.map((conv) => (
              <ConversationItem
                key={conv.id}
                id={conv.id}
                title={conv.title}
                lastMessage={getLastMessage(conv)}
                updatedAt={conv.updated_at}
                isActive={conv.id === activeConversationId}
                onClick={() => onSelectConversation(conv.id)}
                onDelete={() => onDeleteConversation(conv.id)}
              />
            ))}
          </AnimatePresence>
        )}
      </div>
    </div>
  );
}
