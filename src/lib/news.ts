// Latest press coverage, pulled from the Google News RSS search feed.
// No API key needed; results are cached by Next for REVALIDATE_SECONDS.

export type NewsArticle = {
  title: string;
  link: string;
  source: string;
  publishedAt: string; // ISO date
};

export const REVALIDATE_SECONDS = 1800;

const QUERY = '"Sam Vanderpump" OR "Samuel Vanderpump"';
const FEED_URL = `https://news.google.com/rss/search?q=${encodeURIComponent(QUERY)}&hl=en-GB&gl=GB&ceid=GB:en`;
export const NEWS_SEARCH_URL = `https://news.google.com/search?q=${encodeURIComponent(QUERY)}&hl=en-GB&gl=GB&ceid=GB:en`;

const ENTITIES: Record<string, string> = {
  amp: "&",
  lt: "<",
  gt: ">",
  quot: '"',
  apos: "'",
  nbsp: " ",
};

function decode(text: string): string {
  return text
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/&#x([0-9a-f]+);/gi, (_, hex) => String.fromCodePoint(parseInt(hex, 16)))
    .replace(/&#(\d+);/g, (_, dec) => String.fromCodePoint(parseInt(dec, 10)))
    .replace(/&([a-z]+);/gi, (m, name) => ENTITIES[name.toLowerCase()] ?? m)
    .trim();
}

function tag(item: string, name: string): string {
  const match = item.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)</${name}>`, "i"));
  return match ? decode(match[1]) : "";
}

export function parseNewsFeed(xml: string, limit = 8): NewsArticle[] {
  const items = xml.match(/<item>[\s\S]*?<\/item>/gi) ?? [];
  const seen = new Set<string>();
  const articles: NewsArticle[] = [];

  for (const item of items) {
    const source = tag(item, "source");
    let title = tag(item, "title");
    // Google News appends " - Publisher" to every headline
    if (source && title.endsWith(` - ${source}`)) {
      title = title.slice(0, -(source.length + 3));
    }
    const link = tag(item, "link");
    const date = new Date(tag(item, "pubDate"));
    if (!title || !link.startsWith("http") || Number.isNaN(date.getTime())) continue;

    const key = title.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);

    articles.push({ title, link, source, publishedAt: date.toISOString() });
  }

  return articles
    .sort((a, b) => b.publishedAt.localeCompare(a.publishedAt))
    .slice(0, limit);
}

export async function fetchNews(limit = 8): Promise<NewsArticle[]> {
  const res = await fetch(FEED_URL, {
    next: { revalidate: REVALIDATE_SECONDS },
    headers: { "User-Agent": "Mozilla/5.0 (compatible; samuelvanderpump-site)" },
  });
  if (!res.ok) throw new Error(`News feed responded ${res.status}`);
  return parseNewsFeed(await res.text(), limit);
}
