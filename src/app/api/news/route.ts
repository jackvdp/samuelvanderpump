import { NextResponse } from "next/server";
import { fetchNews } from "@/lib/news";

// Keep in step with REVALIDATE_SECONDS in src/lib/news.ts (must be a literal)
export const revalidate = 1800;

export async function GET() {
  try {
    const articles = await fetchNews();
    return NextResponse.json({ articles });
  } catch (error) {
    console.error("Failed to load news", error);
    return NextResponse.json({ articles: [] }, { status: 502 });
  }
}
