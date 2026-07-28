"use client";

// ── ConversationsPanel ──────────────────────────────────────────────────────
// Lists all conversations with key metadata. Click a row to inspect it.

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchConversations } from "../api/dashboard-client";
import type { DashboardConversation } from "@/types";
import {
  Loader2Icon,
  AlertCircleIcon,
  MessageSquareIcon,
  RefreshCwIcon,
  EyeIcon,
} from "lucide-react";

const EMOTION_COLORS: Record<string, { bg: string; text: string; dot: string }> = {
  happy:        { bg: "bg-green-50",  text: "text-green-700",  dot: "bg-green-500" },
  excited:      { bg: "bg-yellow-50", text: "text-yellow-700", dot: "bg-yellow-500" },
  sad:          { bg: "bg-blue-50",   text: "text-blue-700",   dot: "bg-blue-500" },
  anxious:      { bg: "bg-orange-50", text: "text-orange-700", dot: "bg-orange-500" },
  stressed:     { bg: "bg-red-50",    text: "text-red-700",    dot: "bg-red-500" },
  angry:        { bg: "bg-red-50",    text: "text-red-700",    dot: "bg-red-500" },
  lonely:       { bg: "bg-purple-50", text: "text-purple-700", dot: "bg-purple-500" },
  confused:     { bg: "bg-amber-50",  text: "text-amber-700",  dot: "bg-amber-500" },
  grateful:     { bg: "bg-emerald-50",text: "text-emerald-700",dot: "bg-emerald-500" },
  overwhelmed:  { bg: "bg-rose-50",   text: "text-rose-700",   dot: "bg-rose-500" },
  proud:        { bg: "bg-teal-50",   text: "text-teal-700",   dot: "bg-teal-500" },
  disappointed: { bg: "bg-slate-50",  text: "text-slate-700",  dot: "bg-slate-500" },
  nostalgic:    { bg: "bg-violet-50", text: "text-violet-700", dot: "bg-violet-500" },
  neutral:      { bg: "bg-gray-50",   text: "text-gray-600",   dot: "bg-gray-400" },
};

function getEmotionStyle(emotion: string | null | undefined) {
  if (!emotion) return { bg: "bg-gray-50", text: "text-gray-500", dot: "bg-gray-400" };
  return EMOTION_COLORS[emotion] || { bg: "bg-gray-50", text: "text-gray-500", dot: "bg-gray-400" };
}

function formatRelativeTime(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60_000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(iso).toLocaleDateString();
}

interface ConversationsPanelProps {
  onSelectConversation: (id: string) => void;
}

export default function ConversationsPanel({
  onSelectConversation,
}: ConversationsPanelProps) {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["dev-conversations"],
    queryFn: fetchConversations,
    staleTime: 15_000,
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900 tracking-tight">
            Conversations
          </h2>
          <p className="text-sm text-gray-500 mt-1">
            Browse and inspect all chat sessions.
          </p>
        </div>
        <div className="flex items-center gap-2">
          {data && (
            <span className="text-xs font-medium text-gray-400 tabular-nums">
              {data.total} total
            </span>
          )}
          <button
            type="button"
            onClick={() => refetch()}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
            title="Refresh"
          >
            <RefreshCwIcon size={14} className="text-gray-400" />
          </button>
        </div>
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-gray-400">
          <Loader2Icon size={16} className="animate-spin" />
          Loading conversations...
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          <AlertCircleIcon size={18} className="text-red-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-red-800">Failed to load conversations</p>
            <p className="text-xs text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}

      {/* Table */}
      {data && data.conversations.length > 0 && (
        <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-100 bg-gray-50/50">
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    ID
                  </th>
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Title
                  </th>
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Emotion
                  </th>
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Goal
                  </th>
                  <th className="text-center px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Msgs
                  </th>
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Created
                  </th>
                  <th className="text-left px-4 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Updated
                  </th>
                  <th className="w-12 px-4 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {data.conversations.map((conv) => (
                  <ConversationRow
                    key={conv.id}
                    conv={conv}
                    onSelect={onSelectConversation}
                  />
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Empty state */}
      {data && data.conversations.length === 0 && (
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-gray-100 mb-4">
            <MessageSquareIcon size={24} className="text-gray-400" />
          </div>
          <p className="text-sm font-medium text-gray-500">No conversations yet</p>
          <p className="text-xs text-gray-400 mt-1">
            Conversations will appear here once the chatbot is used.
          </p>
        </div>
      )}
    </div>
  );
}

function ConversationRow({
  conv,
  onSelect,
}: {
  conv: DashboardConversation;
  onSelect: (id: string) => void;
}) {
  const emotion = getEmotionStyle(conv.current_emotion);

  return (
    <tr
      className="hover:bg-gray-50/80 transition-colors group cursor-pointer"
      onClick={() => onSelect(conv.id)}
    >
      <td className="px-4 py-3">
        <code className="text-[11px] font-mono text-gray-500 bg-gray-100 px-1.5 py-0.5 rounded">
          {conv.id.slice(0, 8)}
        </code>
      </td>
      <td className="px-4 py-3 font-medium text-gray-900 max-w-[200px] truncate">
        {conv.title || <span className="text-gray-400 italic">untitled</span>}
      </td>
      <td className="px-4 py-3">
        {conv.current_emotion ? (
          <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold ${emotion.bg} ${emotion.text}`}>
            <span className={`w-1.5 h-1.5 rounded-full ${emotion.dot}`} />
            {conv.current_emotion}
          </span>
        ) : (
          <span className="text-xs text-gray-400">—</span>
        )}
      </td>
      <td className="px-4 py-3 text-xs text-gray-600 capitalize max-w-[120px] truncate">
        {conv.conversation_goal || <span className="text-gray-400">—</span>}
      </td>
      <td className="px-4 py-3 text-center">
        <span className="inline-flex items-center justify-center min-w-[28px] h-7 rounded-full bg-gray-100 text-xs font-bold text-gray-700 tabular-nums">
          {conv.message_count}
        </span>
      </td>
      <td className="px-4 py-3 text-xs text-gray-500 tabular-nums">
        {formatRelativeTime(conv.created_at)}
      </td>
      <td className="px-4 py-3 text-xs text-gray-500 tabular-nums">
        {formatRelativeTime(conv.updated_at)}
      </td>
      <td className="px-4 py-3">
        <EyeIcon
          size={14}
          className="text-gray-300 group-hover:text-gray-600 transition-colors"
        />
      </td>
    </tr>
  );
}
