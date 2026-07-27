import type { Metadata, Viewport } from "next";
import "./globals.css";
import Providers from "./providers";

export const metadata: Metadata = {
  title: "Sanju — A conversation with Papa",
  description:
    "A personal companion that remembers, listens, and cares. Talk to Papa anytime.",
  keywords: ["chat", "memorial", "AI companion", "emotional support"],
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
  userScalable: false,
  themeColor: "#075E54",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full">
      <head>
        {/* Google Font: Segoe UI fallback system stack is fine for WhatsApp look */}
      </head>
      <body className="h-full overflow-hidden bg-wa-bg-app">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
