import Link from "next/link";
import { SiteNav } from "@/components/site-nav";

export default function EngblogsInfoLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-dvh text-gray-900 dark:text-gray-100">
      <header className="border-b border-black/10 px-4 py-3 dark:border-white/10">
        <SiteNav />
      </header>
      <main className="mx-auto max-w-3xl space-y-4 px-4 py-10 text-sm leading-relaxed sm:px-6 [&_a]:text-primary">
        {children}
        <footer className="flex gap-5 border-t border-black/10 pt-6 text-xs text-gray-500 dark:border-white/10">
          <Link href="/engblogs">Engblogs</Link>
          <Link href="/engblogs/privacy">Privacy</Link>
          <Link href="/engblogs/support">Support</Link>
        </footer>
      </main>
    </div>
  );
}
