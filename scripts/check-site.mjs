import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";

const dist = resolve("dist");
const jsPath = resolve("dist/js/calculators.js");
const siteJsPath = resolve("dist/js/site.js");
const errors = [];
const warnings = [];

function fail(message) {
  errors.push(message);
}

function warn(message) {
  warnings.push(message);
}

function read(file) {
  return readFileSync(file, "utf8");
}

const REQUIRED = [
  "index.html",
  "bmi-calculator.html",
  "goal-protein-calculator.html",
  "food-protein-calculator.html",
  "calorie-protein-calculator.html",
  "tdee-calculator.html",
  "protein-scoop-calculator.html",
  "calculators.html",
  "blog.html",
  "blog-protein-uk-guide.html",
  "blog-bmi-limitations.html",
  "blog-protein-per-meal.html",
  "about.html",
  "contact.html",
  "glossary.html",
  "disclaimer.html",
  "privacy.html",
  "output.css",
  "js/calculators.js",
  "js/site.js",
  "favicon.ico",
  "favicon.svg",
  "apple-touch-icon.png",
  "icon-192.png",
  "icon-512.png",
  "icon-maskable-512.png",
  "og-image.png",
  "site.webmanifest",
  "robots.txt",
  "sitemap.xml",
  "llms.txt"
];

for (const file of REQUIRED) {
  if (!existsSync(join(dist, file))) fail(`Missing required file: dist/${file}`);
}

const htmlFiles = readdirSync(dist).filter((file) => file.endsWith(".html"));
if (htmlFiles.length !== 17) fail(`Expected 17 HTML pages, found ${htmlFiles.length}: ${htmlFiles.join(", ")}`);

const calculatorPages = new Set([
  "index.html",
  "bmi-calculator.html",
  "goal-protein-calculator.html",
  "food-protein-calculator.html",
  "calorie-protein-calculator.html",
  "tdee-calculator.html",
  "protein-scoop-calculator.html"
]);

const articlePages = new Set([
  "blog-protein-uk-guide.html",
  "blog-bmi-limitations.html",
  "blog-protein-per-meal.html"
]);

const quickAnswerPages = new Set([
  ...calculatorPages,
  "calculators.html",
  "blog.html",
  ...articlePages,
  "glossary.html"
]);

const requiredSchema = {
  "index.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "bmi-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "goal-protein-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "food-protein-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "calorie-protein-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "tdee-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "protein-scoop-calculator.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "WebApplication", "FAQPage", "HowTo"],
  "calculators.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "FAQPage", "ItemList"],
  "blog.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "Blog", "ItemList"],
  "blog-protein-uk-guide.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "BlogPosting", "FAQPage"],
  "blog-bmi-limitations.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "BlogPosting", "FAQPage"],
  "blog-protein-per-meal.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "BlogPosting", "FAQPage"],
  "about.html": ["Organization", "WebSite", "AboutPage", "BreadcrumbList"],
  "contact.html": ["Organization", "WebSite", "ContactPage", "BreadcrumbList", "ContactPoint"],
  "glossary.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList", "DefinedTermSet"],
  "disclaimer.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList"],
  "privacy.html": ["Organization", "WebSite", "WebPage", "BreadcrumbList"]
};

const bannedPhrases = [
  "leverage",
  "seamless",
  "robust",
  "holistic",
  "empower",
  "unlock",
  "delve",
  "furthermore",
  "myriad",
  "plethora",
  "tapestry",
  "testament",
  "game-changer",
  "cutting-edge",
  "state-of-the-art",
  "dive into",
  "shed light",
  "in today's",
  "look no further",
  "evidence-based",
  "evidence-informed",
  "whether you're",
  "it is important to note"
];

const js = existsSync(jsPath) ? read(jsPath) : "";
const jsKeys = new Set();
const jsKeyPattern = /setOut\(\s*[A-Za-z_$][\w$]*\s*,\s*"([^"]+)"/g;
for (const match of js.matchAll(jsKeyPattern)) jsKeys.add(match[1]);

