"use client";

import { motion } from "framer-motion";
import { ArrowRight, BadgeCheck, Captions, Clapperboard, Globe2, Languages, Play, Sparkles, Wand2, Zap } from "lucide-react";
import Link from "next/link";
import { VideoUploader } from "@/components/VideoUploader";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Waveform } from "@/components/ui/waveform";

const features = [
  ["AI subtitle generation", "Generate clean captions from creator videos in minutes.", Captions],
  ["Multi-language captions", "Prepare global content with language-aware workflows.", Languages],
  ["Speaker detection preview", "Plan edits around voices, roles, and conversational beats.", BadgeCheck],
  ["Translation studio", "Preview localization flows for captions and social copy.", Globe2],
  ["Word-level timeline", "Review timing with cinematic blocks and waveform context.", Clapperboard],
  ["AI correction assistant", "Rewrite, fix grammar, suggest hooks, and polish captions.", Wand2],
  ["Export formats", "Download processed video and expose SRT-style outputs where available.", ArrowRight],
  ["Smart clips", "Surface short-form ideas from the strongest moments.", Zap]
];

const testimonials = [
  ["Maya R.", "Documentary editor", "MeridianScribe makes captions feel like part of the film, not an afterthought."],
  ["Jon Bell", "Course creator", "The workflow removes hours from every launch and keeps my videos polished."],
  ["Ari Tan", "Short-form producer", "It feels built for creators who care about pace, tone, and reach."]
];

const logos = ["Northstar Studio", "FrameLab", "Creator House", "Signal School", "Atlas Media"];

