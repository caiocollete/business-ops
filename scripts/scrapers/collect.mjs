import { chromium } from "playwright";

const [, , source, niche, limitRaw, extraRaw] = process.argv;

if (!source || !niche || !limitRaw) {
  console.error("Usage: node scripts/scrapers/collect.mjs <source> <niche> <limit> [extra_json]");
  process.exit(1);
}

const limit = Number.parseInt(limitRaw, 10);
const extra = extraRaw ? JSON.parse(extraRaw) : {};

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({
  userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
});
const page = await context.newPage();

try {
  let items = [];
  if (source === "product_hunt") {
    items = await scrapeProductHunt(page, niche, limit);
  } else if (source === "g2") {
    items = await scrapeG2(page, niche, limit);
  } else if (source === "reddit") {
    items = await scrapeReddit(page, niche, limit);
  } else if (source === "y_combinator") {
    items = await scrapeYCombinator(page, niche, limit, extra);
  } else {
    throw new Error(`Unsupported source: ${source}`);
  }
  process.stdout.write(JSON.stringify({ items }, null, 2));
} finally {
  await context.close();
  await browser.close();
}

async function scrapeProductHunt(page, niche, limit) {
  const url = `https://www.producthunt.com/search?q=${encodeURIComponent(niche)}`;
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
  await page.waitForTimeout(2500);

  return await page.evaluate((maxItems) => {
    const anchors = Array.from(document.querySelectorAll('a[href*="/posts/"]'));
    const seen = new Set();
    const rows = [];

    for (const anchor of anchors) {
      const href = anchor.href;
      if (!href || seen.has(href)) continue;
      const card = anchor.closest("article, li, div");
      const text = card ? card.innerText.trim() : anchor.innerText.trim();
      const lines = text.split("\n").map((line) => line.trim()).filter(Boolean);
      const name = (anchor.textContent || lines[0] || "").trim();
      if (!name || name.length < 2) continue;
      seen.add(href);
      rows.push({
        name,
        url: href,
        website: href,
        category: "Product Hunt launch",
        description: lines.slice(1, 3).join(" ").slice(0, 400),
        signals: lines.filter((line) => /\d/.test(line)).slice(0, 3),
      });
      if (rows.length >= maxItems) break;
    }
    return rows;
  }, limit);
}

async function scrapeG2(page, niche, limit) {
  const url = `https://www.g2.com/search?query=${encodeURIComponent(niche)}`;
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
  await page.waitForTimeout(3000);

  return await page.evaluate((maxItems) => {
    const anchors = Array.from(document.querySelectorAll('a[href*="/products/"]'));
    const seen = new Set();
    const rows = [];

    for (const anchor of anchors) {
      const href = anchor.href;
      if (!href || seen.has(href)) continue;
      const card = anchor.closest("article, li, div");
      const text = card ? card.innerText.trim() : anchor.innerText.trim();
      const lines = text.split("\n").map((line) => line.trim()).filter(Boolean);
      const name = (anchor.textContent || lines[0] || "").trim();
      if (!name || name.length < 2) continue;
      seen.add(href);
      rows.push({
        name,
        url: href,
        website: href,
        category: "G2 product listing",
        description: lines.slice(1, 4).join(" ").slice(0, 400),
        signals: lines.filter((line) => /review|star|rating/i.test(line)).slice(0, 3),
      });
      if (rows.length >= maxItems) break;
    }
    return rows;
  }, limit);
}

async function scrapeReddit(page, niche, limit) {
  const url = `https://www.reddit.com/search/?q=${encodeURIComponent(niche)}&type=link`;
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
  await page.waitForTimeout(3000);

  return await page.evaluate((maxItems) => {
    const anchors = Array.from(document.querySelectorAll('a[href*="/comments/"]'));
    const seen = new Set();
    const rows = [];

    for (const anchor of anchors) {
      const href = anchor.href;
      if (!href || seen.has(href)) continue;
      const text = (anchor.textContent || "").trim();
      if (!text || text.length < 10) continue;
      seen.add(href);
      rows.push({
        name: text.slice(0, 140),
        url: href,
        website: href,
        category: "Reddit discussion",
        description: text.slice(0, 400),
        signals: [],
      });
      if (rows.length >= maxItems) break;
    }
    return rows;
  }, limit);
}

async function scrapeYCombinator(page, niche, limit, extra) {
  const slugs = Array.isArray(extra.slugs) && extra.slugs.length ? extra.slugs : ["b2b"];
  const seen = new Set();
  const rows = [];

  for (const slug of slugs) {
    const url = `https://www.ycombinator.com/companies/industry/${encodeURIComponent(slug)}`;
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
    await page.waitForTimeout(2500);

    const currentRows = await page.evaluate(({ maxItems, currentSlug }) => {
      const anchors = Array.from(document.querySelectorAll('a[href^="/companies/"]'));
      const localSeen = new Set();
      const data = [];

      for (const anchor of anchors) {
        const href = anchor.getAttribute("href") || "";
        if (!href || href === "/companies" || href.startsWith("/companies/industry/") || localSeen.has(href)) {
          continue;
        }
        const card = anchor.closest("article, li, div");
        const text = card ? card.innerText.trim() : anchor.innerText.trim();
        const lines = text.split("\n").map((line) => line.trim()).filter(Boolean);
        const name = (anchor.textContent || lines[0] || "").trim();
        if (!name || name.length < 2) continue;
        localSeen.add(href);
        data.push({
          name,
          url: new URL(href, window.location.origin).href,
          website: new URL(href, window.location.origin).href,
          category: currentSlug,
          description: lines.slice(1, 4).join(" ").slice(0, 400),
          signals: [`YC directory industry: ${currentSlug}`],
        });
        if (data.length >= maxItems) break;
      }
      return data;
    }, { maxItems: limit, currentSlug: slug });

    for (const row of currentRows) {
      if (!seen.has(row.url)) {
        seen.add(row.url);
        rows.push(row);
      }
      if (rows.length >= limit) return rows;
    }
  }

  return rows;
}
