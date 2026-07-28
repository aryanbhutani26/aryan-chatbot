"use client";

// ── ChatHeader ─────────────────────────────────────────────────────────────────
// WhatsApp-style top bar with avatar, contact name, status, and action icons.

import React from "react";
import { CONTACT } from "@/lib/constants";
import { SearchIcon, MenuIcon } from "@/components/icons/WhatsAppIcons";

interface ChatHeaderProps {
  onMenuClick?: () => void;
  onSearchClick?: () => void;
}

export default function ChatHeader({ onMenuClick, onSearchClick }: ChatHeaderProps) {
  return (
    <header className="flex items-center bg-wa-bg-header px-3 py-2 shadow-sm z-10 select-none"
      style={{ minHeight: "var(--header-height)" }}
    >
      {/* Avatar */}
      <div className="flex-shrink-0 w-10 h-10 rounded-full bg-wa-green-secondary flex items-center justify-center mr-3">
        <span className="text-wa-text-light text-lg font-semibold leading-none">
          {CONTACT.avatarFallback}
        </span>
      </div>

      {/* Contact info */}
      <div className="flex-1 min-w-0">
        <h1 className="text-wa-text-header text-[17px] font-medium leading-tight truncate">
          {CONTACT.name}
        </h1>
        <p className="text-[13px] leading-tight truncate" style={{ color: "rgba(255,255,255,0.7)" }}>
          {CONTACT.status}
        </p>
      </div>

      {/* Actions */}
      <div className="flex items-center gap-4 ml-2">
        <button
          type="button"
          aria-label="Search"
          onClick={onSearchClick}
          className="p-1.5 rounded-full hover:bg-white/10 transition-colors cursor-pointer"
        >
          <SearchIcon className="text-wa-text-header opacity-80" size={20} />
        </button>
        <button
          type="button"
          aria-label="Menu"
          onClick={onMenuClick}
          className="p-1.5 rounded-full hover:bg-white/10 transition-colors cursor-pointer"
        >
          <MenuIcon className="text-wa-text-header opacity-80" size={20} />
        </button>
      </div>
    </header>
  );
}
