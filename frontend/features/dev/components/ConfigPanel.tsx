"use client";

// ── ConfigPanel ───────────────────────────────────────────────────────────────
// Displays all backend configuration settings.

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchGraphInfo } from "../api/dashboard-client";
import type { GraphInfo } from "@/types";
import {
  Loader2Icon,
  AlertCircleIcon,
  SlidersIcon,
} from "lucide-react";

function categorize(key: string): string {
  if (key.includes("decay")) return "Memory Decay";
  if (key.includes("caring") || key.includes("self_critique")) return "Papa Habits";
  if (key.includes("emotion")) return "Emotional Consistency";
  if (key.includes("memory_retrieval") || key.includes("top_k") || key.includes("score_threshold"))
    return "Memory Retrieval";
  if (key.includes("reflection")) return "Reflection";
  return "General";
}

const CATEGORY_COLORS: Record<string, string> = {
  "Memory Decay": "bg-orange-50 text-orange-700 border-orange-200",
  "Papa Habits": "bg-purple-50 text-purple-700 border-purple-200",
  "Emotional Consistency": "bg-rose-50 text-rose-700 border-rose-200",
  "Memory Retrieval": "bg-blue-50 text-blue-700 border-blue-200",
  Reflection: "bg-teal-50 text-teal-700 border-teal-200",
  General: "bg-gray-50 text-gray-600 border-gray-200",
};

export default function ConfigPanel() {
  const { data, isLoading, error } = useQuery<GraphInfo>({
    queryKey: ["dev-graph"],
    queryFn: fetchGraphInfo,
    staleTime: 60_000,
  });

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-gray-900 tracking-tight">
          Configuration
        </h2>
        <p className="text-sm text-gray-500 mt-1">
          Backend settings and tunable parameters.
        </p>
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-gray-400">
          <Loader2Icon size={16} className="animate-spin" />
          Loading config...
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          <AlertCircleIcon size={18} className="text-red-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-red-800">Failed to load config</p>
            <p className="text-xs text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}

      {data && (
        <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
          <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50 flex items-center gap-2">
            <SlidersIcon size={14} className="text-gray-400" />
            <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
              All Settings ({Object.keys(data.config).length})
            </h4>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Setting
                  </th>
                  <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Category
                  </th>
                  <th className="text-right px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                    Value
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {Object.entries(data.config).map(([key, value], i) => {
                  const cat = categorize(key);
                  const catStyle = CATEGORY_COLORS[cat] || CATEGORY_COLORS.General;
                  return (
                    <tr
                      key={key}
                      className={`hover:bg-gray-50/50 transition-colors ${
                        i % 2 === 0 ? "" : "bg-gray-50/30"
                      }`}
                    >
                      <td className="px-5 py-3">
                        <code className="text-xs font-mono bg-gray-100 text-gray-700 px-2 py-1 rounded-md">
                          {key}
                        </code>
                      </td>
                      <td className="px-5 py-3">
                        <span
                          className={`inline-flex items-center px-2.5 py-1 rounded-md text-[11px] font-semibold border ${catStyle}`}
                        >
                          {cat}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-right">
                        <span className="text-sm font-bold text-gray-900 bg-gray-100 px-3 py-1 rounded-md">
                          {String(value)}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
