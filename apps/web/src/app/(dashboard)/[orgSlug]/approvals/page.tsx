import { ApprovalsBoard } from "@/components/approvals-board";

export default async function ApprovalsPage({
    params,
}: {
    params: Promise<{ orgSlug: string }>;
}) {
    const { orgSlug } = await params;

    return (
        <main className="min-h-screen bg-zinc-950 text-white py-10">
            <div className="max-w-3xl mx-auto px-6 mb-6">
                <span className="text-xs font-mono uppercase tracking-wider text-amber-400">
                    Workspace: {orgSlug}
                </span>
                <h1 className="text-2xl font-bold mt-1">Human-in-the-Loop Approvals</h1>
            </div>
            <ApprovalsBoard orgId={orgSlug} />
        </main>
    );
}
