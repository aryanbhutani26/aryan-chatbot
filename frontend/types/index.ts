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
  detected_emotion?: string | null;
  conversation_goal?: string | null;
  node_timings?: Record<string, number>;
  input_warnings?: string[];
}

export interface StreamToken {
  token?: string;
  done?: boolean;
  conversation_id?: string;
  error?: string;
}

export interface Memory {
  id: string;
  category: string;
  content: string;
  importance: number;
  emotion?: string | null;
  confidence?: number;
  status?: string;
  created_at: string;
  updated_at: string;
  last_referenced_at: string | null;
}

export interface Reflection {
  id: string;
  summary: string;
  reflection_type?: string;
  generated_at: string;
}

export interface TimelineEvent {
  id: string;
  event_type: string;
  title: string;
  description: string;
  person_involved?: string | null;
  event_date?: string | null;
  importance: number;
  emotion?: string | null;
  created_at: string;
}

export interface HealthStatus {
  status: string;
  database?: boolean | null;
  vectorstore?: boolean | null;
  llm?: boolean | null;
}

export interface DeveloperState {
  conversation_id?: string | null;
  detected_emotion?: string | null;
  conversation_goal?: string | null;
  message_count: number;
  active_memory_count: number;
  total_memory_count: number;
  reflection_count: number;
  latest_reflection?: string | null;
  timeline_event_count: number;
  recent_timeline_events: Record<string, unknown>[];
}

export interface MemoryStats {
  active: number;
  superseded: number;
  archived: number;
  total: number;
  by_category: Record<string, number>;
}

export interface GraphInfo {
  nodes: string[];
  edges: { source: string; target: string }[];
  config: Record<string, number | boolean>;
}

export interface DashboardConversation {
  id: string;
  title: string | null;
  current_emotion: string | null;
  conversation_goal: string | null;
  message_count: number;
  created_at: string;
  updated_at: string;
}
