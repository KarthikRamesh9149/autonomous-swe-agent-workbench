import "./globals.css";
import type { Metadata } from "next";
import { Nav } from "../components/Nav";

export const metadata: Metadata = {
  title: "Autonomous SWE Agent Workbench",
  description: "Controlled AI software-engineering agent platform"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="grid min-h-screen grid-cols-[260px_1fr]">
          <Nav />
          <main className="px-8 py-6">{children}</main>
        </div>
      </body>
    </html>
  );
}
