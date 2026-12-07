import { AgentStreamView } from "@/components/stream-view";

export default async function AgentChatPage({
    params,
}: {
    params: Promise<{ orgSlug: string }>;
}) {
    const { orgSlug } = await params;

    return (
        <main className="min-h-screen bg-zinc-950 text-white py-10">
            <div className="max-w-3xl mx-auto px-6 mb-4">
                <span className="text-xs font-mono uppercase tracking-wider text-emerald-400">
                    Workspace: {orgSlug}
                </span>
                <h1 className="text-2xl font-bold mt-1">Multi-Agent Command Center</h1>
            </div>
            <AgentStreamView orgId={orgSlug} />
        </main>
    );
}