const hiddenKeys = new Set();
const hiddenPattern = /setHidden\(\s*[A-Za-z_$][\w$]*\s*,\s*"([^"]+)"/g;
for (const match of js.matchAll(hiddenPattern)) hiddenKeys.add(match[1]);

if (jsKeys.size === 0) fail("Could not extract any setOut keys from dist/js/calculators.js");

const manifest = JSON.parse(read(join(dist, "site.webmanifest")));
if (manifest.lang !== "en-GB") fail("site.webmanifest lang should be en-GB");
if (!manifest.start_url) fail("site.webmanifest is missing start_url");
for (const icon of manifest.icons || []) {
  const iconPath = join(dist, icon.src.replace(/^\//, ""));
  if (!existsSync(iconPath)) fail(`Manifest icon not found: ${icon.src}`);
}

const robots = read(join(dist, "robots.txt"));
if (!/Sitemap:\s+https:\/\/proteincalculator\.uk\/sitemap\.xml/.test(robots)) {
  fail("robots.txt should reference https://proteincalculator.uk/sitemap.xml");
}
if (!/GPTBot/.test(robots) || !/ClaudeBot/.test(robots) || !/PerplexityBot/.test(robots)) {
  warn("robots.txt does not explicitly list the main AI crawlers; this is optional but useful for GEO");
}

const llms = read(join(dist, "llms.txt"));
if (llms.length < 500) fail("dist/llms.txt looks too short to be useful");
for (const expected of [
  "https://proteincalculator.uk/",
  "https://proteincalculator.uk/bmi-calculator",
  "https://proteincalculator.uk/blog-protein-uk-guide",
  "https://proteincalculator.uk/glossary"
]) {
  if (!llms.includes(expected)) fail(`llms.txt does not mention ${expected}`);
}

const sitemap = read(join(dist, "sitemap.xml"));
const locs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
if (locs.length !== 17) fail(`Sitemap should list 17 URLs, found ${locs.length}`);
for (const loc of locs) {
  if (loc.endsWith(".html")) fail(`Sitemap URL must not include .html: ${loc}`);
  if (!loc.startsWith("https://proteincalculator.uk/")) fail(`Sitemap URL must use the canonical host: ${loc}`);
}
for (const loc of locs) {
  if (loc !== "https://proteincalculator.uk/") {
    const slug = loc.replace("https://proteincalculator.uk/", "");
    if (!existsSync(join(dist, `${slug}.html`))) fail(`Sitemap URL has no matching page: ${loc}`);
  }
}
const locSet = new Set(locs);
if (!locSet.has("https://proteincalculator.uk/")) fail("Sitemap must include the homepage");

for (const file of htmlFiles) {
  const html = read(join(dist, file));
  const label = `dist/${file}`;
  const ids = new Map();
  let internalTarget = null;

  if (!/<html[^>]*\slang="en-GB"/.test(html)) fail(`${label}: missing lang="en-GB" on <html>`);
  if (!/<meta charset="utf-8">/i.test(html)) fail(`${label}: missing UTF-8 charset meta`);
  if (!/<meta name="viewport"/i.test(html)) fail(`${label}: missing viewport meta`);
  if (!/<title>[^<]+<\/title>/.test(html)) fail(`${label}: missing <title>`);
  if (!/<meta name="description" content="[^"]+">/.test(html)) fail(`${label}: missing meta description`);
  if (!/<meta name="author" content="[^"]+">/.test(html)) fail(`${label}: missing author meta`);
  if (!/<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large/.test(html)) {
    fail(`${label}: robots meta should allow large snippets and previews`);
  }
  if (!/<link rel="canonical" href="https:\/\/proteincalculator\.uk\/(?:[a-z0-9-]+)?">/.test(html)) {
    fail(`${label}: canonical URL should be a clean extensionless URL`);
  }
  if (/<link rel="canonical" href="[^"]+\.html"/.test(html)) fail(`${label}: canonical still uses .html`);
  if (!/<link rel="alternate" hreflang="en-GB"/.test(html)) fail(`${label}: missing hreflang en-GB`);
  if (!/<link rel="stylesheet" href="(?:\.\/|\/)?output\.css">/.test(html)) fail(`${label}: missing output.css stylesheet`);
  if (!/<main id="main-content"[^>]*>/.test(html)) fail(`${label}: missing <main id="main-content">`);
  if (!/<a class="skip-link" href="#main-content">/.test(html)) fail(`${label}: missing skip link`);
  if (!/<header class="site-header">/.test(html)) fail(`${label}: missing site header`);
  if (!/<footer /.test(html)) fail(`${label}: missing footer`);
  if (!/<meta name="theme-color" content="#0f766e">/.test(html)) fail(`${label}: missing theme-color meta`);
  if (!/<meta property="og:image" content="https:\/\/proteincalculator\.uk\/og-image\.png">/.test(html)) {
    fail(`${label}: missing og:image`);
  }
  if (!/<meta property="og:image:width" content="1200">/.test(html)) fail(`${label}: missing og:image:width`);
  if (!/<meta property="og:image:height" content="630">/.test(html)) fail(`${label}: missing og:image:height`);
  if (!/<meta name="twitter:card" content="summary_large_image">/.test(html)) fail(`${label}: missing twitter card`);
  if (/<meta name="robots" content="noindex/.test(html)) fail(`${label}: unexpectedly noindex`);
  if (!/<script src="js\/site\.js" defer><\/script>/.test(html)) fail(`${label}: missing deferred js/site.js`);
  if (!/<nav aria-label="Primary"/.test(html)) fail(`${label}: missing primary navigation`);
  if (!/data-nav-dropdown/.test(html)) fail(`${label}: missing hoverable calculators menu`);
  if (!/aria-controls="calculators-menu"/.test(html)) fail(`${label}: calculators menu trigger lacks aria-controls`);
  if (!/id="calculators-menu"/.test(html)) fail(`${label}: calculators menu panel is missing`);

  const h1Count = (html.match(/<h1\b/g) || []).length;
  if (h1Count !== 1) fail(`${label}: expected exactly one <h1>, found ${h1Count}`);

  if (quickAnswerPages.has(file) && !/class="quick-answer/.test(html)) {
    fail(`${label}: missing a visible quick-answer block`);
  }

  if (calculatorPages.has(file)) {
    if (!/<script src="js\/calculators\.js" defer><\/script>/.test(html)) {
      fail(`${label}: calculator page is missing the deferred calculators.js script`);
    }
    if (!/aria-live="polite"/.test(html)) fail(`${label}: calculator page has no polite live region`);
  } else if (/<script src="js\/calculators\.js"/.test(html)) {
    warn(`${label}: loads calculators.js although it has no calculator root`);
  }

  if (html.includes("\u2014")) fail(`${label}: contains a U+2014 em dash`);

  const lower = html.toLowerCase();
  for (const phrase of bannedPhrases) {
    if (lower.includes(phrase)) fail(`${label}: contains robotic phrase "${phrase}"`);
  }

  for (const match of html.matchAll(/\sid="([^"]+)"/g)) {
    const id = match[1];
    ids.set(id, (ids.get(id) || 0) + 1);
  }
  for (const [id, count] of ids) {
    if (count > 1) fail(`${label}: duplicate id "${id}" (${count} occurrences)`);
  }

  for (const match of html.matchAll(/aria-(?:labelledby|describedby)="([^"]+)"/g)) {
    for (const ref of match[1].split(/\s+/)) {
      if (ref && !ids.has(ref)) fail(`${label}: aria reference points to missing id "${ref}"`);
    }
  }

  for (const match of html.matchAll(/data-out="([^"]+)"/g)) {
    const key = match[1];
    if (!jsKeys.has(key)) fail(`${label}: data-out "${key}" is never set by calculators.js`);
  }
  for (const match of html.matchAll(/data-hide="([^"]+)"/g)) {
    const key = match[1];
    if (!hiddenKeys.has(key)) fail(`${label}: data-hide "${key}" is never toggled by calculators.js`);
  }

  const jsonLdPattern = /<script type="application\/ld\+json">([\s\S]*?)<\/script>/g;
  let jsonLdBlocks = 0;
  const schemaTypes = new Set();
  for (const match of html.matchAll(jsonLdPattern)) {
    jsonLdBlocks += 1;
    try {
      const data = JSON.parse(match[1]);
      const graph = Array.isArray(data["@graph"]) ? data["@graph"] : [data];
      for (const node of graph) {
        if (!node["@type"]) fail(`${label}: JSON-LD node is missing @type`);
        const types = Array.isArray(node["@type"]) ? node["@type"] : [node["@type"]];
        for (const type of types) schemaTypes.add(type);
      }
    } catch (error) {
      fail(`${label}: invalid JSON-LD (${error.message})`);
    }
  }
  if (jsonLdBlocks === 0) fail(`${label}: no JSON-LD block`);
  if (jsonLdBlocks > 1) fail(`${label}: more than one JSON-LD block; keep a single @graph for consistency`);

  for (const type of requiredSchema[file] || []) {
    if (!schemaTypes.has(type)) fail(`${label}: JSON-LD is missing required type ${type}`);
  }

  if (/(?:href|src)="\/(?!\/)/.test(html)) {
    fail(`${label}: local href/src uses a root-absolute path; use a relative path so the page previews from file://`);
  }

  for (const match of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
    const url = match[1];
    if (/^(https?:|mailto:|tel:|data:|javascript:)/i.test(url)) continue;
    if (url.startsWith("#")) {
      const id = url.slice(1);
      if (id && !ids.has(id)) fail(`${label}: fragment link points to missing id "#${id}"`);
      continue;
    }
    const path = url.split("#")[0].split("?")[0];
    if (!path) continue;
    const clean = path.replace(/^\.?\//, "");
    const target = clean === "" ? "index.html" : clean;
    if (existsSync(join(dist, target))) continue;
    if (!/\.[a-z0-9]+$/i.test(target) && existsSync(join(dist, `${target}.html`))) {
      warn(`${label}: internal link "${url}" relies on a clean-URL rewrite to ${target}.html`);
      continue;
    }
    fail(`${label}: link "${url}" does not resolve to a file in dist/`);
  }
}

