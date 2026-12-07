"use client";

import { useState, type SyntheticEvent } from "react";
import { useRouter } from "next/navigation";
import { createClient } from "@/lib/supabase";

export default function LoginPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [message, setMessage] = useState("");
    const router = useRouter();
    const supabase = createClient();

    const handleLogin = async (e: SyntheticEvent<HTMLFormElement>) => {
        e.preventDefault();
        const { error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) {
            setMessage(error.message);
        } else {
            router.push("/demo-org/chat");
        }
    };

    return (
        <main className="min-h-screen flex items-center justify-center bg-zinc-950 text-white p-6">
            <form
                onSubmit={handleLogin}
                className="w-full max-w-sm space-y-4 bg-zinc-900 p-6 rounded-xl border border-zinc-800"
            >
                <h1 className="text-xl font-bold">Sign In to Workspace</h1>
                <input
                    type="email"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full bg-zinc-950 border border-zinc-700 rounded-lg px-3 py-2 text-sm"
                    required
                />
                <input
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full bg-zinc-950 border border-zinc-700 rounded-lg px-3 py-2 text-sm"
                    required
                />
                {message && <p className="text-xs text-red-400">{message}</p>}
                <button
                    type="submit"
                    className="w-full py-2 bg-emerald-500 hover:bg-emerald-600 text-black font-semibold rounded-lg text-sm"
                >
                    Sign In
                </button>
            </form>
        </main>
    );
}