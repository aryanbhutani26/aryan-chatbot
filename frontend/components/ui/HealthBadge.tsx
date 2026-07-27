"use client";

import React, { useState, useEffect } from "react";
import { checkHealth } from "@/lib/api/client";
import type { HealthStatus } from "@/types";

export default function HealthBadge() {
  const [health, setHealth] = useState<HealthStatus | null>(null);

  useEffect(() => {
    checkHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: "degraded", database: false, vectorstore: false, llm: false }));
  }, []);

  if (!health) return null;

  const isHealthy = health.status === "healthy";
  const dotColor = isHealthy ? "bg-green-400" : "bg-yellow-400";

  return (
    <div className="flex items-center gap-1.5 px-3 py-1">
      <div className={`w-2 h-2 rounded-full ${dotColor}`} />
      <span className="text-wa-text-header/70 text-[11px]">
        {isHealthy ? "All systems online" : "Some services degraded"}
      </span>
    </div>
  );
}