export default function HomePage() {
  return (
    <div className="overflow-hidden pb-24 md:pb-0">
      <section className="relative px-4 pb-16 pt-10 sm:px-6 lg:px-8 lg:pb-24 lg:pt-18">
        <div className="absolute left-1/2 top-20 -z-10 h-[34rem] w-[34rem] -translate-x-1/2 rounded-full bg-sunrise/20 blur-3xl" />
        <div className="mx-auto grid max-w-7xl items-center gap-10 lg:grid-cols-[1fr_0.9fr]">
          <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.7 }}>
            <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/8 px-3 py-1.5 text-sm text-cream/72 backdrop-blur">
              <Sparkles className="h-4 w-4 text-sunrise" />
              AI captions with human rhythm
            </div>
            <h1 className="cinematic-text mt-6 max-w-4xl text-5xl font-semibold leading-[0.95] tracking-[-0.03em] text-cream sm:text-6xl lg:text-7xl">
              Turn every video into global content.
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-cream/68 sm:text-xl">
              MeridianScribe helps creators generate cinematic subtitles, polish language, and move from raw upload to publish-ready video without losing the human voice.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button asChild size="lg">
                <Link href="/upload">
                  Start subtitling
                  <ArrowRight className="h-5 w-5" />
                </Link>
              </Button>
              <Button asChild variant="secondary" size="lg">
                <a href="#demo">
                  <Play className="h-5 w-5" />
                  Watch workflow
                </a>
              </Button>
            </div>
            <div className="mt-10 grid max-w-xl grid-cols-3 gap-3">
              {[
                ["4.8x", "faster edits"],
                ["36+", "languages"],
                ["95%", "less manual timing"]
              ].map(([value, label]) => (
                <div key={label} className="rounded-2xl border border-white/10 bg-white/7 p-4 backdrop-blur">
                  <div className="text-2xl font-semibold text-cream">{value}</div>
                  <div className="mt-1 text-xs text-cream/52">{label}</div>
                </div>
              ))}
            </div>
          </motion.div>

          <motion.div
            className="relative"
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.15, duration: 0.7 }}
          >
            <Card className="relative overflow-hidden p-4 sm:p-5">
              <div className="absolute inset-0 bg-gradient-to-br from-white/12 via-transparent to-sunrise/12" />
              <div className="relative rounded-[1.4rem] border border-white/10 bg-ink/66 p-3">
                <div className="aspect-video overflow-hidden rounded-2xl bg-gradient-to-br from-[#27212a] via-[#151922] to-[#0b0d12]">
                  <div className="flex h-full flex-col justify-between p-5">
                    <div className="flex items-center justify-between text-xs text-cream/58">
                      <span>Studio preview</span>
                      <span className="rounded-full bg-mint/15 px-2 py-1 text-mint">AI active</span>
                    </div>
                    <div>
                      <div className="mx-auto max-w-md rounded-2xl bg-black/40 px-4 py-3 text-center text-xl font-semibold leading-tight text-white shadow-soft backdrop-blur">
                        Subtitles that feel cinematic.
                      </div>
                      <Waveform className="mx-auto mt-5 justify-center" />
                    </div>
                    <div className="grid grid-cols-3 gap-2 text-xs">
                      {["Translate", "Style", "Export"].map((item) => (
                        <span key={item} className="rounded-xl border border-white/10 bg-white/8 px-3 py-2 text-center text-cream/70">
                          {item}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="mt-4">
                  <VideoUploader compact />
                </div>
              </div>
            </Card>
          </motion.div>
        </div>
      </section>

      <section className="px-4 py-10 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="flex flex-col gap-6 border-y border-white/10 py-8 md:flex-row md:items-center md:justify-between">
            <p className="text-sm font-medium text-cream/60">Trusted by creators worldwide</p>
            <div className="flex flex-wrap gap-3 text-sm text-cream/48">
              {logos.map((logo) => (
                <span key={logo} className="rounded-full border border-white/10 bg-white/5 px-4 py-2">
                  {logo}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="max-w-3xl">
            <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">Creator tools</p>
            <h2 className="cinematic-text mt-4 text-4xl font-semibold tracking-[-0.03em] text-cream sm:text-5xl">
              Everything around the caption becomes part of the creative workflow.
            </h2>
          </div>
          <div className="mt-10 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {features.map(([title, body, Icon], index) => (
              <motion.article
                key={title as string}
                className="group rounded-2xl border border-white/10 bg-white/[0.06] p-5 backdrop-blur transition hover:-translate-y-1 hover:bg-white/[0.1]"
                initial={{ opacity: 0, y: 18 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-80px" }}
                transition={{ delay: index * 0.03 }}
              >
                <Icon className="h-6 w-6 text-sunrise transition group-hover:scale-110" />
                <h3 className="mt-5 text-base font-semibold text-cream">{title as string}</h3>
                <p className="mt-3 text-sm leading-6 text-cream/58">{body as string}</p>
              </motion.article>
            ))}
          </div>
        </div>
      </section>

      <section id="demo" className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-7xl gap-8 lg:grid-cols-[0.8fr_1.2fr]">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.2em] text-mint">Live product demo</p>
            <h2 className="mt-4 text-4xl font-semibold tracking-[-0.03em] text-cream">Upload. Generate. Edit. Export.</h2>
            <p className="mt-4 text-base leading-7 text-cream/62">
              The v1 editor preserves today&apos;s processing pipeline while previewing the richer AI-native editing surface MeridianScribe is designed around.
            </p>
          </div>
          <Card className="overflow-hidden p-4">
            <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
              <div className="rounded-2xl bg-black/35 p-4">
                <div className="aspect-video rounded-2xl bg-gradient-to-br from-[#302538] to-[#10131b] p-4">
                  <div className="flex h-full flex-col justify-end">
                    <div className="rounded-2xl bg-black/45 p-4 text-center text-xl font-semibold text-white backdrop-blur">
                      Your story, now readable everywhere.
                    </div>
                  </div>
                </div>
                <div className="mt-4 flex gap-2 overflow-x-auto pb-2">
                  {["Upload", "Transcribe", "Align", "Style", "Export"].map((step, index) => (
                    <span key={step} className="shrink-0 rounded-full border border-white/10 bg-white/8 px-4 py-2 text-sm text-cream/68">
                      {index + 1}. {step}
                    </span>
                  ))}
                </div>
                <Waveform className="mt-3" />
              </div>
              <div className="space-y-3">
                {[
                  ["Grammar", "Tightened 3 captions for clarity."],
                  ["Hook", "Suggested a stronger first subtitle."],
                  ["Social", "Generated short caption and hashtags."]
                ].map(([title, body]) => (
                  <div key={title} className="rounded-2xl border border-white/10 bg-white/8 p-4">
                    <div className="text-sm font-semibold text-cream">{title}</div>
                    <p className="mt-2 text-sm leading-5 text-cream/58">{body}</p>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        </div>
      </section>

      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="grid gap-4 md:grid-cols-3">
            {testimonials.map(([name, role, quote]) => (
              <Card key={name} className="p-6">
                <div className="flex items-center gap-3">
                  <div className="flex h-11 w-11 items-center justify-center rounded-full bg-gradient-to-br from-sunrise to-mint text-sm font-bold text-ink">
                    {name.slice(0, 2)}
                  </div>
                  <div>
                    <div className="font-semibold text-cream">{name}</div>
                    <div className="text-xs text-cream/48">{role}</div>
                  </div>
                </div>
                <p className="mt-5 text-sm leading-6 text-cream/68">&ldquo;{quote}&rdquo;</p>
              </Card>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
