"use client";

// ── GraphPanel ────────────────────────────────────────────────────────────────
// Displays graph structure: nodes, edges, and config.

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchGraphInfo } from "../api/dashboard-client";
import type { GraphInfo } from "@/types";
import {
  LayersIcon,
  ArrowRightIcon,
  SettingsIcon,
  Loader2Icon,
  AlertCircleIcon,
} from "lucide-react";

const PHASE_MAP: Record<string, string> = {
  sanitize_input: "P4",
  load_conversation: "P3",
  detect_emotion: "P1",
  determine_conversation_goal: "P1/3",
  retrieve_memories: "P1",
  caring_message: "P2",
  identity_reinforcement: "P2",
  build_prompt: "P1/2/3",
  generate_response: "Core",
  validate_response: "P4",
  self_critique: "P1",
  check_emotional_consistency: "P1",
  extract_memories: "P1",
  extract_timeline_events: "P1",
  persist_memories: "P1",
  check_low_confidence_memories: "P1",
  check_reflection: "P1/2",
  generate_reflection: "P2",
};

const PHASE_STYLES: Record<
  string,
  { bg: string; text: string; border: string }
> = {
  P1:      { bg: "bg-blue-50",   text: "text-blue-700",   border: "border-blue-200" },
  P2:      { bg: "bg-purple-50", text: "text-purple-700", border: "border-purple-200" },
  P3:      { bg: "bg-amber-50",  text: "text-amber-700",  border: "border-amber-200" },
  P4:      { bg: "bg-red-50",    text: "text-red-700",    border: "border-red-200" },
  Core:    { bg: "bg-gray-50",   text: "text-gray-600",   border: "border-gray-200" },
  "P1/2":  { bg: "bg-indigo-50", text: "text-indigo-700", border: "border-indigo-200" },
  "P1/3":  { bg: "bg-teal-50",   text: "text-teal-700",   border: "border-teal-200" },
  "P1/2/3":{ bg: "bg-cyan-50",   text: "text-cyan-700",   border: "border-cyan-200" },
};

export default function GraphPanel() {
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
          Graph Structure
        </h2>
        <p className="text-sm text-gray-500 mt-1">
          LangGraph workflow nodes, edges, and configuration.
        </p>
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="flex items-center justify-center gap-2 py-12 text-sm text-gray-400">
          <Loader2Icon size={16} className="animate-spin" />
          Loading graph info...
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          <AlertCircleIcon size={18} className="text-red-500 mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-red-800">Failed to load graph</p>
            <p className="text-xs text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}

      {data && (
        <>
          {/* Summary Cards */}
          <div className="grid grid-cols-3 gap-3">
            <div className="border border-gray-200 rounded-xl bg-white p-4">
              <div className="flex items-center gap-2.5 mb-2">
                <div className="w-8 h-8 rounded-lg bg-blue-50 flex items-center justify-center">
                  <LayersIcon size={16} className="text-blue-500" />
                </div>
                <p className="text-xs font-medium text-gray-400">Nodes</p>
              </div>
              <p className="text-2xl font-bold text-gray-900">{data.nodes.length}</p>
            </div>
            <div className="border border-gray-200 rounded-xl bg-white p-4">
              <div className="flex items-center gap-2.5 mb-2">
                <div className="w-8 h-8 rounded-lg bg-violet-50 flex items-center justify-center">
                  <ArrowRightIcon size={16} className="text-violet-500" />
                </div>
                <p className="text-xs font-medium text-gray-400">Edges</p>
              </div>
              <p className="text-2xl font-bold text-gray-900">{data.edges.length}</p>
            </div>
            <div className="border border-gray-200 rounded-xl bg-white p-4">
              <div className="flex items-center gap-2.5 mb-2">
                <div className="w-8 h-8 rounded-lg bg-emerald-50 flex items-center justify-center">
                  <SettingsIcon size={16} className="text-emerald-500" />
                </div>
                <p className="text-xs font-medium text-gray-400">Settings</p>
              </div>
              <p className="text-2xl font-bold text-gray-900">
                {Object.keys(data.config).length}
              </p>
            </div>
          </div>

          {/* Nodes */}
          <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
            <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                Pipeline Nodes
              </h4>
            </div>
            <div className="p-5">
              <div className="flex flex-wrap gap-2">
                {data.nodes.map((node, idx) => {
                  const phase = PHASE_MAP[node] || "Core";
                  const style = PHASE_STYLES[phase] || PHASE_STYLES.Core;
                  return (
                    <div
                      key={node}
                      className={`flex items-center gap-2 border ${style.border} ${style.bg} rounded-lg px-3 py-2 hover:shadow-sm transition-shadow`}
                    >
                      <span className="text-[10px] font-bold text-gray-400 w-5 text-right">
                        {idx + 1}
                      </span>
                      <span
                        className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${style.bg} ${style.text}`}
                      >
                        {phase}
                      </span>
                      <span className="text-xs font-mono text-gray-700">
                        {node}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Edges */}
          <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
            <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                Edges
              </h4>
            </div>
            <div className="max-h-80 overflow-y-auto">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-gray-50/90 backdrop-blur-sm">
                  <tr className="border-b border-gray-200">
                    <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                      #
                    </th>
                    <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                      Source
                    </th>
                    <th className="text-center px-3 py-3 text-[11px] text-gray-300" />
                    <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                      Target
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {data.edges.map((edge, i) => (
                    <tr
                      key={i}
                      className="hover:bg-gray-50/50 transition-colors"
                    >
                      <td className="px-5 py-2.5 text-xs text-gray-400 font-mono">
                        {i + 1}
                      </td>
                      <td className="px-5 py-2.5">
                        <code className="text-xs font-mono bg-gray-100 text-gray-700 px-2 py-0.5 rounded">
                          {edge.source}
                        </code>
                      </td>
                      <td className="text-center px-3 py-2.5">
                        <ArrowRightIcon size={12} className="text-gray-300 mx-auto" />
                      </td>
                      <td className="px-5 py-2.5">
                        <code className="text-xs font-mono bg-gray-100 text-gray-700 px-2 py-0.5 rounded">
                          {edge.target}
                        </code>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Config */}
          <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
            <div className="px-5 py-3 border-b border-gray-100 bg-gray-50/50">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500">
                Configuration
              </h4>
            </div>
            <div className="max-h-72 overflow-y-auto">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-gray-50/90 backdrop-blur-sm">
                  <tr className="border-b border-gray-200">
                    <th className="text-left px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                      Setting
                    </th>
                    <th className="text-right px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                      Value
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {Object.entries(data.config).map(([key, value], i) => (
                    <tr
                      key={key}
                      className={`hover:bg-gray-50/50 transition-colors ${
                        i % 2 === 0 ? "" : "bg-gray-50/30"
                      }`}
                    >
                      <td className="px-5 py-2.5">
                        <code className="text-xs font-mono bg-gray-100 text-gray-700 px-2 py-0.5 rounded">
                          {key}
                        </code>
                      </td>
                      <td className="px-5 py-2.5 text-right">
                        <span className="text-sm font-semibold text-gray-900">
                          {String(value)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
