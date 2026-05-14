"use client";

import { CheckCircle2, ChevronRight, FileVideo, Languages, Loader2, UploadCloud, Wand2, X } from "lucide-react";
import { useRouter } from "next/navigation";
import type React from "react";
import { useEffect, useMemo, useState } from "react";
import { fetchSupportedLanguages } from "@/lib/api";
import { useVideoUpload } from "@/hooks/useVideoUpload";
import { Button } from "@/components/ui/button";
import { Waveform } from "@/components/ui/waveform";
import { cn } from "@/lib/utils";

const fallbackLanguages = [
  { value: "auto", label: "Auto detect" },
  { value: "en", label: "English" },
  { value: "hi", label: "Hindi" },
  { value: "ta", label: "Tamil" },
  { value: "te", label: "Telugu" },
  { value: "es", label: "Spanish" },
  { value: "ms", label: "Malay" },
  { value: "th", label: "Thai" },
  { value: "vi", label: "Vietnamese" }
];

interface VideoUploaderProps {
  compact?: boolean;
}

export function VideoUploader({ compact = false }: VideoUploaderProps) {
  const router = useRouter();
  const { upload, isUploading, error } = useVideoUpload();
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("auto");
  const [files, setFiles] = useState<File[]>([]);
  const [languageOptions, setLanguageOptions] = useState(fallbackLanguages);
  const [dragging, setDragging] = useState(false);
  const previewUrl = useMemo(() => (files[0] ? URL.createObjectURL(files[0]) : null), [files]);

  useEffect(() => {
    let isMounted = true;

    fetchSupportedLanguages()
      .then((items) => {
        if (!isMounted || !items.length) {
          return;
        }

        setLanguageOptions([
          fallbackLanguages[0],
          ...items.map((item) => ({ value: item.code, label: item.name }))
        ]);
      })
      .catch(() => {
        if (isMounted) {
          setLanguageOptions(fallbackLanguages);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!files.length) {
      return;
    }
    const results = [];
    for (const [index, file] of files.entries()) {
      const baseTitle = title.trim() || file.name.replace(/\.[^/.]+$/, "");
      const videoTitle = files.length > 1 ? `${baseTitle} ${index + 1}` : baseTitle;
      results.push(await upload({ title: videoTitle, language, file }));
    }
    const result = results[0];
    router.push(`/video/${result.video.id}`);
  }

  function updateFiles(fileList: FileList | null) {
    if (!fileList) {
      setFiles([]);
      return;
    }
    setFiles(Array.from(fileList));
  }

  function handleDrop(event: React.DragEvent<HTMLLabelElement>) {
    event.preventDefault();
    setDragging(false);
    updateFiles(event.dataTransfer.files);
  }

  const uploadSurface = (
    <label
      className={cn(
        "focus-ring group relative flex min-h-[18rem] cursor-pointer flex-col items-center justify-center overflow-hidden rounded-[1.4rem] border border-dashed p-6 text-center transition",
        compact
          ? "border-white/15 bg-white/[0.06] hover:border-sunrise/70 hover:bg-white/[0.1]"
          : "border-ink/15 bg-gradient-to-br from-white to-panel hover:border-sunrise hover:shadow-warm",
        dragging && "scale-[0.99] border-sunrise bg-sunrise/10"
      )}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_15%,rgba(255,179,108,.24),transparent_34%)] opacity-80" />
      <div className={cn("relative flex h-16 w-16 items-center justify-center rounded-3xl", compact ? "bg-white/10 text-sunrise" : "bg-ink text-sunrise")}>
        <UploadCloud className="h-8 w-8" />
      </div>
      <span className={cn("relative mt-5 text-lg font-semibold", compact ? "text-cream" : "text-ink")}>
        Drop your video here
      </span>
      <span className={cn("relative mt-2 max-w-xs text-sm leading-6", compact ? "text-cream/55" : "text-ink/58")}>
        MP4, WebM, MOV, AVI, or MKV. Select multiple files to queue creator batches.
      </span>
      <input
        className="sr-only"
        type="file"
        accept="video/*"
        multiple
        onChange={(event) => updateFiles(event.target.files)}
      />
    </label>
  );

  return (
    <form onSubmit={submit} className={cn("grid gap-5", !compact && "lg:grid-cols-[minmax(0,1fr)_380px]")}>
      <div className={cn("rounded-[1.6rem]", compact ? "" : "bg-white/70 p-2 shadow-soft")}>
        {previewUrl ? (
          <div className="relative overflow-hidden rounded-[1.4rem] bg-black">
            <video className="aspect-video w-full" src={previewUrl} controls />
            <button
              className="focus-ring absolute right-3 top-3 rounded-full bg-black/55 p-2 text-white backdrop-blur"
              type="button"
              aria-label="Remove selected video"
              onClick={() => setFiles([])}
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        ) : (
          uploadSurface
        )}
      </div>

      <aside className={cn("rounded-[1.6rem] border p-5", compact ? "border-white/10 bg-white/[0.05]" : "border-line bg-white text-ink shadow-sm")}>
        <div className="flex items-center gap-3">
          <div className={cn("rounded-2xl p-3", compact ? "bg-white/10 text-sunrise" : "bg-panel text-coral")}>
            <Wand2 className="h-5 w-5" />
          </div>
          <div>
            <h2 className={cn("font-semibold", compact ? "text-cream" : "text-ink")}>AI setup</h2>
            <p className={cn("text-xs", compact ? "text-cream/48" : "text-ink/48")}>Real upload, status, and processing API</p>
          </div>
        </div>

        <div className="mt-5 grid gap-4">
          <label className="grid gap-2 text-sm">
            <span className={cn("font-medium", compact ? "text-cream/75" : "text-ink/75")}>Project title</span>
            <input
              className={compact ? "dark-field" : "light-field"}
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Launch trailer, interview, course lesson"
            />
          </label>
          <label className="grid gap-2 text-sm">
            <span className={cn("flex items-center gap-2 font-medium", compact ? "text-cream/75" : "text-ink/75")}>
              <Languages className="h-4 w-4" />
              Speech language
            </span>
            <select
              className={compact ? "dark-field" : "light-field"}
              value={language}
              onChange={(event) => setLanguage(event.target.value)}
            >
              {languageOptions.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>
          </label>

          {files.length ? (
            <div className={cn("rounded-2xl border p-3 text-sm", compact ? "border-white/10 bg-white/8 text-cream/75" : "border-line bg-panel text-ink/70")}>
              <div className="flex items-center gap-2 font-medium">
                <CheckCircle2 className="h-4 w-4 text-mint" />
                {files.length} file{files.length > 1 ? "s" : ""} ready
              </div>
              <ul className="mt-3 max-h-28 space-y-2 overflow-auto">
                {files.map((item) => (
                  <li key={`${item.name}-${item.size}`} className="flex items-center gap-2 truncate">
                    <FileVideo className="h-4 w-4 shrink-0 text-sunrise" />
                    <span className="truncate">{item.name}</span>
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <div className={cn("rounded-2xl border p-3", compact ? "border-white/10 bg-white/8" : "border-line bg-panel")}>
              <Waveform className="h-12" active={false} />
            </div>
          )}

          {error ? (
            <p className="rounded-2xl border border-red-400/30 bg-red-500/10 px-4 py-3 text-sm text-red-200" role="alert">
              {error}
            </p>
          ) : null}

          <Button className="w-full" disabled={!files.length || isUploading} type="submit" variant={compact ? "primary" : "dark"}>
            {isUploading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Uploading
              </>
            ) : (
              <>
                Upload and generate
                <ChevronRight className="h-4 w-4" />
              </>
            )}
          </Button>
        </div>
      </aside>
    </form>
  );
}
