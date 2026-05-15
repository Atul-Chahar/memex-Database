"use client";

import { useState } from "react";
import { api, type SearchResult } from "@/lib/api";
import { Search, Sparkles, List } from "lucide-react";

type SearchMode = "keyword" | "semantic" | "hybrid";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [meta, setMeta] = useState<Record<string, unknown>>({});
  const [mode, setMode] = useState<SearchMode>("hybrid");
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  async function doSearch() {
    if (!query.trim()) return;
    setLoading(true);
    setSearched(true);
    try {
      const fn = mode === "keyword" ? api.search.keyword : mode === "semantic" ? api.search.semantic : api.search.hybrid;
      const res = await fn(query, 20);
      setResults(res.data);
      setMeta(res.meta);
    } finally {
      setLoading(false);
    }
  }

  function handleKey(e: React.KeyboardEvent) {
    if (e.key === "Enter") doSearch();
  }

  const modeLabels: Record<SearchMode, string> = {
    keyword: "Keyword",
    semantic: "Semantic",
    hybrid: "Hybrid",
  };

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Search</h1>
        <p className="text-sm text-zinc-500 mt-1">Find anything in your wiki</p>
      </div>

      <div className="flex gap-2 mb-6">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-400" />
          <input
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Search your wiki..."
            className="w-full pl-10 pr-4 py-3 rounded-xl border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-50 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
            autoFocus
          />
        </div>
        <button
          onClick={doSearch}
          disabled={loading}
          className="px-5 py-3 bg-emerald-600 hover:bg-emerald-700 disabled:bg-emerald-800 text-white rounded-xl text-sm font-medium transition-colors flex items-center gap-2"
        >
          {loading ? (
            <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
          ) : (
            <Sparkles className="w-4 h-4" />
          )}
          Search
        </button>
      </div>

      <div className="flex items-center gap-1 mb-6">
        <List className="w-4 h-4 text-zinc-400 mr-1" />
        {(["keyword", "semantic", "hybrid"] as SearchMode[]).map(m => (
          <button
            key={m}
            onClick={() => setMode(m)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              mode === m
                ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300"
                : "text-zinc-500 hover:bg-zinc-100 dark:hover:bg-zinc-800"
            }`}
          >
            {modeLabels[m]}
          </button>
        ))}
        {meta && (
          <span className="ml-auto text-xs text-zinc-400">
            {(meta as Record<string, number>).total ?? results.length} results
            {(meta as Record<string, string>).method && ` · ${(meta as Record<string, string>).method}`}
          </span>
        )}
      </div>

      {searched && !loading && results.length === 0 && (
        <div className="text-center py-16 text-zinc-400">
          <Search className="w-8 h-8 mx-auto mb-3 opacity-30" />
          <p>No results found for &ldquo;{query}&rdquo;</p>
        </div>
      )}

      <div className="space-y-3">
        {results.map(result => (
          <div key={result.page_id} className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-4 hover:border-emerald-300 dark:hover:border-emerald-700 transition-colors">
            <div className="flex items-start justify-between mb-1">
              <h3 className="font-medium text-zinc-900 dark:text-zinc-100">{result.title}</h3>
              <span className="text-xs text-zinc-400 font-mono">{Math.round(result.score * 100)}%</span>
            </div>
            <p className="text-xs text-zinc-500 mb-2">{result.path}</p>
            {result.snippet && (
              <p className="text-sm text-zinc-600 dark:text-zinc-400 line-clamp-2">{result.snippet}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}