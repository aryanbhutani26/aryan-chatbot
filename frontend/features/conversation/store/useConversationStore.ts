// ── Zustand Conversation Store ─────────────────────────────────────────────────
// Owns: conversation list, active conversation, sidebar/panel visibility state.

import { create } from "zustand";
import type { Conversation } from "@/types";
import {
  fetchConversations,
  fetchConversation,
  deleteConversation,
} from "@/lib/api/client";

type PanelView = "none" | "memories" | "reflections";

interface ConversationState {
  // Data
  conversations: Conversation[];
  activeConversationId: string | null;
  isLoading: boolean;
  error: string | null;

  // UI state
  sidebarOpen: boolean;
  activePanel: PanelView;

  // Actions
  loadConversations: () => Promise<void>;
  selectConversation: (id: string) => Promise<void>;
  deleteConversationById: (id: string) => Promise<void>;
  createNewChat: () => void;
  toggleSidebar: () => void;
  setSidebarOpen: (open: boolean) => void;
  openPanel: (panel: PanelView) => void;
  closePanel: () => void;
}

export const useConversationStore = create<ConversationState>((set, get) => ({
  conversations: [],
  activeConversationId: null,
  isLoading: false,
  error: null,
  sidebarOpen: true,
  activePanel: "none",

  loadConversations: async () => {
    set({ isLoading: true, error: null });
    try {
      const conversations = await fetchConversations();
      set({ conversations, isLoading: false });
    } catch (err) {
      set({
        isLoading: false,
        error: err instanceof Error ? err.message : "Failed to load conversations",
      });
    }
  },

  selectConversation: async (id: string) => {
    const { activeConversationId } = get();
    if (activeConversationId === id) return;

    set({ isLoading: true, error: null, activeConversationId: id, activePanel: "none" });
    try {
      const conversation = await fetchConversation(id);
      // Update conversation in list
      set((state) => ({
        conversations: state.conversations.map((c) =>
          c.id === id ? conversation : c
        ),
        isLoading: false,
      }));
    } catch (err) {
      set({
        isLoading: false,
        error: err instanceof Error ? err.message : "Failed to load conversation",
      });
    }
  },

  deleteConversationById: async (id: string) => {
    try {
      await deleteConversation(id);
      set((state) => {
        const nextConversations = state.conversations.filter((c) => c.id !== id);
        const nextActive =
          state.activeConversationId === id ? null : state.activeConversationId;
        return {
          conversations: nextConversations,
          activeConversationId: nextActive,
        };
      });
    } catch (err) {
      set({
        error: err instanceof Error ? err.message : "Failed to delete conversation",
      });
    }
  },

  createNewChat: () => {
    set({ activeConversationId: null, activePanel: "none", sidebarOpen: false });
  },

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  setSidebarOpen: (open: boolean) => set({ sidebarOpen: open }),

  openPanel: (panel: PanelView) => set({ activePanel: panel, sidebarOpen: false }),

  closePanel: () => set({ activePanel: "none" }),
}));
