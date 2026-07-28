// ── Dashboard API Client ──────────────────────────────────────────────────────
// Fetch functions for the developer dashboard endpoints.

import { ENDPOINTS } from "@/lib/constants";
import type {
  DeveloperState,
  MemoryStats,
  GraphInfo,
  DashboardConversation,
} from "@/types";

const DASHBOARD = ENDPOINTS.dashboard;

/**
 * Fetch developer state for a specific conversation.
 */
export async function fetchDeveloperState(
  conversationId: string
): Promise<DeveloperState> {
  const res = await fetch(`${DASHBOARD}/state/${conversationId}`);
  if (!res.ok) throw new Error("Failed to fetch developer state");
  return res.json();
}

/**
 * Fetch graph metadata (nodes, edges, config).
 */
export async function fetchGraphInfo(): Promise<GraphInfo> {
  const res = await fetch(`${DASHBOARD}/graph-info`);
  if (!res.ok) throw new Error("Failed to fetch graph info");
  return res.json();
}

/**
 * Fetch aggregate memory statistics.
 */
export async function fetchMemoryStats(): Promise<MemoryStats> {
  const res = await fetch(`${DASHBOARD}/memory-stats`);
  if (!res.ok) throw new Error("Failed to fetch memory stats");
  return res.json();
}

/**
 * Fetch all conversations for the admin panel.
 */
export async function fetchConversations(): Promise<{
  total: number;
  conversations: DashboardConversation[];
}> {
  const res = await fetch(`${DASHBOARD}/conversations?limit=200`);
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}
