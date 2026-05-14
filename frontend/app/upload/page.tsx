import type { Metadata } from "next";
import { Clock3, FileVideo, ShieldCheck, Sparkles } from "lucide-react";
import { VideoUploader } from "@/components/VideoUploader";
import { Card } from "@/components/ui/card";

export const metadata: Metadata = {
  title: "Upload"
};

export default function UploadPage() {
  return (
    <section id="top" className="px-4 py-10 pb-28 sm:px-6 lg:px-8 lg:py-14">
      <div className="mx-auto max-w-7xl">
        <div className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr] lg:items-end">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">Creator upload</p>
            <h1 className="cinematic-text mt-4 text-5xl font-semibold tracking-[-0.04em] text-cream sm:text-6xl">
              Bring in the raw cut. Let AI shape the captions.
            </h1>
            <p className="mt-5 max-w-2xl text-lg leading-8 text-cream/64">
              Upload a video, choose the speech language, and MeridianScribe will preserve the existing processing pipeline while giving creators a cleaner path into review and export.
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {[
              [FileVideo, "500 MB", "per file"],
              [Clock3, "1-5 min", "typical jobs"],
              [ShieldCheck, "Token", "protected access"]
            ].map(([Icon, value, label]) => (
              <Card key={value as string} className="p-4">
                <Icon className="h-5 w-5 text-sunrise" />
                <div className="mt-3 text-xl font-semibold text-cream">{value as string}</div>
                <div className="text-xs text-cream/50">{label as string}</div>
              </Card>
            ))}
          </div>
        </div>

        <div className="mt-10 rounded-[2rem] border border-white/10 bg-white/[0.06] p-3 shadow-glass backdrop-blur-xl">
          <VideoUploader />
        </div>

        <div className="mt-8 grid gap-4 md:grid-cols-3">
          {[
            ["Upload", "Native drag/drop and mobile file selection feed the existing upload endpoint."],
            ["Generate", "Progress is still tracked through websocket updates with polling fallback."],
            ["Review", "Completed jobs open in the new editor-style workspace for preview and export."]
          ].map(([title, body], index) => (
            <div key={title} className="rounded-2xl border border-white/10 bg-white/[0.05] p-5">
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-sunrise text-sm font-bold text-ink">
                {index + 1}
              </div>
              <h2 className="mt-4 font-semibold text-cream">{title}</h2>
              <p className="mt-2 text-sm leading-6 text-cream/56">{body}</p>
            </div>
          ))}
        </div>

        <div className="fixed inset-x-4 bottom-20 z-40 md:hidden">
          <a href="#top" className="focus-ring flex items-center justify-center gap-2 rounded-2xl bg-sunrise px-4 py-3 text-sm font-semibold text-ink shadow-warm">
            <Sparkles className="h-4 w-4" />
            Ready when your file is selected
          </a>
        </div>
      </div>
    </section>
  );
}
