import { createClient } from "./supabase";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export async function getAuthHeaders(orgId: string): Promise<Record<string, string>> {
    if (process.env.NEXT_PUBLIC_DEV_BYPASS === "true") {
        return {
            "Content-Type": "application/json",
            Authorization: "Bearer dev-local-token",
            "X-Org-Id": orgId,
        };
    }

    const supabase = createClient();
    const {
        data: { session },
    } = await supabase.auth.getSession();

    if (!session?.access_token) {
        throw new Error("No active session found. Please log in.");
    }

    return {
        "Content-Type": "application/json",
        Authorization: `Bearer ${session.access_token}`,
        "X-Org-Id": orgId,
    };
}

export async function fetchStreamResponse(
    endpoint: "/stream" | "/resume",
    orgId: string,
    body: Record<string, unknown>
): Promise<Response> {
    const headers = await getAuthHeaders(orgId);
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: "POST",
        headers,
        body: JSON.stringify(body),
    });

    if (!response.ok) {
        const errText = await response.text();
        throw new Error(`API Error (${response.status}): ${errText}`);
    }

    return response;
}

export interface PendingApproval {
    thread_id: string;
    awaits: string[];
    draft: Record<string, unknown>;
}

export async function fetchPendingApprovals(orgId: string): Promise<PendingApproval[]> {
    const headers = await getAuthHeaders(orgId);
    const response = await fetch(`${API_BASE_URL}/approvals`, {
        method: "GET",
        headers,
    });

    if (!response.ok) {
        const errText = await response.text();
        throw new Error(`API Error (${response.status}): ${errText}`);
    }

    const data = (await response.json()) as { approvals?: PendingApproval[] };
    return data.approvals ?? [];
}