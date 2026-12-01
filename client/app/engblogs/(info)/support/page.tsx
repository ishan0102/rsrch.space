import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Support · Engblogs · rsrch space",
  alternates: { canonical: "https://rsrch.space/engblogs/support" },
};

import Link from "next/link";

export default function Support() {
  return (
    <>
      <h1 className="text-2xl font-medium tracking-tight">Support</h1>
      <p>
        If you&apos;re experiencing issues with engblogs, we&apos;re here to
        help! Please send an email to{" "}
        <Link
          className="text-primary hover:text-indigo-400"
          href="mailto:ishan0102@gmail.com?subject=Engblogs Support Request"
        >
          ishan0102@gmail.com
        </Link>
        .
      </p>
    </>
  );
}
