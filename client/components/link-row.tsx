"use client";

import { Favicon } from "./favicon";
import { getDomain, getBaseDomain, formatDate } from "@/lib/utils";

interface LinkRowProps {
  title: string;
  created: string | null;
  link: string;
  onDomainClick?: (domain: string) => void;
}

export function LinkRow({ title, created, link, onDomainClick }: LinkRowProps) {
  const domain = getDomain(link);
  const baseDomain = getBaseDomain(link);

  const handleDomainClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    onDomainClick?.(baseDomain);
  };

  return (
    <div className="relative isolate flex items-start justify-between py-1 gap-4">
      <a
        href={link}
        target="_blank"
        className="flex items-start gap-2 min-w-0 group flex-1 after:absolute after:inset-0"
      >
        <span className="mt-1 flex-shrink-0">
          <Favicon domain={domain} />
        </span>
        <strong className="break-word font-medium text-gray-900 dark:text-gray-100 group-hover:text-primary sm:break-normal">
          {title}
        </strong>
      </a>
      <div className="flex items-center gap-3 flex-shrink-0">
        <button
          onClick={handleDomainClick}
          className="relative z-10 hidden sm:block text-xs text-gray-500 dark:text-gray-500 hover:text-primary dark:hover:text-primary"
        >
          {baseDomain}
        </button>
        <p className="font-berkeley text-gray-500 dark:text-gray-500 text-sm whitespace-nowrap">
          {created ? formatDate(created) : ""}
        </p>
      </div>
    </div>
  );
}
