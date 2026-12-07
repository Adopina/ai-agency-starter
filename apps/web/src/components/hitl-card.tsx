import React, { useState } from 'react';

interface ApprovalPayload {
    threadId: string;
    actionName: string;
    draftData: Record<string, any>;
    onRespond: (action: 'approve' | 'reject', updatedData?: any) => Promise<void>;
}

export function HumanInTheLoopCard({ threadId, actionName, draftData, onRespond }: ApprovalPayload) {
    const [editableData, setEditableData] = useState(JSON.stringify(draftData, null, 2));
    const [loading, setLoading] = useState(false);

    const handleAction = async (decision: 'approve' | 'reject') => {
        setLoading(true);
        try {
            const parsedData = decision === 'approve' ? JSON.parse(editableData) : undefined;
            await onRespond(decision, parsedData);
        } catch (err) {
            alert("Invalid JSON format. Confirm fields match.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="border border-amber-500/40 bg-amber-500/5 p-4 rounded-xl max-w-xl mx-auto space-y-4">
            <div className="flex justify-between items-center">
                <div>
                    <span className="text-xs uppercase font-mono tracking-widest text-amber-400">Needs Audit approval</span>
                    <h3 className="text-lg font-bold text-white mt-1">Pending action: {actionName}</h3>
                </div>
                <span className="text-xs font-mono text-zinc-500">ID: {threadId.substring(0, 8)}</span>
            </div>

            <p className="text-sm text-zinc-300">
                Review data before execution. You can make adjustments directly below:
            </p>

            <textarea
                className="w-full h-32 bg-zinc-900 border border-zinc-700 font-mono text-xs p-3 rounded-md text-emerald-400 focus:outline-none focus:border-amber-400"
                value={editableData}
                onChange={(e) => setEditableData(e.target.value)}
                disabled={loading}
            />

            <div className="flex justify-end gap-3 pt-2">
                <button
                    onClick={() => handleAction('reject')}
                    className="px-4 py-2 border border-zinc-700 text-zinc-300 rounded-lg text-sm hover:bg-zinc-800 transition"
                    disabled={loading}
                >
                    Cancel Action
                </button>
                <button
                    onClick={() => handleAction('approve')}
                    className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-black font-semibold rounded-lg text-sm transition"
                    disabled={loading}
                >
                    Approve & Run
                </button>
            </div>
        </div>
    );
}