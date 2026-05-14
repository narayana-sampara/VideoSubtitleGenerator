"use client";

import { Check, Loader2, Sparkles } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { createCheckoutSession, fetchSubscriptionPlans, type SubscriptionPlan } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export default function PricingPage() {
  const [plans, setPlans] = useState<SubscriptionPlan[]>([]);
  const [loadingPlan, setLoadingPlan] = useState<SubscriptionPlan["plan"] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSubscriptionPlans()
      .then(setPlans)
      .catch(() => setPlans([]));
  }, []);

  async function checkout(plan: "pro" | "enterprise") {
    setLoadingPlan(plan);
    setError(null);
    try {
      const session = await createCheckoutSession(plan);
      window.location.href = session.url;
    } catch (err) {
      setError(err instanceof Error ? err.message : "Checkout is not available yet.");
    } finally {
      setLoadingPlan(null);
    }
  }

  const displayPlans = plans.length
    ? plans
    : [
        { plan: "free", name: "Guest", monthly_video_limit: 3, monthly_processing_seconds: 1800, max_video_duration_seconds: 600, stripe_configured: false },
        { plan: "pro", name: "Creator", monthly_video_limit: 40, monthly_processing_seconds: 28800, max_video_duration_seconds: 1800, stripe_configured: false },
        { plan: "enterprise", name: "Studio", monthly_video_limit: 200, monthly_processing_seconds: 144000, max_video_duration_seconds: 7200, stripe_configured: false }
      ] satisfies SubscriptionPlan[];

  return (
    <section className="px-4 py-14 pb-28 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="max-w-3xl">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">Pricing</p>
          <h1 className="mt-4 text-5xl font-semibold tracking-[-0.04em] text-cream">Plans for creators moving fast.</h1>
          <p className="mt-5 text-lg leading-8 text-cream/62">
            Start with the existing upload workflow, then scale into recurring subtitle production as your library grows.
          </p>
        </div>

        {error ? <p className="mt-6 rounded-2xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-100" role="alert">{error}</p> : null}

        <div className="mt-10 grid gap-5 md:grid-cols-3">
          {displayPlans.map((plan) => {
            const highlighted = plan.plan === "pro";
            const canCheckout = plan.plan === "pro" || plan.plan === "enterprise";
            return (
              <Card key={plan.plan} className={`p-6 ${highlighted ? "border-sunrise/40 bg-sunrise/10" : ""}`}>
                <div className="flex items-center justify-between gap-3">
                  <h2 className="text-xl font-semibold text-cream">{plan.name}</h2>
                  {highlighted ? <Sparkles className="h-5 w-5 text-sunrise" /> : null}
                </div>
                <p className="mt-5 text-4xl font-semibold tracking-[-0.03em] text-cream">
                  {plan.plan === "free" ? "$0" : plan.stripe_configured ? "Upgrade" : "Contact"}
                </p>
                <ul className="mt-6 space-y-3 text-sm text-cream/62">
                  <li className="flex gap-2"><Check className="h-4 w-4 text-mint" />{plan.monthly_video_limit} videos per month</li>
                  <li className="flex gap-2"><Check className="h-4 w-4 text-mint" />{Math.round(plan.monthly_processing_seconds / 60)} processing minutes</li>
                  <li className="flex gap-2"><Check className="h-4 w-4 text-mint" />Up to {Math.round(plan.max_video_duration_seconds / 60)} min per video</li>
                </ul>
                <div className="mt-7">
                  {plan.plan === "free" ? (
                    <Button asChild className="w-full" variant="secondary">
                      <Link href="/upload">Start free</Link>
                    </Button>
                  ) : plan.stripe_configured && canCheckout ? (
                    <Button className="w-full" onClick={() => void checkout(plan.plan as "pro" | "enterprise")} disabled={loadingPlan === plan.plan}>
                      {loadingPlan === plan.plan ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                      Upgrade
                    </Button>
                  ) : (
                    <Button asChild className="w-full" variant="secondary">
                      <a href="mailto:contact@meridianscribe.com">Contact sales</a>
                    </Button>
                  )}
                </div>
              </Card>
            );
          })}
        </div>
      </div>
    </section>
  );
}
