"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
    fetchPendingApprovals,
    fetchStreamResponse,
    type PendingApproval,
} from "@/lib/api";
import { HumanInTheLoopCard } from "./hitl-card";

export function ApprovalsBoard({ orgId }: { orgId: string }) {
    const [approvals, setApprovals] = useState<PendingApproval[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const loadApprovals = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const items = await fetchPendingApprovals(orgId);
            setApprovals(items);
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Failed to load pending approvals");
        } finally {
            setLoading(false);
        }
    }, [orgId]);

    useEffect(() => {
        void loadApprovals();
    }, [loadApprovals]);

    const handleDecision = async (
        threadId: string,
        action: "approve" | "reject",
        updatedData?: Record<string, unknown>
    ) => {
        setError(null);
        try {
            await fetchStreamResponse("/resume", orgId, {
                thread_id: threadId,
                action,
                overrides: updatedData,
            });
            setApprovals((prev) => prev.filter((item) => item.thread_id !== threadId));
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Failed to submit decision");
        }
    };

    return (
        <div className="max-w-3xl mx-auto px-6 space-y-6">
            <div className="flex items-center justify-between">
                <Link
                    href={`/${orgId}/chat`}
                    className="text-sm text-zinc-400 hover:text-white transition"
                >
                    ← Back to Command Center
                </Link>
                <button
                    type="button"
                    onClick={() => void loadApprovals()}
                    disabled={loading}
                    className="px-3 py-1.5 text-xs font-medium rounded-lg border border-zinc-700 text-zinc-300 hover:bg-zinc-800 disabled:opacity-50 transition"
                >
                    {loading ? "Refreshing..." : "Refresh Queue"}
                </button>
            </div>

            {error && (
                <div className="p-3 rounded-lg bg-red-500/10 border border-red-500/40 text-red-400 text-sm">
                    {error}
                </div>
            )}

            {!loading && approvals.length === 0 && !error && (
                <div className="p-8 rounded-xl border border-zinc-800 bg-zinc-900/50 text-center text-sm text-zinc-400">
                    No workflows are currently waiting for human approval.
                </div>
            )}

            <div className="space-y-6">
                {approvals.map((item) => (
                    <HumanInTheLoopCard
                        key={item.thread_id}
                        threadId={item.thread_id}
                        actionName={item.awaits.join(", ")}
                        draftData={item.draft}
                        onRespond={(action, updatedData) =>
                            handleDecision(item.thread_id, action, updatedData)
                        }
                    />
                ))}
            </div>
        </div>
    );
}
