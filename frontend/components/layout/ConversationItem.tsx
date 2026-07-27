"use client";

import React, { useMemo } from "react";
import { motion } from "framer-motion";
import { CONTACT } from "@/lib/constants";

interface ConversationItemProps {
  id: string;
  title: string | null;
  lastMessage?: string;
  updatedAt: string;
  isActive: boolean;
  onClick: () => void;
  onDelete: () => void;
}

function formatConversationTime(isoString: string): string {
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
  return date.toLocaleDateString([], { month: "short", day: "numeric" });
}

function truncate(text: string, maxLen: number): string {
  if (text.length <= maxLen) return text;
  return text.slice(0, maxLen).trimEnd() + "...";
}

export default function ConversationItem({
  title,
  lastMessage,
  updatedAt,
  isActive,
  onClick,
  onDelete,
}: ConversationItemProps) {
  const displayTitle = title || CONTACT.name;
  const displayMessage = useMemo(
    () => truncate(lastMessage || "No messages yet", 45),
    [lastMessage]
  );

  return (
    <motion.div
      layout
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className={`group flex items-center gap-3 px-3 py-3 cursor-pointer transition-colors duration-150 border-b border-wa-border/50 ${
        isActive
          ? "bg-[#F0F2F5]"
          : "hover:bg-[#F5F6F6]"
      }`}
      onClick={onClick}
    >
      {/* Avatar */}
      <div className="flex-shrink-0 w-[49px] h-[49px] rounded-full bg-wa-green-secondary flex items-center justify-center">
        <span className="text-white text-lg font-medium leading-none">
          {displayTitle.charAt(0).toUpperCase()}
        </span>
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between">
          <h3 className="text-wa-text-primary text-[16px] font-normal leading-tight truncate">
            {displayTitle}
          </h3>
          <span className={`text-[12px] flex-shrink-0 ml-2 ${isActive ? "text-wa-green-teal" : "text-wa-text-secondary"}`}>
            {formatConversationTime(updatedAt)}
          </span>
        </div>
        <div className="flex items-center justify-between mt-0.5">
          <p className="text-wa-text-secondary text-[13px] leading-tight truncate">
            {displayMessage}
          </p>
          <button
            type="button"
            aria-label="Delete conversation"
            onClick={(e) => {
              e.stopPropagation();
              onDelete();
            }}
            className="flex-shrink-0 ml-2 p-1 rounded-full opacity-0 group-hover:opacity-100 hover:bg-black/5 transition-all cursor-pointer"
          >
            <svg viewBox="0 0 24 24" width={16} height={16} fill="#8696A0">
              <path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z" />
            </svg>
          </button>
        </div>
      </div>
    </motion.div>
  );
}
