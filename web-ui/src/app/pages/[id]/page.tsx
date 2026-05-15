"use client";

import { use, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, type PageRef } from "@/lib/api";
import { ArrowLeft, Tag, Link as LinkIcon, Clock, FileText } from "lucide-react";

export default function PageViewPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const [page, setPage] = useState<PageRef | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.pages.get(id).then(r => {
      setPage(r.data);
      setLoading(false);
    }).catch(() => {
      setError("Page not found");
      setLoading(false);
    });
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center py-16">
        <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (error || !page) {
    return (
      <div className="flex flex-col items-center justify-center h-full p-8">
        <FileText className="w-12 h-12 text-zinc-300 mb-4" />
        <h2 className="text-lg font-semibold mb-2">Page Not Found</h2>
        <p className="text-sm text-zinc-500">{id}</p>
        <button onClick={() => router.back()} className="mt-4 text-sm text-emerald-600 hover:underline">
          Go back
        </button>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <button
        onClick={() => router.back()}
        className="flex items-center gap-1.5 text-sm text-zinc-500 hover:text-zinc-700 dark:hover:text-zinc-300 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back
      </button>

      <div className="mb-6">
        <h1 className="text-3xl font-bold text-zinc-900 dark:text-zinc-50">{page.title}</h1>
        <div className="flex items-center gap-4 mt-3 text-sm text-zinc-500">
          {page.category && (
            <span className="px-2 py-0.5 rounded-full bg-zinc-100 dark:bg-zinc-800 capitalize">{page.category}</span>
          )}
          {page.type && <span>{page.type}</span>}
          {page.status && (
            <span className="px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-900 text-emerald-700 dark:text-emerald-300 text-xs">
              {page.status}
            </span>
          )}
          {page.updated && (
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {new Date(page.updated).toLocaleDateString()}
            </span>
          )}
        </div>
      </div>

      {page.tags && page.tags.length > 0 && (
        <div className="flex items-center gap-2 mb-6">
          <Tag className="w-3.5 h-3.5 text-zinc-400" />
          {page.tags.map(tag => (
            <span key={tag} className="text-xs px-2 py-0.5 rounded-full bg-violet-100 dark:bg-violet-900 text-violet-700 dark:text-violet-300">
              {tag}
            </span>
          ))}
        </div>
      )}

      {page.cross_refs && Object.values(page.cross_refs).some(v => v.length > 0) && (
        <div className="flex items-start gap-2 mb-6 p-4 bg-zinc-50 dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800">
          <LinkIcon className="w-4 h-4 text-zinc-400 mt-0.5" />
          <div className="flex-1">
            <p className="text-xs font-semibold text-zinc-500 mb-2">Links to</p>
            <div className="flex flex-wrap gap-2">
              {Object.entries(page.cross_refs).map(([type, refs]) =>
                (refs as string[]).map(ref => (
                  <span key={`${type}-${ref}`} className="text-xs px-2 py-0.5 rounded-full bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 capitalize">
                    {ref}
                  </span>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      <div className="prose prose-zinc dark:prose-invert max-w-none">
        <div className="text-sm leading-relaxed whitespace-pre-wrap text-zinc-700 dark:text-zinc-300">
          {page.body || "No content"}
        </div>
      </div>
    </div>
  );
}