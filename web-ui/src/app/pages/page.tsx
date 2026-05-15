"use client";

import { useCallback, useState } from "react";
import Link from "next/link";
import { api, type PageRef } from "@/lib/api";
import { FileText, Filter, ChevronLeft, ChevronRight, RefreshCw } from "lucide-react";

const STATUS_COLORS: Record<string, string> = {
  draft: "bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400",
  "in-progress": "bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300",
  reviewed: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900 dark:text-yellow-300",
  final: "bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300",
  stale: "bg-red-100 text-red-700 dark:bg-red-900 dark:text-red-300",
};

export default function PagesPage() {
  const [pages, setPages] = useState<PageRef[]>([]);
  const [meta, setMeta] = useState({ total: 0, page: 1, per_page: 20, total_pages: 0 });
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState({ category: "", type: "", status: "", tag: "" });
  const [initialized, setInitialized] = useState(false);

  const load = useCallback(async (pg = 1) => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page: pg, per_page: 20 };
      if (filter.category) params.category = filter.category;
      if (filter.type) params.type = filter.type;
      if (filter.status) params.status = filter.status;
      if (filter.tag) params.tag = filter.tag;
      const result = await api.pages.list(params);
      setPages(result.data);
      setMeta({ ...result.meta });
    } finally {
      setLoading(false);
    }
  }, [filter.category, filter.type, filter.status, filter.tag]);

  if (!initialized) {
    setInitialized(true);
    load();
  }

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Wiki Pages</h1>
          <p className="text-sm text-zinc-500 mt-1">{meta.total} pages total</p>
        </div>
        <button
          onClick={() => load()}
          className="flex items-center gap-1.5 text-sm text-zinc-500 hover:text-zinc-700 dark:hover:text-zinc-300"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      <div className="flex items-center gap-3 mb-6 flex-wrap">
        {[
          { key: "category", label: "Category", options: ["personal", "research", "projects", "business", "learning", "hobbies"] },
          { key: "type", label: "Type", options: ["journal", "project", "paper-note", "meeting", "goal", "reflection"] },
          { key: "status", label: "Status", options: ["draft", "in-progress", "reviewed", "final"] },
        ].map(({ key, label, options }) => (
          <div key={key} className="flex items-center gap-1.5">
            <Filter className="w-3.5 h-3.5 text-zinc-400" />
            <select
              value={filter[key as keyof typeof filter]}
              onChange={e => setFilter(f => ({ ...f, [key]: e.target.value }))}
              className="text-sm border border-zinc-200 dark:border-zinc-700 rounded-lg px-2 py-1.5 bg-white dark:bg-zinc-900 text-zinc-700 dark:text-zinc-300"
            >
              <option value="">All {label}s</option>
              {options.map(o => <option key={o} value={o}>{o}</option>)}
            </select>
          </div>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="border border-zinc-200 dark:border-zinc-800 rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-zinc-50 dark:bg-zinc-900 border-b border-zinc-200 dark:border-zinc-800">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-zinc-500">Title</th>
                  <th className="text-left px-4 py-3 font-medium text-zinc-500">Category</th>
                  <th className="text-left px-4 py-3 font-medium text-zinc-500">Type</th>
                  <th className="text-left px-4 py-3 font-medium text-zinc-500">Status</th>
                  <th className="text-left px-4 py-3 font-medium text-zinc-500">Updated</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
                {pages.map(page => (
                  <tr key={page.id} className="hover:bg-zinc-50 dark:hover:bg-zinc-900 transition-colors">
                    <td className="px-4 py-3">
                      <Link href={`/pages/${page.id}`} className="flex items-center gap-2 text-zinc-800 dark:text-zinc-200 hover:text-emerald-600 dark:hover:text-emerald-400 font-medium">
                        <FileText className="w-4 h-4 text-zinc-400" />
                        {page.title || page.id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-zinc-500 capitalize">{page.category || "—"}</td>
                    <td className="px-4 py-3 text-zinc-500">{page.type || "—"}</td>
                    <td className="px-4 py-3">
                      {page.status && (
                        <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${STATUS_COLORS[page.status] || "bg-zinc-100 text-zinc-600"}`}>
                          {page.status}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-zinc-400 text-xs">{page.updated ? new Date(page.updated).toLocaleDateString() : "—"}</td>
                  </tr>
                ))}
                {pages.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-4 py-12 text-center text-zinc-400">No pages found</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between mt-4">
            <span className="text-xs text-zinc-400">
              Page {meta.page} of {meta.total_pages} ({meta.total} total)
            </span>
            <div className="flex items-center gap-2">
              <button
                disabled={meta.page <= 1}
                onClick={() => load(meta.page - 1)}
                className="p-1.5 rounded-lg border border-zinc-200 dark:border-zinc-700 disabled:opacity-30 hover:bg-zinc-100 dark:hover:bg-zinc-800"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                disabled={meta.page >= meta.total_pages}
                onClick={() => load(meta.page + 1)}
                className="p-1.5 rounded-lg border border-zinc-200 dark:border-zinc-700 disabled:opacity-30 hover:bg-zinc-100 dark:hover:bg-zinc-800"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}