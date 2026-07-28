"use client";

// ── DevSidebar ────────────────────────────────────────────────────────────────
// Left sidebar navigation for the developer dashboard.

import React from "react";
import {
  ActivityIcon,
  GitBranchIcon,
  DatabaseIcon,
  SettingsIcon,
  MessageSquareIcon,
} from "lucide-react";

export type DevPanel = "conversations" | "state" | "graph" | "memory" | "config";

interface DevSidebarProps {
  active: DevPanel;
  onSelect: (panel: DevPanel) => void;
}

const PANELS: {
  id: DevPanel;
  label: string;
  description: string;
  icon: React.ElementType;
}[] = [
  {
    id: "conversations",
    label: "Conversations",
    description: "Browse all sessions",
    icon: MessageSquareIcon,
  },
  {
    id: "state",
    label: "State",
    description: "Conversation inspection",
    icon: ActivityIcon,
  },
  {
    id: "graph",
    label: "Graph",
    description: "Nodes & edges",
    icon: GitBranchIcon,
  },
  {
    id: "memory",
    label: "Memory",
    description: "Stats & breakdown",
    icon: DatabaseIcon,
  },
  {
    id: "config",
    label: "Config",
    description: "Settings & params",
    icon: SettingsIcon,
  },
];

export default function DevSidebar({ active, onSelect }: DevSidebarProps) {
  return (
    <aside className="w-56 border-r border-gray-200 bg-white flex flex-col">
      <div className="px-4 pt-4 pb-3">
        <p className="text-[10px] font-semibold uppercase tracking-widest text-gray-400">
          Navigation
        </p>
      </div>
      <nav className="flex-1 px-2 space-y-0.5">
        {PANELS.map((panel) => {
          const Icon = panel.icon;
          const isActive = active === panel.id;
          return (
            <button
              key={panel.id}
              type="button"
              onClick={() => onSelect(panel.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all cursor-pointer ${
                isActive
                  ? "bg-gray-900 text-white shadow-sm"
                  : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
              }`}
            >
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-md flex items-center justify-center ${
                  isActive
                    ? "bg-white/15"
                    : "bg-gray-100"
                }`}
              >
                <Icon
                  size={16}
                  className={isActive ? "text-white" : "text-gray-500"}
                />
              </div>
              <div className="min-w-0">
                <p
                  className={`text-sm font-medium leading-tight ${
                    isActive ? "text-white" : "text-gray-900"
                  }`}
                >
                  {panel.label}
                </p>
                <p
                  className={`text-[11px] leading-tight mt-0.5 ${
                    isActive ? "text-white/60" : "text-gray-400"
                  }`}
                >
                  {panel.description}
                </p>
              </div>
            </button>
          );
        })}
      </nav>
      <div className="px-4 py-3 border-t border-gray-100">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400" />
          <p className="text-[11px] text-gray-400 font-medium">v2.0.0</p>
        </div>
      </div>
    </aside>
  );
}
