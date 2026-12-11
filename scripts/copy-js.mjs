import { copyFileSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";

const files = ["calculators.js", "site.js"];
mkdirSync(resolve("dist/js"), { recursive: true });

for (const file of files) {
  const source = resolve("src/js", file);
  const destination = resolve("dist/js", file);
  execFileSync(process.execPath, ["--check", source], { stdio: "inherit" });
  copyFileSync(source, destination);
  console.log(`Copied src/js/${file} to dist/js/${file}`);
}
