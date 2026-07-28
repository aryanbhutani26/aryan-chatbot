"use client";

// ── Chat Page ──────────────────────────────────────────────────────────────────
// Main (and only) page for Phase 1.
// Composes ChatHeader + MessageList + ChatInput into a full-height WhatsApp-like layout.
// Desktop: centered column with max-width (WhatsApp Web style).
// Mobile: full-screen edge-to-edge.

import React, { useCallback, useState } from "react";
import { AnimatePresence } from "framer-motion";
import ChatHeader from "@/components/ui/ChatHeader";
import MessageList from "@/components/ui/MessageList";
import ChatInput from "@/components/ui/ChatInput";
import ConversationList from "@/components/ui/ConversationList";
import { useChatStore } from "@/features/chat/store/useChatStore";

export default function ChatPage() {
  const messages = useChatStore((s) => s.messages);
  const isTyping = useChatStore((s) => s.isTyping);
  const isSending = useChatStore((s) => s.isSending);
  const error = useChatStore((s) => s.error);
  const sendMessage = useChatStore((s) => s.sendMessage);
  const loadConversation = useChatStore((s) => s.loadConversation);
  const setError = useChatStore((s) => s.setError);

  const [showConversations, setShowConversations] = useState(false);

  const handleSend = useCallback(
    (content: string) => {
      sendMessage(content);
    },
    [sendMessage]
  );

  const handleSelectConversation = useCallback(
    (conversationId: string) => {
      loadConversation(conversationId);
    },
    [loadConversation]
  );

  return (
    <main className="h-full flex items-center justify-center bg-wa-bg-app">
      {/* WhatsApp Web-style container: centered, maxed, full-height on mobile */}
      <div className="relative w-full h-full lg:max-w-[900px] xl:max-w-[1050px] flex flex-col shadow-2xl lg:rounded-none overflow-hidden bg-wa-bg-panel">
        {/* Header */}
        <ChatHeader
          onSearchClick={() => setShowConversations(true)}
        />

        {/* Error banner */}
        <AnimatePresence>
          {error && (
            <div className="bg-red-50 border-b border-red-200 px-4 py-2 flex items-center justify-between text-sm text-red-700 z-10">
              <span>{error}</span>
              <button
                type="button"
                onClick={() => setError(null)}
                className="ml-3 text-red-500 hover:text-red-700 font-medium cursor-pointer"
              >
                Dismiss
              </button>
            </div>
          )}
        </AnimatePresence>

        {/* Message list (fills remaining space) */}
        <MessageList messages={messages} isTyping={isTyping} />

        {/* Input bar (permanent bottom) */}
        <ChatInput onSend={handleSend} disabled={isSending} />

        {/* Conversation list overlay */}
        <AnimatePresence>
          {showConversations && (
            <ConversationList
              onSelect={handleSelectConversation}
              onClose={() => setShowConversations(false)}
            />
          )}
        </AnimatePresence>
      </div>
    </main>
  );
}
