"use client";

import React from "react";
import { CONTACT } from "@/lib/constants";
import { ComposeIcon, MenuIcon } from "@/components/icons/WhatsAppIcons";

interface SidebarHeaderProps {
  onNewChat: () => void;
  onMenuClick: () => void;
}

export default function SidebarHeader({ onNewChat, onMenuClick }: SidebarHeaderProps) {
  return (
    <header className="flex items-center bg-wa-bg-header px-4 py-2.5 select-none">
      {/* User avatar */}
      <div className="flex-shrink-0 w-10 h-10 rounded-full bg-wa-green-light/30 flex items-center justify-center mr-3">
        <span className="text-white text-lg font-semibold leading-none">
          {CONTACT.avatarFallback}
        </span>
      </div>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Actions */}
      <div className="flex items-center gap-5">
        <button
          type="button"
          aria-label="New chat"
          onClick={onNewChat}
          className="p-1 rounded-full hover:bg-white/10 transition-colors cursor-pointer"
        >
          <ComposeIcon className="text-wa-text-header" size={22} />
        </button>
        <button
          type="button"
          aria-label="Menu"
          onClick={onMenuClick}
          className="p-1 rounded-full hover:bg-white/10 transition-colors cursor-pointer relative"
        >
          <MenuIcon className="text-wa-text-header" size={22} />
        </button>
      </div>
    </header>
  );
}
