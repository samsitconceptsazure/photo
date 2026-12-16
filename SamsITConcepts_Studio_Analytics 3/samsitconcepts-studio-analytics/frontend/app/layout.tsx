import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Studio Analytics | SamsITConcepts", description: "Synthetic-data learning pilot" };
export default function Layout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body>{children}</body></html>;
}
