// ── API Constants ──────────────────────────────────────────────────────────────

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const API_V1 = `${API_BASE_URL}/api/v1`;

// ── Endpoints ──────────────────────────────────────────────────────────────────

export const ENDPOINTS = {
  chat: `${API_V1}/chat`,
  chatStream: `${API_V1}/chat/stream`,
  conversations: `${API_V1}/conversations`,
  memories: `${API_V1}/memories`,
  memoriesSearch: `${API_V1}/memories/search`,
  reflections: `${API_V1}/reflections`,
  reflectionsGenerate: `${API_V1}/reflections/generate`,
  health: `${API_V1}/health`,
  dashboard: `${API_V1}/dashboard`,
} as const;

// ── Dev Dashboard ─────────────────────────────────────────────────────────────

export const DEV_DASHBOARD_KEY =
  process.env.NEXT_PUBLIC_DEV_DASHBOARD_KEY || "secret123";

// ── App Metadata ───────────────────────────────────────────────────────────────

export const APP_NAME = "Sanju";
export const APP_DESCRIPTION =
  "A personal companion that remembers, listens, and cares.";

// ── Contact Display (the AI persona) ───────────────────────────────────────────

export const CONTACT = {
  name: "Papa",
  status: "Always here for you",
  avatarFallback: "P",
} as const;

// ── Memory Categories ──────────────────────────────────────────────────────────

export const MEMORY_CATEGORIES = [
  "Identity",
  "Preference",
  "Goal",
  "Emotional",
  "Relationship",
  "Reflection",
] as const;

export type MemoryCategoryValue = (typeof MEMORY_CATEGORIES)[number];
