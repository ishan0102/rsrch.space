import type { Metadata } from "next";
import HomeClient from "@/components/home-client";
import { getEngblogEntries } from "@/lib/engblogs";

export const revalidate = 21600;
export const metadata: Metadata = {
  title: "rsrch space",
  alternates: { canonical: "https://rsrch.space/engblogs" },
  robots: { index: false, follow: false },
};

export default async function Engblogs() {
  return <HomeClient entries={await getEngblogEntries()} />;
}
