"use client";

import { Bot, Captions, CheckCircle2, Download, Languages, Loader2, MessageSquareText, Scissors, Sparkles, TriangleAlert, Wand2 } from "lucide-react";
import type { VideoRecord } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Waveform } from "@/components/ui/waveform";
import { VideoPlayer } from "./VideoPlayer";

const demoSegments = [
  { speaker: "Host", start: "00:03", text: "Turn every video into global content.", tone: "Hook" },
  { speaker: "Guest", start: "00:08", text: "Subtitles should match the feeling of the cut.", tone: "Warm" },
  { speaker: "Host", start: "00:14", text: "AI handles the timing so creators stay in flow.", tone: "Clear" }
];

const suggestions = [
  ["Fix grammar", "Polish 2 captions without changing voice.", Wand2],
  ["Translate", "Prepare a Hindi caption pass from this transcript.", Languages],
  ["Create hook", "Generate 5 short-form openers from the first 15 seconds.", Sparkles],
  ["Clip idea", "Mark a 22-second highlight for socials.", Scissors]
];

export function VideoStatus({ video }: { video: VideoRecord }) {
  const isProcessing = video.status === "pending" || video.status === "processing";

  return (
    <section className="px-4 py-8 pb-28 sm:px-6 lg:px-8 lg:py-10">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-white/8 px-3 py-1 text-xs font-semibold uppercase tracking-[0.16em] text-sunrise">Subtitle workspace</span>
              <span className="rounded-full bg-white/8 px-3 py-1 text-xs text-cream/55">{video.language}</span>
            </div>
            <h1 className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-cream sm:text-5xl">{video.title}</h1>
          </div>
          {video.processed_video_url ? (
            <Button asChild>
              <a href={video.processed_video_url} download>
                <Download className="h-5 w-5" />
                Download video
              </a>
            </Button>
          ) : null}
        </div>

        <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_360px]">
          <div className="space-y-5">
            <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_280px]">
              <Card className="overflow-hidden p-3">
                <VideoPlayer video={video} />
              </Card>
              <Card className="p-5">
                <div className="flex items-center justify-between gap-3">
                  <h2 className="font-semibold text-cream">Processing</h2>
                  {isProcessing ? <Loader2 className="h-5 w-5 animate-spin text-sunrise" /> : <CheckCircle2 className="h-5 w-5 text-mint" />}
                </div>
                <dl className="mt-5 grid gap-4 text-sm">
                  <div>
                    <dt className="text-cream/45">Status</dt>
                    <dd className="mt-1 font-semibold capitalize text-cream">{video.status.replace("_", " ")}</dd>
                  </div>
                  <div>
                    <dt className="text-cream/45">Language</dt>
                    <dd className="mt-1 font-semibold text-cream">{video.language}</dd>
                  </div>
                </dl>
                <div className="mt-5" aria-live="polite">
                  <div className="mb-2 flex justify-between text-sm text-cream/60">
                    <span>Pipeline progress</span>
                    <span>{video.progress}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-white/10">
                    <div className="h-2 rounded-full bg-gradient-to-r from-sunrise to-mint transition-all" style={{ width: `${Math.min(100, Math.max(0, video.progress))}%` }} />
                  </div>
                </div>
                {video.error_message ? (
                  <div className="mt-4 flex gap-2 rounded-2xl border border-red-400/30 bg-red-500/10 p-3 text-sm text-red-100" role="alert">
                    <TriangleAlert className="h-4 w-4 shrink-0" />
                    <span>{video.error_message}</span>
                  </div>
                ) : null}
              </Card>
            </div>

            <Card className="overflow-hidden p-5">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h2 className="flex items-center gap-2 font-semibold text-cream">
                    <Captions className="h-5 w-5 text-sunrise" />
                    Timeline editor preview
                  </h2>
                  <p className="mt-1 text-sm text-cream/50">Demo-only word and speaker editing surface for v1.</p>
                </div>
                <div className="flex gap-2 overflow-x-auto pb-1">
                  {["Captions", "Style", "Translate", "Export"].map((item) => (
                    <button key={item} className="focus-ring shrink-0 rounded-xl border border-white/10 bg-white/8 px-3 py-2 text-xs text-cream/68" type="button">
                      {item}
                    </button>
                  ))}
                </div>
              </div>
              <Waveform className="mt-5" active={isProcessing} />
              <div className="mt-5 grid min-w-full gap-3 overflow-x-auto pb-2 lg:grid-cols-3">
                {demoSegments.map((segment) => (
                  <article key={segment.start} className="min-w-64 rounded-2xl border border-white/10 bg-black/20 p-4">
                    <div className="flex items-center justify-between text-xs">
                      <span className="rounded-full bg-sunrise/15 px-2 py-1 font-semibold text-sunrise">{segment.speaker}</span>
                      <span className="text-cream/42">{segment.start}</span>
                    </div>
                    <p className="mt-4 text-lg font-semibold leading-snug text-cream">{segment.text}</p>
                    <div className="mt-4 text-xs text-cream/48">{segment.tone} tone</div>
                  </article>
                ))}
              </div>
            </Card>
          </div>

          <aside className="space-y-5">
            <Card className="p-5">
              <h2 className="flex items-center gap-2 font-semibold text-cream">
                <Bot className="h-5 w-5 text-mint" />
                AI assistant
              </h2>
              <div className="mt-4 space-y-3">
                {suggestions.map(([title, body, Icon]) => (
                  <button key={title as string} className="focus-ring w-full rounded-2xl border border-white/10 bg-white/8 p-4 text-left transition hover:bg-white/12" type="button">
                    <div className="flex items-center gap-3">
                      <Icon className="h-5 w-5 text-sunrise" />
                      <span className="font-semibold text-cream">{title as string}</span>
                    </div>
                    <p className="mt-2 text-sm leading-5 text-cream/55">{body as string}</p>
                  </button>
                ))}
              </div>
            </Card>

            <Card className="p-5">
              <h2 className="flex items-center gap-2 font-semibold text-cream">
                <MessageSquareText className="h-5 w-5 text-sunrise" />
                Export panel
              </h2>
              <div className="mt-4 space-y-2 text-sm">
                {video.subtitle_urls?.length ? (
                  video.subtitle_urls.map((subtitle) => (
                    <a key={`${subtitle.language}-${subtitle.url}`} className="focus-ring flex items-center justify-between rounded-2xl bg-white/8 px-4 py-3 text-cream/70 hover:bg-white/12" href={subtitle.url || "#"} download>
                      <span>{subtitle.language.toUpperCase()} subtitle</span>
                      <Download className="h-4 w-4" />
                    </a>
                  ))
                ) : (
                  <p className="rounded-2xl bg-white/8 p-4 text-cream/55">Subtitle file exports appear here when the backend returns subtitle URLs.</p>
                )}
              </div>
            </Card>
          </aside>
        </div>
      </div>
    </section>
  );
}
