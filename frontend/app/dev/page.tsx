"use client";

// ── Dev Dashboard Page ────────────────────────────────────────────────────────
// Secret developer dashboard. Accessible at /dev?key=<NEXT_PUBLIC_DEV_DASHBOARD_KEY>.

import React, { useState, Suspense, useCallback } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { DEV_DASHBOARD_KEY } from "@/lib/constants";
import DevSidebar, {
  type DevPanel,
} from "@/features/dev/components/DevSidebar";
import ConversationsPanel from "@/features/dev/components/ConversationsPanel";
import StatePanel from "@/features/dev/components/StatePanel";
import GraphPanel from "@/features/dev/components/GraphPanel";
import MemoryPanel from "@/features/dev/components/MemoryPanel";
import ConfigPanel from "@/features/dev/components/ConfigPanel";
import {
  ArrowLeftIcon,
  RefreshCwIcon,
  ShieldAlertIcon,
} from "lucide-react";

function DevDashboardInner() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const key = searchParams.get("key");

  const [activePanel, setActivePanel] = useState<DevPanel>("conversations");
  const [selectedConversationId, setSelectedConversationId] = useState<string>("");

  const handleSelectConversation = useCallback((id: string) => {
    setSelectedConversationId(id);
    setActivePanel("state");
  }, []);

  if (key !== DEV_DASHBOARD_KEY) {
    return (
      <div className="h-full flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100">
        <div className="text-center space-y-4">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-gray-200/60">
            <ShieldAlertIcon size={36} className="text-gray-400" />
          </div>
          <div>
            <h1 className="text-5xl font-bold text-gray-300 tracking-tight">
              404
            </h1>
            <p className="text-sm text-gray-400 mt-2 font-medium">
              Page not found
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-gray-50">
      {/* Header */}
      <header className="flex items-center justify-between px-5 h-14 border-b border-gray-200 bg-white shadow-sm">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => router.push("/")}
            className="p-2 -ml-2 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
            title="Back to chat"
          >
            <ArrowLeftIcon size={18} className="text-gray-500" />
          </button>
          <div className="h-5 w-px bg-gray-200" />
          <div>
            <h1 className="text-[15px] font-semibold text-gray-900 leading-tight">
              Developer Dashboard
            </h1>
            <p className="text-[11px] text-gray-400 leading-tight">
              Project Sanju v2
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-[11px] font-medium text-emerald-700">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            Connected
          </span>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
            title="Refresh"
          >
            <RefreshCwIcon size={15} className="text-gray-400" />
          </button>
        </div>
      </header>

      {/* Body */}
      <div className="flex-1 flex overflow-hidden">
        <DevSidebar active={activePanel} onSelect={setActivePanel} />
        <main className="flex-1 overflow-y-auto">
          <div className="max-w-5xl mx-auto px-6 py-6">
          {activePanel === "conversations" && (
            <ConversationsPanel onSelectConversation={handleSelectConversation} />
          )}
          {activePanel === "state" && (
            <StatePanel initialConversationId={selectedConversationId} />
          )}
          {activePanel === "graph" && <GraphPanel />}
          {activePanel === "memory" && <MemoryPanel />}
          {activePanel === "config" && <ConfigPanel />}
          </div>
        </main>
      </div>
    </div>
  );
}

export default function DevDashboardPage() {
  return (
    <Suspense
      fallback={
        <div className="h-full flex items-center justify-center bg-gray-50">
          <div className="flex items-center gap-3 text-sm text-gray-400">
            <RefreshCwIcon size={16} className="animate-spin" />
            Loading dashboard...
          </div>
        </div>
      }
    >
      <DevDashboardInner />
    </Suspense>
  );
}
