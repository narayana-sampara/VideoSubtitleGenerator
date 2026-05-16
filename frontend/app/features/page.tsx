import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "Features"
};

export default function FeaturesPage() {
  return (
    <FooterPageContent
      eyebrow="Product"
      title="Creator-native AI subtitle features"
      description="MeridianScribe pairs the existing upload, processing, and download workflow with a premium creator interface for cinematic caption production."
      details={[
        {
          title: "AI subtitle generation",
          body: "Upload supported video formats and generate synchronized subtitles for Malay, Thai, Vietnamese, English, Hindi, Spanish, and additional configured speech languages."
        },
        {
          title: "Cinematic review workspace",
          body: "Preview processed video, timing, assistant suggestions, subtitle exports, and creator actions from a focused editor-style surface."
        },
        {
          title: "Processing visibility",
          body: "Each job reports progress through extraction, transcription, alignment, and rendering using websocket updates with polling fallback."
        },
        {
          title: "AI creator workspace",
          body: "Completed and in-progress uploads are organized as project cards with direct access to status, downloads, deletion, and subtitle review."
        }
      ]}
    />
  );
}
