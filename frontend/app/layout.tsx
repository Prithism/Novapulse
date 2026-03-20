import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NovaPulse - Contactless Vitals Monitoring",
  description: "Real-time contactless health vitals monitoring using remote photoplethysmography",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full" suppressHydrationWarning>
      <body className="min-h-full bg-background text-text antialiased">
        {children}
      </body>
    </html>
  );
}