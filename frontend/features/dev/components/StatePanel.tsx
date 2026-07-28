"use client";

// ── StatePanel ────────────────────────────────────────────────────────────────
// Displays conversation state: emotion, goal, message count, timeline, reflection.

import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchDeveloperState } from "../api/dashboard-client";
import type { DeveloperState } from "@/types";
import {
  HeartIcon,
  TargetIcon,
  MessageSquareIcon,
  ClockIcon,
  BrainIcon,
  BookOpenIcon,
  Loader2Icon,
  SearchIcon,
  AlertCircleIcon,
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

const EVENT_TYPE_COLORS: Record<string, string> = {
  milestone: "bg-blue-100 text-blue-700",
  achievement: "bg-green-100 text-green-700",
  decision: "bg-purple-100 text-purple-700",
  conflict: "bg-red-100 text-red-700",
  loss: "bg-gray-100 text-gray-600",
  relationship_change: "bg-pink-100 text-pink-700",
  goal_set: "bg-amber-100 text-amber-700",
  goal_achieved: "bg-emerald-100 text-emerald-700",
};

export default function StatePanel({
  initialConversationId,
}: {
  initialConversationId?: string;
}) {
  const [conversationId, setConversationId] = useState(initialConversationId || "");
  const [submittedId, setSubmittedId] = useState(initialConversationId || "");

  useEffect(() => {
    if (initialConversationId) {
      setConversationId(initialConversationId);
      setSubmittedId(initialConversationId);
    }
  }, [initialConversationId]);

  const { data, isLoading, error } = useQuery<DeveloperState>({
    queryKey: ["dev-state", submittedId],
    queryFn: () => fetchDeveloperState(submittedId),
    enabled: !!submittedId,
    staleTime: 10_000,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (conversationId.trim()) setSubmittedId(conversationId.trim());
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-gray-900 tracking-tight">
          Conversation State
        </h2>
        <p className="text-sm text-gray-500 mt-1">
          Inspect emotion, goal, memories, and timeline for a conversation.
        </p>
      </div>

      {/* Search Bar */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <div className="relative flex-1">
          <SearchIcon
            size={16}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
          />
          <input
            type="text"
            value={conversationId}
            onChange={(e) => setConversationId(e.target.value)}
            placeholder="Paste conversation UUID..."
            className="w-full pl-9 pr-4 py-2.5 text-sm bg-white border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-gray-900 focus:border-transparent placeholder:text-gray-400 shadow-sm"
          />
        </div>
        <button
          type="submit"
          className="px-5 py-2.5 text-sm font-semibold text-white bg-gray-900 rounded-lg hover:bg-gray-800 active:bg-gray-950 transition-colors shadow-sm cursor-pointer"
        >
          Load
        </button>
      </form>

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-gray-400">
          <Loader2Icon size={16} className="animate-spin" />
          Loading state...
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          <AlertCircleIcon size={18} className="text-red-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-red-800">Failed to load state</p>
            <p className="text-xs text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}

      {/* Data */}
      {data && (
        <>
          {/* Primary Stat Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            <StatCard
              icon={HeartIcon}
              iconColor="text-pink-500"
              iconBg="bg-pink-50"
              label="Emotion"
            >
              {(() => {
                const s = getEmotionStyle(data.detected_emotion);
                return (
                  <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${s.bg} ${s.text}`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${s.dot}`} />
                    {data.detected_emotion || "—"}
                  </span>
                );
              })()}
            </StatCard>
            <StatCard
              icon={TargetIcon}
              iconColor="text-blue-500"
              iconBg="bg-blue-50"
              label="Goal"
            >
              <span className="text-base font-bold text-gray-900 capitalize">
                {data.conversation_goal || "—"}
              </span>
            </StatCard>
            <StatCard
              icon={MessageSquareIcon}
              iconColor="text-emerald-500"
              iconBg="bg-emerald-50"
              label="Messages"
            >
              <span className="text-base font-bold text-gray-900">
                {data.message_count}
              </span>
            </StatCard>
            <StatCard
              icon={ClockIcon}
              iconColor="text-amber-500"
              iconBg="bg-amber-50"
              label="Timeline Events"
            >
              <span className="text-base font-bold text-gray-900">
                {data.timeline_event_count}
              </span>
            </StatCard>
          </div>

          {/* Secondary Stat Cards */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-3">
            <StatCard
              icon={BrainIcon}
              iconColor="text-violet-500"
              iconBg="bg-violet-50"
              label="Active Memories"
            >
              <div className="flex items-baseline gap-1.5">
                <span className="text-base font-bold text-gray-900">
                  {data.active_memory_count}
                </span>
                <span className="text-xs text-gray-400">
                  / {data.total_memory_count} total
                </span>
              </div>
            </StatCard>
            <StatCard
              icon={BookOpenIcon}
              iconColor="text-indigo-500"
              iconBg="bg-indigo-50"
              label="Reflections"
            >
              <span className="text-base font-bold text-gray-900">
                {data.reflection_count}
              </span>
            </StatCard>
            <div className="border border-gray-200 rounded-xl bg-white p-4">
              <p className="text-xs font-medium text-gray-400 mb-1">
                Memory Fill
              </p>
              <div className="mt-2">
                <div className="flex items-end justify-between mb-1.5">
                  <span className="text-2xl font-bold text-gray-900">
                    {data.total_memory_count > 0
                      ? Math.round(
                          (data.active_memory_count / data.total_memory_count) *
                            100
                        )
                      : 0}
                    %
                  </span>
                  <span className="text-xs text-gray-400">active ratio</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2">
                  <div
                    className="bg-emerald-500 h-2 rounded-full transition-all duration-500"
                    style={{
                      width: `${
                        data.total_memory_count > 0
                          ? (data.active_memory_count /
                              data.total_memory_count) *
                            100
                          : 0
                      }%`,
                    }}
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Latest Reflection */}
          {data.latest_reflection && (
            <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
              <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                  Latest Reflection
                </h4>
              </div>
              <div className="px-5 py-4">
                <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap">
                  {data.latest_reflection}
                </p>
              </div>
            </div>
          )}

          {/* Timeline Events */}
          {data.recent_timeline_events.length > 0 && (
            <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
              <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                  Recent Timeline Events
                </h4>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-100">
                      <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                        Type
                      </th>
                      <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                        Title
                      </th>
                      <th className="text-center px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                        Importance
                      </th>
                      <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                        Date
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {data.recent_timeline_events.map((evt, i) => {
                      const e = evt as Record<string, unknown>;
                      const typeColor =
                        EVENT_TYPE_COLORS[String(e.event_type)] ||
                        "bg-gray-100 text-gray-600";
                      return (
                        <tr
                          key={i}
                          className="hover:bg-gray-50/50 transition-colors"
                        >
                          <td className="px-5 py-3">
                            <span
                              className={`inline-block px-2.5 py-1 rounded-md text-[11px] font-semibold ${typeColor}`}
                            >
                              {String(e.event_type)}
                            </span>
                          </td>
                          <td className="px-5 py-3 font-medium text-gray-900">
                            {String(e.title)}
                          </td>
                          <td className="px-5 py-3 text-center">
                            <span className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-gray-100 text-xs font-bold text-gray-700">
                              {String(e.importance)}
                            </span>
                          </td>
                          <td className="px-5 py-3 text-gray-500">
                            {e.event_date ? String(e.event_date) : "—"}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function StatCard({
  icon: Icon,
  iconColor,
  iconBg,
  label,
  children,
}: {
  icon: React.ElementType;
  iconColor: string;
  iconBg: string;
  label: string;
  children: React.ReactNode;
}) {
  return (
    <div className="border border-gray-200 rounded-xl bg-white p-4 hover:shadow-sm transition-shadow">
      <div className="flex items-center gap-2.5 mb-3">
        <div
          className={`w-8 h-8 rounded-lg flex items-center justify-center ${iconBg}`}
        >
          <Icon size={16} className={iconColor} />
        </div>
        <p className="text-xs font-medium text-gray-400">{label}</p>
      </div>
      {children}
    </div>
  );
}
