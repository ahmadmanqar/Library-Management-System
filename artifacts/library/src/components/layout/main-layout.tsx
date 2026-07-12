import { type ReactNode } from "react";
import { Sidebar } from "./sidebar";

export function MainLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-background flex">
      <Sidebar />
      <main className="flex-1 mr-64 min-h-screen overflow-auto">
        {children}
      </main>
    </div>
  );
}
