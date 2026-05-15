"use client";

import { useEffect, useState } from "react";
import { api, type ActivityEntry } from "@/lib/api";
import { Activity } from "lucide-react";

export default function ActivityPage() {
  const [entries, setEntries] = useState<ActivityEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.index.activity(30).then(r => {
      setEntries(r.data ?? []);
      setTotal(r.meta?.total ?? 0);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="flex items-center gap-3 mb-6">
        <Activity className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Activity</h1>
        <span className="text-sm text-zinc-400 ml-auto">{total} entries</span>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : entries.length === 0 ? (
        <div className="text-center py-16 text-zinc-400">
          <Activity className="w-8 h-8 mx-auto mb-3 opacity-30" />
          <p>No activity recorded yet</p>
        </div>
      ) : (
        <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 divide-y divide-zinc-100 dark:divide-zinc-800">
          {entries.map((entry, i) => (
            <div key={i} className="flex items-start gap-4 px-5 py-4">
              <div className="w-2 h-2 rounded-full bg-emerald-500 mt-2 shrink-0" />
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="text-xs font-mono text-zinc-400">{entry.timestamp}</span>
                  <span className="text-xs px-1.5 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 text-zinc-500 capitalize">
                    {entry.action}
                  </span>
                </div>
                <p className="text-sm text-zinc-700 dark:text-zinc-300">{entry.description}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}