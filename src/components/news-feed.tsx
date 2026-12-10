"use client";

import { useEffect, useState } from "react";
import { NEWS_SEARCH_URL, type NewsArticle } from "@/lib/news";

const textStyle = {
  fontFamily: "var(--font-inter)",
  fontWeight: 500,
} as const;

const dateFormat = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

export default function NewsFeed() {
  const [articles, setArticles] = useState<NewsArticle[] | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    fetch("/api/news")
      .then((res) => (res.ok ? res.json() : Promise.reject(res.status)))
      .then((data: { articles: NewsArticle[] }) => {
        if (!cancelled) setArticles(data.articles);
      })
      .catch(() => {
        if (!cancelled) setFailed(true);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="space-y-6">
      {articles === null && !failed && (
        <p className="text-white/50" style={{ ...textStyle, fontSize: "16px" }}>
          Loading the latest headlines…
        </p>
      )}

      {articles && articles.length > 0 && (
        <ul className="space-y-5">
          {articles.map((article) => (
            <li key={article.link} className="space-y-1">
              <a
                href={article.link}
                target="_blank"
                rel="noopener noreferrer"
                className="text-white hover:opacity-70 transition-opacity"
                style={{ ...textStyle, fontWeight: 600, fontSize: "16px", lineHeight: "1.4" }}
              >
                {article.title}
              </a>
              <p className="text-white/60" style={{ ...textStyle, fontSize: "14px" }}>
                {[article.source, dateFormat.format(new Date(article.publishedAt))].filter(Boolean).join(" · ")}
              </p>
            </li>
          ))}
        </ul>
      )}

      {(failed || (articles && articles.length === 0)) && (
        <p className="text-white/70" style={{ ...textStyle, fontSize: "16px" }}>
          Headlines are unavailable right now.
        </p>
      )}

      <a
        href={NEWS_SEARCH_URL}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-block text-white underline hover:opacity-70 transition-opacity"
        style={{ ...textStyle, fontSize: "16px" }}
      >
        See all coverage →
      </a>
    </div>
  );
}
