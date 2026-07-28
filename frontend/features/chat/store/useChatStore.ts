// ── Zustand Chat Store ─────────────────────────────────────────────────────────
// Owns: messages array, current conversation ID, loading/typing state.
// Communicates with backend exclusively through lib/api/client.

import { create } from "zustand";
import { v4 as uuidv4 } from "uuid";
import type { Message } from "@/types";
import { sendMessageStream, fetchConversation } from "@/lib/api/client";

interface ChatState {
  // Data
  messages: Message[];
  conversationId: string | null;
  isTyping: boolean;
  isSending: boolean;
  error: string | null;

  // Actions
  sendMessage: (content: string) => Promise<void>;
  loadConversation: (conversationId: string) => Promise<void>;
  clearChat: () => void;
  setError: (error: string | null) => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  conversationId: null,
  isTyping: false,
  isSending: false,
  error: null,

  sendMessage: async (content: string) => {
    const { conversationId, messages } = get();

    // Create user message optimistically
    const userMessage: Message = {
      id: uuidv4(),
      conversation_id: conversationId || "",
      role: "user",
      content,
      created_at: new Date().toISOString(),
    };

    // Create placeholder for assistant response
    const assistantMessageId = uuidv4();
    const assistantMessage: Message = {
      id: assistantMessageId,
      conversation_id: conversationId || "",
      role: "assistant",
      content: "",
      created_at: new Date().toISOString(),
    };

    set({
      messages: [...messages, userMessage, assistantMessage],
      isSending: true,
      isTyping: true,
      error: null,
    });

    try {
      await sendMessageStream(
        {
          user_message: content,
          conversation_id: conversationId,
        },
        {
          onToken: (token: string) => {
            set((state) => ({
              messages: state.messages.map((m) =>
                m.id === assistantMessageId
                  ? { ...m, content: m.content + token }
                  : m
              ),
            }));
          },
          onDone: (newConversationId: string) => {
            set({
              conversationId: newConversationId,
              isTyping: false,
              isSending: false,
            });
          },
          onError: (error: string) => {
            set((state) => ({
              // Remove the empty assistant message on error
              messages: state.messages.filter((m) => m.id !== assistantMessageId),
              isTyping: false,
              isSending: false,
              error,
            }));
          },
        }
      );
    } catch (err) {
      set((state) => ({
        messages: state.messages.filter((m) => m.id !== assistantMessageId),
        isTyping: false,
        isSending: false,
        error: err instanceof Error ? err.message : "Something went wrong",
      }));
    }
  },

  loadConversation: async (conversationId: string) => {
    set({ isSending: true, error: null });
    try {
      const conversation = await fetchConversation(conversationId);
      set({
        messages: conversation.messages,
        conversationId: conversation.id,
        isSending: false,
      });
    } catch (err) {
      set({
        isSending: false,
        error: err instanceof Error ? err.message : "Failed to load conversation",
      });
    }
  },

  clearChat: () =>
    set({
      messages: [],
      conversationId: null,
      isTyping: false,
      isSending: false,
      error: null,
    }),

  setError: (error) => set({ error }),
}));
