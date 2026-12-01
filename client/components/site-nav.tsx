import Link from "next/link";
import { ThemeToggle } from "./theme-toggle";

export function SiteNav() {
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3">
      <div className="flex items-center gap-5">
        <Link
          href="/"
          className="font-fransans text-base font-medium text-primary"
        >
          rsrch space
        </Link>
      </div>
      <div className="flex items-center gap-4">
        <Link
          href="https://ishanshah.me"
          className="hidden text-sm text-gray-500 hover:text-primary sm:block"
        >
          A project by Ishan
        </Link>
        <ThemeToggle />
      </div>
    </div>
  );
}
