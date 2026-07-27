"use client";

import React, { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import { CloseIcon } from "@/components/icons/WhatsAppIcons";
import { fetchReflections, triggerReflection } from "@/lib/api/client";
import type { Reflection } from "@/types";

interface ReflectionPanelProps {
  onClose: () => void;
}

export default function ReflectionPanel({ onClose }: ReflectionPanelProps) {
  const [reflections, setReflections] = useState<Reflection[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadReflections = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchReflections();
      setReflections(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load reflections");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- async data fetch is safe here
    loadReflections();
  }, [loadReflections]);

  const handleGenerate = async () => {
    setIsGenerating(true);
    setError(null);
    try {
      await triggerReflection();
      await loadReflections();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate reflection");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <motion.div
      initial={{ x: "100%" }}
      animate={{ x: 0 }}
      exit={{ x: "100%" }}
      transition={{ type: "spring", damping: 30, stiffness: 300 }}
      className="absolute inset-0 z-30 flex flex-col bg-wa-bg-panel"
    >
      {/* Header */}
      <div className="flex items-center gap-4 bg-wa-bg-header px-4 py-2.5 select-none">
        <button
          type="button"
          aria-label="Close"
          onClick={onClose}
          className="p-1 rounded-full hover:bg-white/10 transition-colors cursor-pointer"
        >
          <CloseIcon className="text-wa-text-header" size={22} />
        </button>
        <h2 className="text-wa-text-header text-[16px] font-medium flex-1">
          Reflections
        </h2>
        <button
          type="button"
          onClick={handleGenerate}
          disabled={isGenerating}
          className="px-3 py-1 rounded-full bg-white/15 text-white text-[12px] font-medium hover:bg-white/25 transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isGenerating ? "Generating..." : "Generate"}
        </button>
      </div>

      {/* Reflection list */}
      <div className="flex-1 overflow-y-auto scrollbar-thin px-3 py-3">
        {isLoading ? (
          <div className="space-y-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="bg-white rounded-lg p-3 border border-wa-border/50">
                <div className="h-3 bg-gray-200 rounded animate-pulse w-full mb-2" />
                <div className="h-3 bg-gray-100 rounded animate-pulse w-3/4 mb-1" />
                <div className="h-3 bg-gray-100 rounded animate-pulse w-1/2" />
              </div>
            ))}
          </div>
        ) : error ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <p className="text-red-500 text-[14px] mb-2">{error}</p>
            <button
              type="button"
              onClick={loadReflections}
              className="text-wa-green-teal text-[14px] cursor-pointer hover:underline"
            >
              Retry
            </button>
          </div>
        ) : reflections.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <p className="text-wa-text-secondary text-[14px] mb-2">
              No reflections yet
            </p>
            <p className="text-wa-text-secondary/60 text-[13px]">
              Reflections are generated periodically to summarize your memories.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {reflections.map((reflection) => (
              <div
                key={reflection.id}
                className="bg-white rounded-lg p-3 border border-wa-border/50"
              >
                <p className="text-wa-text-primary text-[13px] leading-[18px]">
                  {reflection.summary}
                </p>
                <p className="text-wa-text-secondary text-[11px] mt-2">
                  {new Date(reflection.generated_at).toLocaleDateString(undefined, {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
}
