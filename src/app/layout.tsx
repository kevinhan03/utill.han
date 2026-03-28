import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "utill.han",
  description: "utill.han",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
