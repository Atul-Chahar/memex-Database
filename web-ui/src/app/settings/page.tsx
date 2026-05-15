"use client";

import { useState } from "react";
import { Settings, Database, Key, Globe } from "lucide-react";

export default function SettingsPage() {
  const [apiKey, setApiKey] = useState("");
  const [saved, setSaved] = useState(false);

  function handleSave() {
    if (apiKey) {
      localStorage.setItem("memex_api_key", apiKey);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    }
  }

  return (
    <div className="p-8 max-w-2xl mx-auto">
      <div className="flex items-center gap-3 mb-8">
        <Settings className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Settings</h1>
      </div>

      <div className="space-y-6">
        <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
          <div className="flex items-center gap-2 mb-4">
            <Key className="w-4 h-4 text-zinc-400" />
            <h2 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300">API Configuration</h2>
          </div>
          <label className="block text-xs text-zinc-500 mb-1.5">API Key</label>
          <div className="flex gap-2">
            <input
              type="password"
              value={apiKey}
              onChange={e => setApiKey(e.target.value)}
              placeholder="Set your Memex API key"
              className="flex-1 text-sm px-3 py-2 rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-950 text-zinc-900 dark:text-zinc-50"
            />
            <button
              onClick={handleSave}
              className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-sm font-medium transition-colors"
            >
              {saved ? "Saved!" : "Save"}
            </button>
          </div>
          <p className="text-xs text-zinc-400 mt-2">Stored locally in your browser. Never sent anywhere except your Memex API.</p>
        </div>

        <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
          <div className="flex items-center gap-2 mb-4">
            <Globe className="w-4 h-4 text-zinc-400" />
            <h2 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300">API Server</h2>
          </div>
          <label className="block text-xs text-zinc-500 mb-1.5">API Base URL</label>
          <input
            type="text"
            defaultValue={process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080"}
            className="w-full text-sm px-3 py-2 rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-950 text-zinc-900 dark:text-zinc-50"
            placeholder="http://localhost:8080"
          />
          <p className="text-xs text-zinc-400 mt-2">The FastAPI server must be running for this UI to work.</p>
        </div>

        <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
          <div className="flex items-center gap-2 mb-4">
            <Database className="w-4 h-4 text-zinc-400" />
            <h2 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300">Wiki Location</h2>
          </div>
          <code className="text-xs bg-zinc-100 dark:bg-zinc-950 px-3 py-2 rounded-lg font-mono block">
            /home/omarchy/Projects/LLM_database_DAM/wiki/
          </code>
        </div>
      </div>
    </div>
  );
}