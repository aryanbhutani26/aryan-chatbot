// ── Global TypeScript types ────────────────────────────────────────────────────

export interface Message {
  id: string;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string | null;
  summary: string | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
}

export interface ChatRequest {
  user_message: string;
  conversation_id?: string | null;
}

export interface ChatResponse {
  conversation_id: string;
  assistant_response: string;
  extracted_memories: Record<string, unknown>[];
}

export interface StreamToken {
  token?: string;
  done?: boolean;
  conversation_id?: string;
  error?: string;
}

// ── Memory types ───────────────────────────────────────────────────────────────

export interface Memory {
  id: string;
  category: string;
  content: string;
  importance: number;
  created_at: string;
  updated_at: string;
  last_referenced_at: string | null;
}

// ── Reflection types ───────────────────────────────────────────────────────────

export interface Reflection {
  id: string;
  summary: string;
  generated_at: string;
}

// ── Health types ───────────────────────────────────────────────────────────────

export interface HealthStatus {
  status: "healthy" | "degraded";
  database: boolean | null;
  vectorstore: boolean | null;
  llm: boolean | null;
}
