"use client";

import { Download, FileVideo, FolderOpen, MoreHorizontal, Plus, Sparkles, Trash2, TrendingUp, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { deleteVideo, fetchUsageSummary, fetchVideoLibrary, getAccessToken, type UsageSummary, type VideoRecord } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

const statusStyles: Record<VideoRecord["status"], string> = {
  pending: "bg-sunrise/15 text-sunrise",
  processing: "bg-mint/15 text-mint",
  complete: "bg-emerald-400/15 text-emerald-200",
  failed: "bg-red-400/15 text-red-200",
  not_found: "bg-white/10 text-cream/60"
};

const workspaceStats: Array<[LucideIcon, "total" | "complete" | "remaining", string]> = [
  [FileVideo, "total", "Total projects"],
  [TrendingUp, "complete", "Ready to publish"],
  [Sparkles, "remaining", "Uploads remaining"]
];

export default function LibraryPage() {
  const [videos, setVideos] = useState<VideoRecord[]>([]);
  const [usage, setUsage] = useState<UsageSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.allSettled([fetchVideoLibrary(), fetchUsageSummary()])
      .then(([libraryResult, usageResult]) => {
        if (libraryResult.status === "fulfilled") {
          libraryResult.value.forEach((video) => {
            if (video.id && video.token) {
              localStorage.setItem(`video-token:${video.id}`, video.token);
            }
          });
          setVideos(libraryResult.value);
        } else {
          setError(libraryResult.reason instanceof Error ? libraryResult.reason.message : "Unable to load videos.");
        }

        if (usageResult.status === "fulfilled") {
          setUsage(usageResult.value);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const completeCount = useMemo(() => videos.filter((video) => video.status === "complete").length, [videos]);
  const processingCount = useMemo(() => videos.filter((video) => video.status === "processing" || video.status === "pending").length, [videos]);

  async function remove(video: VideoRecord) {
    const token = getAccessToken() || video.token || localStorage.getItem(`video-token:${video.id}`);
    if (!token) {
      setError("Missing token for delete.");
      return;
    }
    try {
      await deleteVideo(video.id, token);
      localStorage.removeItem(`video-token:${video.id}`);
      setVideos((current) => current.filter((item) => item.id !== video.id));
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to delete video.");
    }
  }

  return (
    <section className="px-4 py-10 pb-28 sm:px-6 lg:px-8 lg:py-14">
      <div className="mx-auto max-w-7xl">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">AI creator workspace</p>
            <h1 className="mt-4 text-5xl font-semibold tracking-[-0.04em] text-cream">Your video library, ready for the next edit.</h1>
            <p className="mt-4 max-w-2xl text-base leading-7 text-cream/60">
              Track processing, return to subtitle previews, download completed videos, and keep your caption work organized.
            </p>
          </div>
          <Button asChild size="lg">
            <Link href="/upload">
              <Plus className="h-5 w-5" />
              New upload
            </Link>
          </Button>
        </div>

        {error ? <p className="mt-6 rounded-2xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-100" role="alert">{error}</p> : null}

        <div className="mt-8 grid gap-4 md:grid-cols-3">
          {workspaceStats.map(([Icon, metric, label]) => {
            const value = metric === "total" ? videos.length : metric === "complete" ? completeCount : usage?.videos_remaining ?? processingCount;
            const displayLabel = metric === "remaining" && !usage ? "Processing now" : label;
            return (
            <Card key={label} className="p-5">
              <Icon className="h-5 w-5 text-sunrise" />
              <div className="mt-4 text-3xl font-semibold text-cream">{String(value)}</div>
              <div className="text-sm text-cream/50">{displayLabel}</div>
            </Card>
          );
          })}
        </div>

        <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_340px]">
          <div className="grid gap-4">
            {loading ? (
              Array.from({ length: 3 }).map((_, index) => <Skeleton key={index} className="h-40" />)
            ) : videos.length ? (
              videos.map((video) => (
                <article key={video.id} className="rounded-[1.5rem] border border-white/10 bg-white/[0.06] p-4 shadow-soft backdrop-blur">
                  <div className="flex flex-col gap-4 md:flex-row md:items-center">
                    <Link href={`/video/${video.id}`} className="group relative aspect-video w-full overflow-hidden rounded-2xl bg-gradient-to-br from-[#302538] to-[#10131b] md:w-56">
                      {video.original_video_url || video.processed_video_url ? (
                        <video className="h-full w-full object-cover opacity-80 transition group-hover:scale-105" src={video.processed_video_url || video.original_video_url || undefined} preload="metadata" muted />
                      ) : null}
                      <div className="absolute inset-x-3 bottom-3 rounded-xl bg-black/45 px-3 py-2 text-xs text-white backdrop-blur">
                        Open subtitle workspace
                      </div>
                    </Link>
                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className={cn("rounded-full px-3 py-1 text-xs font-semibold capitalize", statusStyles[video.status])}>
                          {video.status.replace("_", " ")}
                        </span>
                        <span className="rounded-full bg-white/8 px-3 py-1 text-xs text-cream/55">{video.language}</span>
                      </div>
                      <Link className="mt-3 block truncate text-xl font-semibold text-cream hover:text-sunrise" href={`/video/${video.id}`}>
                        {video.title}
                      </Link>
                      <div className="mt-4">
                        <div className="mb-2 flex justify-between text-xs text-cream/52">
                          <span>Processing</span>
                          <span>{video.progress}%</span>
                        </div>
                        <div className="h-2 rounded-full bg-white/10">
                          <div className="h-2 rounded-full bg-gradient-to-r from-sunrise to-mint transition-all" style={{ width: `${Math.min(100, Math.max(0, video.progress))}%` }} />
                        </div>
                      </div>
                    </div>
                    <div className="flex gap-2 md:flex-col">
                      {video.processed_video_url ? (
                        <a className="focus-ring rounded-2xl border border-white/10 bg-white/8 p-3 text-cream hover:bg-white/14" href={video.processed_video_url} download aria-label={`Download ${video.title}`}>
                          <Download className="h-5 w-5" />
                        </a>
                      ) : null}
                      <button className="focus-ring rounded-2xl border border-white/10 bg-white/8 p-3 text-cream hover:bg-white/14" onClick={() => void remove(video)} type="button" aria-label={`Delete ${video.title}`}>
                        <Trash2 className="h-5 w-5" />
                      </button>
                    </div>
                  </div>
                </article>
              ))
            ) : (
              <div className="rounded-[1.5rem] border border-white/10 bg-white/[0.06] p-10 text-center">
                <FolderOpen className="mx-auto h-10 w-10 text-sunrise" />
                <h2 className="mt-4 text-xl font-semibold text-cream">No videos yet</h2>
                <p className="mx-auto mt-2 max-w-sm text-sm leading-6 text-cream/55">Upload your first clip and MeridianScribe will create a workspace around it.</p>
                <Button asChild className="mt-6">
                  <Link href="/upload">Upload a video</Link>
                </Button>
              </div>
            )}
          </div>

          <aside className="space-y-4">
            <Card className="p-5">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-cream">AI assistant</h2>
                <MoreHorizontal className="h-5 w-5 text-cream/42" />
              </div>
              <div className="mt-4 space-y-3 text-sm text-cream/62">
                <p className="rounded-2xl bg-white/8 p-3">Generate social captions from completed videos.</p>
                <p className="rounded-2xl bg-white/8 p-3">Suggest hooks, hashtags, and SEO titles.</p>
                <p className="rounded-2xl bg-white/8 p-3">Preview grammar and tone corrections in the editor.</p>
              </div>
            </Card>
            <Card className="p-5">
              <h2 className="font-semibold text-cream">Workspace health</h2>
              <p className="mt-3 text-sm leading-6 text-cream/58">
                Projects keep their existing backend statuses while the redesigned workspace adds richer context for creators.
              </p>
            </Card>
          </aside>
        </div>
      </div>
    </section>
  );
}
