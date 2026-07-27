"use client";

// ── ChatInput ──────────────────────────────────────────────────────────────────
// WhatsApp-style bottom input bar with emoji, attachment, text field, and send/mic button.
// Permanent bottom bar, matches WhatsApp mobile layout.

import React, { useState, useRef, useCallback, useEffect } from "react";
import { EmojiIcon, AttachIcon, SendIcon, MicIcon } from "@/components/icons/WhatsAppIcons";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled = false }: ChatInputProps) {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const hasText = text.trim().length > 0;

  // Auto-resize textarea
  const adjustHeight = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }, []);

  useEffect(() => {
    adjustHeight();
  }, [text, adjustHeight]);

  const handleSubmit = useCallback(() => {
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");
    // Reset height
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  }, [text, disabled, onSend]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleSubmit();
      }
    },
    [handleSubmit]
  );

  return (
    <div className="flex items-end gap-1.5 bg-wa-bg-input px-2 py-1.5 sm:px-3 sm:py-2 border-t border-wa-border z-10"
      style={{ minHeight: "var(--input-area-height)" }}
    >
      {/* Emoji button */}
      <button
        type="button"
        aria-label="Emoji"
        className="flex-shrink-0 p-2 rounded-full hover:bg-black/5 transition-colors cursor-pointer self-end mb-0.5"
      >
        <EmojiIcon className="text-wa-text-secondary" size={24} />
      </button>

      {/* Attach button */}
      <button
        type="button"
        aria-label="Attach"
        className="flex-shrink-0 p-2 rounded-full hover:bg-black/5 transition-colors cursor-pointer self-end mb-0.5 hidden sm:flex"
      >
        <AttachIcon className="text-wa-text-secondary" size={24} />
      </button>

      {/* Text input */}
      <div className="flex-1 bg-white rounded-3xl px-4 py-2 border border-wa-border shadow-sm min-h-[42px] flex items-center">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type a message"
          rows={1}
          disabled={disabled}
          className="w-full text-wa-text-primary text-[15px] leading-[20px] resize-none bg-transparent outline-none placeholder:text-wa-text-secondary/60 max-h-[120px] scrollbar-hide"
          aria-label="Message input"
        />
      </div>

      {/* Send / Mic button */}
      <button
        type="button"
        aria-label={hasText ? "Send message" : "Voice message"}
        onClick={hasText ? handleSubmit : undefined}
        disabled={hasText ? disabled : false}
        className="flex-shrink-0 w-[48px] h-[48px] rounded-full bg-wa-green-teal flex items-center justify-center
          hover:bg-wa-green-secondary transition-colors cursor-pointer self-end
          disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
      >
        {hasText ? (
          <SendIcon className="text-white" size={20} />
        ) : (
          <MicIcon className="text-white" size={20} />
        )}
      </button>
    </div>
  );
}
