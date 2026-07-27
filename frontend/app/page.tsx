"use client";

// ── Chat Page ──────────────────────────────────────────────────────────────────
// WhatsApp Web-style layout: sidebar + chat panel on desktop, single column on mobile.

import React, { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence } from "framer-motion";
import ChatHeader from "@/components/ui/ChatHeader";
import MessageList from "@/components/ui/MessageList";
import ChatInput from "@/components/ui/ChatInput";
import ConversationSidebar from "@/components/layout/ConversationSidebar";
import MemoryPanel from "@/components/layout/MemoryPanel";
import ReflectionPanel from "@/components/layout/ReflectionPanel";
import DropdownMenu from "@/components/ui/DropdownMenu";
import { useChatStore } from "@/features/chat/store/useChatStore";
import { useConversationStore } from "@/features/conversation/store/useConversationStore";
import { BrainIcon, MirrorIcon } from "@/components/icons/WhatsAppIcons";

export default function ChatPage() {
  const messages = useChatStore((s) => s.messages);
  const isTyping = useChatStore((s) => s.isTyping);
  const isSending = useChatStore((s) => s.isSending);
  const error = useChatStore((s) => s.error);
  const conversationId = useChatStore((s) => s.conversationId);
  const sendMessage = useChatStore((s) => s.sendMessage);
  const setError = useChatStore((s) => s.setError);
  const loadMessages = useChatStore((s) => s.loadMessages);
  const clearChat = useChatStore((s) => s.clearChat);

  const {
    activeConversationId,
    sidebarOpen,
    activePanel,
    loadConversations,
    selectConversation,
    deleteConversationById,
    createNewChat,
    setSidebarOpen,
    openPanel,
    closePanel,
  } = useConversationStore();

  const [menuOpen, setMenuOpen] = useState(false);
  const menuAnchorRef = useRef<HTMLButtonElement>(null);

  // Load conversations on mount
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  // When conversationId changes after sending, refresh the conversation list
  useEffect(() => {
    if (conversationId) {
      loadConversations();
    }
  }, [conversationId, loadConversations]);

  // When selecting a conversation, load its messages into the chat store
  const handleSelectConversation = useCallback(
    async (id: string) => {
      await selectConversation(id);
      const conv = useConversationStore.getState().conversations.find((c) => c.id === id);
      if (conv) {
        loadMessages(id, conv.messages);
      }
      // On mobile, close sidebar
      if (window.innerWidth < 1024) {
        setSidebarOpen(false);
      }
    },
    [selectConversation, loadMessages, setSidebarOpen]
  );

  const handleDeleteConversation = useCallback(
    async (id: string) => {
      await deleteConversationById(id);
      if (id === conversationId) {
        clearChat();
      }
      loadConversations();
    },
    [deleteConversationById, conversationId, clearChat, loadConversations]
  );

  const handleNewChat = useCallback(() => {
    createNewChat();
    clearChat();
    if (window.innerWidth < 1024) {
      setSidebarOpen(false);
    }
  }, [createNewChat, clearChat, setSidebarOpen]);

  const handleSend = useCallback(
    (content: string) => {
      sendMessage(content);
    },
    [sendMessage]
  );

  const handleBackToSidebar = useCallback(() => {
    setSidebarOpen(true);
    closePanel();
  }, [setSidebarOpen, closePanel]);

  const showSidebar = sidebarOpen || window.innerWidth >= 1024;

  const menuItems = [
    {
      label: "Memories",
      icon: <BrainIcon size={18} className="text-wa-text-secondary" />,
      onClick: () => openPanel("memories"),
    },
    {
      label: "Reflections",
      icon: <MirrorIcon size={18} className="text-wa-text-secondary" />,
      onClick: () => openPanel("reflections"),
    },
  ];

  return (
    <main className="h-full flex items-center justify-center bg-wa-bg-app">
      {/* WhatsApp Web-style container */}
      <div className="w-full h-full lg:max-w-[1400px] flex overflow-hidden bg-wa-bg-panel shadow-2xl">
        {/* ── Sidebar ──────────────────────────────────────────────── */}
        <div
          className={`
            ${showSidebar ? "flex" : "hidden"}
            lg:flex flex-col
            w-full lg:w-[30%] lg:min-w-[300px] lg:max-w-[440px]
            border-r border-wa-border
          `}
        >
          <ConversationSidebar
            onNewChat={handleNewChat}
            onMenuClick={() => setMenuOpen(true)}
            onSelectConversation={handleSelectConversation}
            onDeleteConversation={handleDeleteConversation}
            activeConversationId={activeConversationId}
          />
        </div>

        {/* ── Chat Panel ───────────────────────────────────────────── */}
        <div
          className={`
            ${showSidebar ? "hidden" : "flex"}
            lg:flex flex-col flex-1 min-w-0
            relative
          `}
        >
          {/* Header */}
          <ChatHeader
            onBack={handleBackToSidebar}
            showBackButton={!sidebarOpen}
            menuAnchorRef={menuAnchorRef}
            onMenuClick={() => setMenuOpen(true)}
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

          {/* Content area (messages or panels) */}
          <div className="flex-1 relative overflow-hidden">
            <AnimatePresence mode="wait">
              {activePanel === "memories" ? (
                <MemoryPanel key="memories" onClose={closePanel} />
              ) : activePanel === "reflections" ? (
                <ReflectionPanel key="reflections" onClose={closePanel} />
              ) : (
                <MessageList
                  key="messages"
                  messages={messages}
                  isTyping={isTyping}
                />
              )}
            </AnimatePresence>
          </div>

          {/* Input bar */}
          {activePanel === "none" && (
            <ChatInput onSend={handleSend} disabled={isSending} />
          )}
        </div>

        {/* ── Dropdown Menu ────────────────────────────────────────── */}
        <div className="relative">
          <DropdownMenu
            items={menuItems}
            isOpen={menuOpen}
            onClose={() => setMenuOpen(false)}
            anchorRef={menuAnchorRef}
          />
        </div>
      </div>
    </main>
  );
}
