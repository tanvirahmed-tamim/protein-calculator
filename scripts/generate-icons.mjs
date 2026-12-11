import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import sharp from "sharp";

const dist = resolve("dist");
mkdirSync(dist, { recursive: true });

const markPath = resolve("src/mark.svg");
const teal = { r: 15, g: 118, b: 110, alpha: 1 };
const paper = { r: 248, g: 250, b: 252, alpha: 1 };

const sizes = [16, 32, 48];
const pngs = [];

for (const size of sizes) {
  const buffer = await sharp(markPath).resize(size, size).png().toBuffer();
  pngs.push({ size, buffer });
  await sharp(buffer).toFile(resolve(dist, `icon-${size}.png`));
}

async function makeIco(entries) {
  const header = Buffer.alloc(6);
  header.writeUInt16LE(0, 0);
  header.writeUInt16LE(1, 2);
  header.writeUInt16LE(entries.length, 4);

  let offset = 6 + entries.length * 16;
  const directory = entries.map(({ size, buffer }) => {
    const entry = Buffer.alloc(16);
    entry[0] = size >= 256 ? 0 : size;
    entry[1] = size >= 256 ? 0 : size;
    entry[2] = 0;
    entry[3] = 0;
    entry.writeUInt16LE(1, 4);
    entry.writeUInt16LE(32, 6);
    entry.writeUInt32LE(buffer.length, 8);
    entry.writeUInt32LE(offset, 12);
    offset += buffer.length;
    return entry;
  });

  return Buffer.concat([header, ...directory, ...entries.map((e) => e.buffer)]);
}

const ico = await makeIco(pngs);
copyFileSync(markPath, resolve(dist, "favicon.svg"));
writeFileSync(resolve(dist, "favicon.ico"), ico);

const appleMark = await sharp(markPath).resize(160, 160).png().toBuffer();
await sharp({ create: { width: 180, height: 180, channels: 4, background: teal } })
  .composite([{ input: appleMark, left: 10, top: 10 }])
  .png()
  .toFile(resolve(dist, "apple-touch-icon.png"));

await sharp(markPath).resize(192, 192).png().toFile(resolve(dist, "icon-192.png"));
await sharp(markPath).resize(512, 512).png().toFile(resolve(dist, "icon-512.png"));

const maskMark = await sharp(markPath).resize(400, 400).png().toBuffer();
await sharp({ create: { width: 512, height: 512, channels: 4, background: teal } })
  .composite([{ input: maskMark, left: 56, top: 56 }])
  .png()
  .toFile(resolve(dist, "icon-maskable-512.png"));

const markBase64 = readFileSync(markPath).toString("base64");
const ogSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="#f8fafc"/>
  <rect width="1200" height="8" fill="#0f766e"/>
  <image href="data:image/svg+xml;base64,${markBase64}" x="80" y="72" width="88" height="88"/>
  <text x="188" y="128" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="27" font-weight="600" fill="#0f172a">protein<tspan font-weight="400">calculator</tspan><tspan fill="#0f766e">.uk</tspan></text>
  <text x="80" y="292" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="62" font-weight="650" fill="#0f172a">Protein, BMI &amp; TDEE,</text>
  <text x="80" y="366" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="62" font-weight="650" fill="#0f172a">made for UK units.</text>
  <text x="80" y="448" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="25" fill="#475569">Free, private, evidence-informed calculators for UK adults.</text>
  <rect x="80" y="510" width="1040" height="1" fill="#e2e8f0"/>
  <text x="80" y="556" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="20" font-weight="600" fill="#0f766e">proteincalculator.uk</text>
  <text x="1120" y="556" text-anchor="end" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="20" fill="#475569">No accounts. No tracking.</text>
</svg>`;

await sharp(Buffer.from(ogSvg)).png().toFile(resolve(dist, "og-image.png"));

console.log("Generated favicon.svg, favicon.ico, Apple touch icon, PNG icons and og-image.png");
