"use client";

// ── MemoryPanel ───────────────────────────────────────────────────────────────
// Displays aggregate memory statistics with category breakdown.

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchMemoryStats } from "../api/dashboard-client";
import type { MemoryStats } from "@/types";
import {
  CheckCircleIcon,
  ReplaceIcon,
  ArchiveIcon,
  LayersIcon,
  Loader2Icon,
  AlertCircleIcon,
} from "lucide-react";

const CATEGORY_META: Record<
  string,
  { color: string; icon: string }
> = {
  Identity:     { color: "bg-blue-500",   icon: "🪪" },
  Preference:   { color: "bg-green-500",  icon: "💚" },
  Goal:         { color: "bg-amber-500",  icon: "🎯" },
  Emotional:    { color: "bg-purple-500", icon: "💜" },
  Relationship: { color: "bg-pink-500",   icon: "🤝" },
  Reflection:   { color: "bg-teal-500",   icon: "🪞" },
};

export default function MemoryPanel() {
  const { data, isLoading, error } = useQuery<MemoryStats>({
    queryKey: ["dev-memory-stats"],
    queryFn: fetchMemoryStats,
    staleTime: 30_000,
  });

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-gray-900 tracking-tight">
          Memory Statistics
        </h2>
        <p className="text-sm text-gray-500 mt-1">
          Aggregate view of all long-term memories.
        </p>
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-gray-400">
          <Loader2Icon size={16} className="animate-spin" />
          Loading memory stats...
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          <AlertCircleIcon size={18} className="text-red-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-red-800">Failed to load memory stats</p>
            <p className="text-xs text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}

      {data && (
        <>
          {/* Stat Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            <MemoryStatCard
              icon={CheckCircleIcon}
              label="Active"
              value={data.active}
              color="text-emerald-600"
              iconBg="bg-emerald-50"
              iconColor="text-emerald-500"
              accent="border-l-emerald-400"
            />
            <MemoryStatCard
              icon={ReplaceIcon}
              label="Superseded"
              value={data.superseded}
              color="text-amber-600"
              iconBg="bg-amber-50"
              iconColor="text-amber-500"
              accent="border-l-amber-400"
            />
            <MemoryStatCard
              icon={ArchiveIcon}
              label="Archived"
              value={data.archived}
              color="text-red-500"
              iconBg="bg-red-50"
              iconColor="text-red-500"
              accent="border-l-red-400"
            />
            <MemoryStatCard
              icon={LayersIcon}
              label="Total"
              value={data.total}
              color="text-gray-900"
              iconBg="bg-gray-100"
              iconColor="text-gray-500"
              accent="border-l-gray-400"
            />
          </div>

          {/* Donut-style overview */}
          <div className="border border-gray-200 rounded-xl bg-white p-5">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500 mb-4">
              Memory Lifecycle
            </h4>
            <div className="flex items-center gap-6">
              {/* Horizontal stacked bar */}
              <div className="flex-1">
                <div className="flex rounded-full overflow-hidden h-4 shadow-inner">
                  {data.total > 0 && (
                    <>
                      <div
                        className="bg-emerald-400 transition-all duration-500"
                        style={{
                          width: `${(data.active / data.total) * 100}%`,
                        }}
                        title={`Active: ${data.active}`}
                      />
                      <div
                        className="bg-amber-400 transition-all duration-500"
                        style={{
                          width: `${(data.superseded / data.total) * 100}%`,
                        }}
                        title={`Superseded: ${data.superseded}`}
                      />
                      <div
                        className="bg-red-300 transition-all duration-500"
                        style={{
                          width: `${(data.archived / data.total) * 100}%`,
                        }}
                        title={`Archived: ${data.archived}`}
                      />
                    </>
                  )}
                </div>
                <div className="flex items-center gap-4 mt-3">
                  <Legend color="bg-emerald-400" label="Active" count={data.active} />
                  <Legend color="bg-amber-400" label="Superseded" count={data.superseded} />
                  <Legend color="bg-red-300" label="Archived" count={data.archived} />
                </div>
              </div>
            </div>
          </div>

          {/* Category Breakdown */}
          <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
            <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                By Category
              </h4>
            </div>
            <div className="p-5 space-y-4">
              {Object.entries(data.by_category)
                .sort(([, a], [, b]) => b - a)
                .map(([category, count]) => {
                  const maxCount = Math.max(
                    ...Object.values(data.by_category),
                    1
                  );
                  const pct = (count / maxCount) * 100;
                  const meta = CATEGORY_META[category] || {
                    color: "bg-gray-400",
                    icon: "📦",
                  };
                  return (
                    <div key={category}>
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <span className="text-sm">{meta.icon}</span>
                          <span className="text-sm font-medium text-gray-700">
                            {category}
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-bold text-gray-900">
                            {count}
                          </span>
                          <span className="text-[11px] text-gray-400">
                            {data.total > 0
                              ? `${Math.round((count / data.total) * 100)}%`
                              : "0%"}
                          </span>
                        </div>
                      </div>
                      <div className="w-full bg-gray-100 rounded-full h-2.5">
                        <div
                          className={`${meta.color} h-2.5 rounded-full transition-all duration-500`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function MemoryStatCard({
  icon: Icon,
  label,
  value,
  color,
  iconBg,
  iconColor,
  accent,
}: {
  icon: React.ElementType;
  label: string;
  value: number;
  color: string;
  iconBg: string;
  iconColor: string;
  accent: string;
}) {
  return (
    <div
      className={`border border-gray-200 border-l-4 ${accent} rounded-xl bg-white p-4 hover:shadow-sm transition-shadow`}
    >
      <div className="flex items-center gap-2.5 mb-3">
        <div
          className={`w-8 h-8 rounded-lg flex items-center justify-center ${iconBg}`}
        >
          <Icon size={16} className={iconColor} />
        </div>
        <p className="text-xs font-medium text-gray-400">{label}</p>
      </div>
      <p className={`text-2xl font-bold ${color}`}>{value}</p>
    </div>
  );
}

function Legend({
  color,
  label,
  count,
}: {
  color: string;
  label: string;
  count: number;
}) {
  return (
    <div className="flex items-center gap-1.5">
      <div className={`w-2.5 h-2.5 rounded-full ${color}`} />
      <span className="text-xs text-gray-500">
        {label}: <span className="font-semibold text-gray-700">{count}</span>
      </span>
    </div>
  );
}