const css = existsSync(join(dist, "output.css")) ? read(join(dist, "output.css")) : "";
if (css && css.length < 5000) fail("dist/output.css looks too small; check the Tailwind build");
if (/@tailwind|@apply/.test(css)) fail("dist/output.css still contains unprocessed Tailwind directives");

if (js) {
  if (!/"use strict"/.test(js)) fail("calculators.js should run in strict mode");
  if (!/data-calculator/.test(js)) fail("calculators.js does not look for [data-calculator] roots");
}
if (existsSync(siteJsPath)) {
  const siteJs = read(siteJsPath);
  if (!/"use strict"/.test(siteJs)) fail("site.js should run in strict mode");
  if (!/data-nav-dropdown/.test(siteJs)) fail("site.js does not initialise the calculators dropdown");
}

if (warnings.length) {
  console.log("\nWarnings:");
  for (const message of warnings) console.log(`  ! ${message}`);
}

if (errors.length) {
  console.error("\nChecks failed:");
  for (const message of errors) console.error(`  x ${message}`);
  console.error(`\n${errors.length} error(s), ${warnings.length} warning(s).`);
  process.exit(1);
}

console.log(`\nAll checks passed: ${htmlFiles.length} pages, ${jsKeys.size} live output keys, ${locs.length} sitemap URLs.`);
if (warnings.length) console.log(`${warnings.length} warning(s), see above.`);
