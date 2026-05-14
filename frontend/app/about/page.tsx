import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "About"
};

export default function AboutPage() {
  return (
    <FooterPageContent
      eyebrow="Support"
      title="About MeridianScribe"
      description="MeridianScribe is an AI creator platform for fast, beautiful, globally ready subtitles and video localization workflows."
      details={[
        {
          title: "Built for video teams",
          body: "The app is designed for creators, educators, marketers, and video teams that need subtitled videos without hand-editing every caption."
        },
        {
          title: "Simple workflow",
          body: "Upload a video, choose the speech language, monitor processing, and download the rendered result from the workspace."
        },
        {
          title: "Human AI",
          body: "The interface is designed to make automation feel understandable, calm, and useful for real creator decisions."
        },
        {
          title: "Practical output",
          body: "Processed subtitle videos travel cleanly across social, learning, chat, and internal publishing platforms."
        }
      ]}
    />
  );
}
