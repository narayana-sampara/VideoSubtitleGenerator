import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "Languages"
};

export default function LanguagesPage() {
  return (
    <FooterPageContent
      eyebrow="Product"
      title="Supported languages"
      description="MeridianScribe keeps language selection connected to the backend language registry while presenting it as a creator-friendly localization workflow."
      details={[
        {
          title: "Regional coverage",
          body: "Malay, Thai, and Vietnamese remain first-class targets for transcription and subtitle rendering."
        },
        {
          title: "Additional languages",
          body: "English, Hindi, Spanish, and other configured speech languages can be processed when selected during upload."
        },
        {
          title: "Mixed production workflows",
          body: "Creators working with multilingual interviews, courses, launches, and social content can route each upload through the source language."
        },
        {
          title: "Language metadata",
          body: "The selected language is retained with each video record so the library and editor remain easy to scan."
        }
      ]}
    />
  );
}
