import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "FAQ"
};

export default function FaqPage() {
  return (
    <FooterPageContent
      eyebrow="Support"
      title="Frequently Asked Questions"
      description="Answers to common questions about upload formats, processing, language selection, and downloading completed MeridianScribe videos."
      details={[
        {
          title: "Which video formats are supported?",
          body: "The upload workflow accepts common formats including MP4, WebM, MOV, AVI, and MKV."
        },
        {
          title: "How long does processing take?",
          body: "Most videos complete in a few minutes, depending on file size, duration, audio quality, and current processing load."
        },
        {
          title: "Where do completed videos appear?",
          body: "Processed videos are available from the library, where each item shows its status, progress, language, and available actions."
        },
        {
          title: "Can I delete uploaded videos?",
          body: "Yes. The library includes a delete action for removing video records when they are no longer needed."
        }
      ]}
    />
  );
}
