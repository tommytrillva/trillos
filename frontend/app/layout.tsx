import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "Tommy Trill OS",
  description:
    "AI-powered creator operating system — Discover, Evaluate, Package, Produce, Publish, Analyze, Learn.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen antialiased">
        <Sidebar />
        <main className="ml-64 px-8 py-8">{children}</main>
      </body>
    </html>
  );
}
