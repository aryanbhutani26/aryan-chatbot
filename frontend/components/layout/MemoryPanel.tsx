"use client";

import React, { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import { CloseIcon, SearchIcon } from "@/components/icons/WhatsAppIcons";
import { fetchMemories, searchMemories } from "@/lib/api/client";
import type { Memory } from "@/types";

const CATEGORY_COLORS: Record<string, string> = {
  Identity: "bg-wa-green-teal/15 text-wa-green-teal",
  Preference: "bg-blue-100 text-blue-600",
  Goal: "bg-purple-100 text-purple-600",
  Emotional: "bg-rose-100 text-rose-600",
  Relationship: "bg-amber-100 text-amber-600",
  Reflection: "bg-gray-100 text-gray-600",
};

const CATEGORY_OPTIONS = [
  "All",
  "Identity",
  "Preference",
  "Goal",
  "Emotional",
  "Relationship",
  "Reflection",
] as const;

interface MemoryPanelProps {
  onClose: () => void;
}

export default function MemoryPanel({ onClose }: MemoryPanelProps) {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeCategory, setActiveCategory] = useState<string>("All");
  const [searchQuery, setSearchQuery] = useState("");
  const [isSearching, setIsSearching] = useState(false);

  const loadMemories = useCallback(async (category?: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchMemories(category);
      setMemories(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load memories");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    const category = activeCategory === "All" ? undefined : activeCategory;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- async data fetch is safe here
    loadMemories(category);
  }, [activeCategory, loadMemories]);

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      const category = activeCategory === "All" ? undefined : activeCategory;
      loadMemories(category);
      return;
    }
    setIsSearching(true);
    setError(null);
    try {
      const data = await searchMemories(searchQuery.trim());
      setMemories(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setIsSearching(false);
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
        <h2 className="text-wa-text-header text-[16px] font-medium">
          Memories
        </h2>
      </div>

      {/* Search */}
      <div className="px-3 py-2 bg-white border-b border-wa-border">
        <div className="flex items-center bg-[#F0F2F5] rounded-lg px-3 py-1.5">
          <SearchIcon className="text-wa-text-secondary flex-shrink-0" size={16} />
          <input
            type="text"
            placeholder="Search memories..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            className="flex-1 bg-transparent ml-3 text-[14px] text-wa-text-primary outline-none placeholder:text-wa-text-secondary/60"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => {
                setSearchQuery("");
                const category = activeCategory === "All" ? undefined : activeCategory;
                loadMemories(category);
              }}
              className="text-wa-text-secondary text-[13px] cursor-pointer hover:text-wa-text-primary"
            >
              Clear
            </button>
          )}
        </div>
      </div>

      {/* Category filters */}
      <div className="flex gap-2 px-3 py-2 bg-white border-b border-wa-border overflow-x-auto scrollbar-hide">
        {CATEGORY_OPTIONS.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => {
              setActiveCategory(cat);
              setSearchQuery("");
            }}
            className={`flex-shrink-0 px-3 py-1 rounded-full text-[12px] font-medium transition-colors cursor-pointer ${
              activeCategory === cat
                ? "bg-wa-green-teal text-white"
                : "bg-[#F0F2F5] text-wa-text-secondary hover:bg-[#E4E6E8]"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Memory list */}
      <div className="flex-1 overflow-y-auto scrollbar-thin px-3 py-2">
        {isLoading || isSearching ? (
          <div className="space-y-3 py-2">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="bg-white rounded-lg p-3 border border-wa-border/50">
                <div className="h-3 bg-gray-200 rounded animate-pulse w-1/4 mb-2" />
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
              onClick={() => {
                const category = activeCategory === "All" ? undefined : activeCategory;
                loadMemories(category);
              }}
              className="text-wa-green-teal text-[14px] cursor-pointer hover:underline"
            >
              Retry
            </button>
          </div>
        ) : memories.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <p className="text-wa-text-secondary text-[14px]">No memories found</p>
          </div>
        ) : (
          <div className="space-y-2">
            {memories.map((memory) => (
              <div
                key={memory.id}
                className="bg-white rounded-lg p-3 border border-wa-border/50"
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span
                    className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${
                      CATEGORY_COLORS[memory.category] || "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {memory.category}
                  </span>
                  <div className="flex items-center gap-1">
                    <span className="text-[11px] text-wa-text-secondary">
                      Importance:
                    </span>
                    <div className="flex gap-0.5">
                      {Array.from({ length: 10 }).map((_, i) => (
                        <div
                          key={i}
                          className={`w-1.5 h-1.5 rounded-full ${
                            i < memory.importance
                              ? "bg-wa-green-teal"
                              : "bg-gray-200"
                          }`}
                        />
                      ))}
                    </div>
                  </div>
                </div>
                <p className="text-wa-text-primary text-[13px] leading-[18px]">
                  {memory.content}
                </p>
                {memory.last_referenced_at && (
                  <p className="text-wa-text-secondary text-[11px] mt-1.5">
                    Last referenced: {new Date(memory.last_referenced_at).toLocaleDateString()}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
}
