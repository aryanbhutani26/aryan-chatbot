// ── API Client ─────────────────────────────────────────────────────────────────
// Thin wrapper around fetch. All API calls go through this module.

import { ENDPOINTS } from "@/lib/constants";
import type {
  ChatRequest,
  ChatResponse,
  Conversation,
  StreamToken,
  Memory,
  Reflection,
  HealthStatus,
} from "@/types";

/**
 * Send a chat message and receive a full (non-streamed) response.
 */
export async function sendMessage(body: ChatRequest): Promise<ChatResponse> {
  const res = await fetch(ENDPOINTS.chat, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err?.error?.message || "Failed to send message");
  }

  return res.json();
}

/**
 * Send a chat message and stream the response token-by-token via SSE.
 * Calls `onToken` for each chunk, `onDone` when complete, and `onError` on failure.
 */
export async function sendMessageStream(
  body: ChatRequest,
  callbacks: {
    onToken: (token: string) => void;
    onDone: (conversationId: string) => void;
    onError: (error: string) => void;
  }
): Promise<void> {
  const res = await fetch(ENDPOINTS.chatStream, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    callbacks.onError(err?.error?.message || "Stream failed");
    return;
  }

  const reader = res.body?.getReader();
  if (!reader) {
    callbacks.onError("No response body");
    return;
  }

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    // Keep the last potentially-incomplete line in the buffer
    buffer = lines.pop() || "";

    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data: ")) continue;

      try {
        const data: StreamToken = JSON.parse(trimmed.slice(6));

        if (data.error) {
          callbacks.onError(data.error);
          return;
        }

        if (data.token) {
          callbacks.onToken(data.token);
        }

        if (data.done && data.conversation_id) {
          callbacks.onDone(data.conversation_id);
          return;
        }
      } catch {
        // Skip malformed lines
      }
    }
  }
}

// ── Conversation endpoints ─────────────────────────────────────────────────────

/**
 * Fetch all conversations, ordered by most recently updated.
 */
export async function fetchConversations(): Promise<Conversation[]> {
  const res = await fetch(`${ENDPOINTS.conversations}?limit=50&offset=0`);
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}

/**
 * Fetch a single conversation with all its messages.
 */
export async function fetchConversation(id: string): Promise<Conversation> {
  const res = await fetch(`${ENDPOINTS.conversations}/${id}`);
  if (!res.ok) throw new Error("Failed to fetch conversation");
  return res.json();
}

/**
 * Delete a conversation and all its messages.
 */
export async function deleteConversation(id: string): Promise<void> {
  const res = await fetch(`${ENDPOINTS.conversations}/${id}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to delete conversation");
}

// ── Memory endpoints ───────────────────────────────────────────────────────────

/**
 * Fetch all memories, optionally filtered by category.
 */
export async function fetchMemories(
  category?: string
): Promise<Memory[]> {
  const params = new URLSearchParams();
  if (category) params.set("category", category);
  params.set("limit", "200");
  params.set("offset", "0");

  const res = await fetch(`${ENDPOINTS.memories}?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to fetch memories");
  return res.json();
}

/**
 * Search memories using semantic similarity.
 */
export async function searchMemories(
  query: string,
  limit: number = 5
): Promise<Memory[]> {
  const params = new URLSearchParams({ q: query, limit: String(limit) });
  const res = await fetch(`${ENDPOINTS.memoriesSearch}?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to search memories");
  return res.json();
}

// ── Reflection endpoints ───────────────────────────────────────────────────────

/**
 * Fetch all reflection summaries.
 */
export async function fetchReflections(): Promise<Reflection[]> {
  const res = await fetch(`${ENDPOINTS.reflections}?limit=50&offset=0`);
  if (!res.ok) throw new Error("Failed to fetch reflections");
  return res.json();
}

/**
 * Trigger generation of a new reflection.
 */
export async function triggerReflection(): Promise<{ status: string }> {
  const res = await fetch(ENDPOINTS.reflectionsGenerate, { method: "POST" });
  if (!res.ok) throw new Error("Failed to trigger reflection");
  return res.json();
}

// ── Health endpoint ────────────────────────────────────────────────────────────

/**
 * Check backend health status.
 */
export async function checkHealth(): Promise<HealthStatus> {
  const res = await fetch(ENDPOINTS.health);
  if (!res.ok) throw new Error("Health check failed");
  return res.json();
}
