"use client";

import React, { useState, type SyntheticEvent } from "react";
import { useAgentStream } from "@/hooks/useAgentStream";
import { HumanInTheLoopCard } from "./hitl-card";

export function AgentStreamView({ orgId }: { orgId: string }) {
    const [prompt, setPrompt] = useState("");
    const [threadId, setThreadId] = useState(() => crypto.randomUUID());
    const { output, isStreaming, interrupt, error, startRun, resumeRun } =
        useAgentStream(orgId);

    const handleSubmit = async (e: SyntheticEvent<HTMLFormElement>) => {
        e.preventDefault();
        if (!prompt.trim() || isStreaming) return;
        const newThreadId = crypto.randomUUID();
        setThreadId(newThreadId);
        await startRun(newThreadId, prompt);
    };

    return (
        <div className="max-w-3xl mx-auto p-6 space-y-6">
            <form onSubmit={handleSubmit} className="flex gap-3">
                <input
                    type="text"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe the workflow task for the multi-agent engine..."
                    className="flex-1 bg-zinc-900 border border-zinc-700 rounded-lg px-4 py-2.5 text-sm text-white focus:outline-none focus:border-emerald-500"
                    disabled={isStreaming}
                />
                <button
                    type="submit"
                    disabled={isStreaming || !prompt.trim()}
                    className="px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-black font-semibold rounded-lg text-sm transition"
                >
                    {isStreaming ? "Running..." : "Execute"}
                </button>
            </form>

            {error && (
                <div className="p-3 rounded-lg bg-red-500/10 border border-red-500/40 text-red-400 text-sm">
                    {error}
                </div>
            )}

            {output && (
                <div className="p-4 rounded-xl bg-zinc-900/80 border border-zinc-800 text-zinc-200 text-sm whitespace-pre-wrap leading-relaxed">
                    {output}
                </div>
            )}

            {interrupt && (
                <HumanInTheLoopCard
                    threadId={interrupt.threadId || threadId}
                    actionName={interrupt.awaits.join(", ")}
                    draftData={interrupt.draftData}
                    onRespond={async (action, updatedData) => {
                        await resumeRun(interrupt.threadId || threadId, action, updatedData);
                    }}
                />
            )}
        </div>
    );
}