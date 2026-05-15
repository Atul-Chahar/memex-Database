"use client";

import { useEffect, useState } from "react";
import { api, type GraphStats } from "@/lib/api";
import { GitBranch } from "lucide-react";

export default function GraphPage() {
  const [stats, setStats] = useState<GraphStats | null>(null);
  const [pagerank, setPagerank] = useState<Array<{ entity: string; score: number; rank: number }>>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.graph.stats().catch(() => null),
      api.graph.pagerank(15).catch(() => null),
    ]).then(([s, p]) => {
      setStats(s?.data ?? null);
      setPagerank(p?.data ?? []);
      setLoading(false);
    });
  }, []);

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="flex items-center gap-3 mb-6">
        <GitBranch className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Knowledge Graph</h1>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : stats ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
            <h3 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300 mb-4">Graph Overview</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-zinc-500">Total Entities</span>
                <span className="text-lg font-semibold text-zinc-900 dark:text-zinc-50">{stats.total_entities}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-zinc-500">Relationships</span>
                <span className="text-lg font-semibold text-zinc-900 dark:text-zinc-50">{stats.total_relationships}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-zinc-500">Pages Indexed</span>
                <span className="text-lg font-semibold text-zinc-900 dark:text-zinc-50">{stats.pages_indexed}</span>
              </div>
            </div>

            <h4 className="text-xs font-semibold text-zinc-500 uppercase mt-6 mb-3">Entity Types</h4>
            <div className="space-y-2">
              {Object.entries(stats.entity_types).map(([type, count]) => (
                <div key={type} className="flex items-center gap-3">
                  <span className="text-xs text-zinc-500 w-20 capitalize">{type}</span>
                  <div className="flex-1 h-2 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-violet-500 rounded-full"
                      style={{ width: `${(count / stats.total_entities) * 100}%` }}
                    />
                  </div>
                  <span className="text-xs font-medium text-zinc-600 dark:text-zinc-400 w-6 text-right">{count}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
            <h3 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300 mb-4">Most Central Entities (PageRank)</h3>
            <div className="space-y-2">
              {pagerank.map(entity => (
                <div key={entity.entity} className="flex items-center gap-3">
                  <span className="text-xs font-mono text-zinc-400 w-5">{entity.rank}</span>
                  <span className="text-sm text-zinc-800 dark:text-zinc-200 flex-1 truncate">{entity.entity}</span>
                  <div className="w-24 h-1.5 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-emerald-500 rounded-full"
                      style={{ width: `${entity.score * 100}%` }}
                    />
                  </div>
                  <span className="text-xs text-zinc-400 w-10 text-right">{entity.score.toFixed(3)}</span>
                </div>
              ))}
              {pagerank.length === 0 && (
                <p className="text-xs text-zinc-400 py-4 text-center">Build the knowledge graph to see entity rankings</p>
              )}
            </div>
          </div>
        </div>
      ) : (
        <div className="text-center py-16 text-zinc-400">
          <GitBranch className="w-8 h-8 mx-auto mb-3 opacity-30" />
          <p>Could not load graph data</p>
        </div>
      )}
    </div>
  );
}