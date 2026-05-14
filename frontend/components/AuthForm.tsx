"use client";

import { ArrowRight, LockKeyhole, Mail, UserRound } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import type React from "react";
import { useState } from "react";
import { login, saveAuthSession, signup } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

type AuthFormProps = {
  mode: "login" | "signup";
};

export function AuthForm({ mode }: AuthFormProps) {
  const router = useRouter();
  const isSignup = mode === "signup";
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const auth = isSignup
        ? await signup({ username, email, password })
        : await login({ username, password });
      saveAuthSession(auth);
      router.push("/upload");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="px-4 py-14 pb-28 sm:px-6 lg:px-8">
      <div className="mx-auto grid max-w-6xl gap-8 lg:grid-cols-[0.9fr_440px] lg:items-center">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">Creator access</p>
          <h1 className="mt-4 text-5xl font-semibold tracking-[-0.04em] text-cream">
            {isSignup ? "Create your AI subtitle studio." : "Return to your subtitle workspace."}
          </h1>
          <p className="mt-5 max-w-xl text-lg leading-8 text-cream/62">
            {isSignup
              ? "Save projects, track processing, and keep every caption workflow close to your creative process."
              : "Continue uploads, review processed videos, and export captioned cuts from your library."}
          </p>
        </div>

        <Card className="p-5 sm:p-6">
          <form className="grid gap-4" onSubmit={submit}>
            <div>
              <h2 className="text-2xl font-semibold text-cream">{isSignup ? "Start free" : "Welcome back"}</h2>
              <p className="mt-2 text-sm text-cream/50">{isSignup ? "No payment needed to begin." : "Use your existing MeridianScribe account."}</p>
            </div>
            <label className="grid gap-2 text-sm">
              <span className="font-medium text-cream/74">Username</span>
              <span className="relative">
                <UserRound className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-cream/35" />
                <input
                  autoComplete="username"
                  className="dark-field w-full pl-11"
                  required
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                />
              </span>
            </label>
            {isSignup ? (
              <label className="grid gap-2 text-sm">
                <span className="font-medium text-cream/74">Email</span>
                <span className="relative">
                  <Mail className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-cream/35" />
                  <input
                    autoComplete="email"
                    className="dark-field w-full pl-11"
                    required
                    type="email"
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                  />
                </span>
              </label>
            ) : null}
            <label className="grid gap-2 text-sm">
              <span className="font-medium text-cream/74">Password</span>
              <span className="relative">
                <LockKeyhole className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-cream/35" />
                <input
                  autoComplete={isSignup ? "new-password" : "current-password"}
                  className="dark-field w-full pl-11"
                  minLength={isSignup ? 8 : undefined}
                  required
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                />
              </span>
            </label>
            {error ? <p className="rounded-2xl border border-red-400/30 bg-red-500/10 p-3 text-sm text-red-100" role="alert">{error}</p> : null}
            <Button className="w-full" disabled={isSubmitting} type="submit">
              {isSubmitting ? "Please wait..." : isSignup ? "Create account" : "Login"}
              <ArrowRight className="h-4 w-4" />
            </Button>
            <div className="text-center text-sm text-cream/58">
              {isSignup ? "Already creating here? " : "New to MeridianScribe? "}
              <Link className="font-semibold text-sunrise hover:underline" href={isSignup ? "/login" : "/signup"}>
                {isSignup ? "Login" : "Start free"}
              </Link>
            </div>
          </form>
        </Card>
      </div>
    </section>
  );
}
