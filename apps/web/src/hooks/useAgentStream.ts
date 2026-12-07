"use client";

import { useState, useCallback } from "react";
import { fetchStreamResponse } from "@/lib/api";

export interface InterruptState {
    threadId: string;
    awaits: string[];
    draftData: Record<string, unknown>;
}

export function useAgentStream(orgId: string) {
    const [output, setOutput] = useState<string>("");
    const [isStreaming, setIsStreaming] = useState<boolean>(false);
    const [interrupt, setInterrupt] = useState<InterruptState | null>(null);
    const [error, setError] = useState<string | null>(null);

    const parseSSEStream = useCallback(
        async (response: Response, threadId: string) => {
            if (!response.body) throw new Error("ReadableStream not supported.");

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const events = buffer.split("\n\n");
                buffer = events.pop() || "";

                for (const rawEvent of events) {
                    const lines = rawEvent.split("\n");
                    let eventType = "message";
                    let eventData = "";

                    for (const line of lines) {
                        if (line.startsWith("event: ")) eventType = line.slice(7).trim();
                        if (line.startsWith("data: ")) eventData = line.slice(6).trim();
                    }

                    if (!eventData) continue;
                    const parsed = JSON.parse(eventData);

                    if (eventType === "delta" && parsed.content) {
                        setOutput((prev) => prev + parsed.content);
                    } else if (eventType === "interrupt") {
                        setInterrupt({
                            threadId,
                            awaits: parsed.awaits || ["human_approval_gate"],
                            draftData: parsed.draft || { status: "pending_human_review" },
                        });
                    } else if (eventType === "error") {
                        setError(parsed.error || "Unknown agent stream error");
                    }
                }
            }
        },
        []
    );

    const startRun = useCallback(
        async (threadId: string, message: string) => {
            setIsStreaming(true);
            setError(null);
            setInterrupt(null);
            setOutput("");

            try {
                const res = await fetchStreamResponse("/stream", orgId, {
                    thread_id: threadId,
                    message,
                });
                await parseSSEStream(res, threadId);
            } catch (err: unknown) {
                setError(err instanceof Error ? err.message : "Failed to start stream");
            } finally {
                setIsStreaming(false);
            }
        },
        [orgId, parseSSEStream]
    );

    const resumeRun = useCallback(
        async (
            threadId: string,
            action: "approve" | "reject",
            overrides?: Record<string, unknown>
        ) => {
            setIsStreaming(true);
            setError(null);

            try {
                const res = await fetchStreamResponse("/resume", orgId, {
                    thread_id: threadId,
                    action,
                    overrides,
                });
                setInterrupt(null);
                await parseSSEStream(res, threadId);
            } catch (err: unknown) {
                setError(err instanceof Error ? err.message : "Failed to resume stream");
            } finally {
                setIsStreaming(false);
            }
        },
        [orgId, parseSSEStream]
    );

    return {
        output,
        isStreaming,
        interrupt,
        error,
        startRun,
        resumeRun,
    };
}