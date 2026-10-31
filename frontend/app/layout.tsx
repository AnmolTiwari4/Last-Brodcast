import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Last Broadcast — Bhopal: Voices Across Time",
  description: "A digital historical archive of Bhopal, its stories, and the voices that carry them.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
