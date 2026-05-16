"use client";

import { use } from "react";
import { VideoStatus } from "@/components/VideoStatus";
import { Skeleton } from "@/components/ui/skeleton";
import { useVideoStatus } from "@/hooks/useVideoStatus";

export default function VideoPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { video, error } = useVideoStatus(id);

  if (error) {
    return <p className="m-6 rounded-2xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-100">{error}</p>;
  }

  if (!video) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-10">
        <Skeleton className="h-12 max-w-xl" />
        <div className="mt-6 grid gap-5 lg:grid-cols-[1fr_320px]">
          <Skeleton className="aspect-video" />
          <Skeleton className="h-64" />
        </div>
      </div>
    );
  }

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "VideoObject",
    name: video.title,
    uploadDate: video.uploaded_at,
    contentUrl: video.processed_video_url || video.original_video_url,
    inLanguage: video.language
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <VideoStatus video={video} />
    </>
  );
}
