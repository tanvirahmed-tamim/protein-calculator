#!/usr/bin/env node
// Run a Python script using whichever Python executable is available.
// Local Windows uses "python"; Cloudflare's Linux build image usually has
// "python3". Set PYTHON to force a specific interpreter.
import { spawnSync } from "node:child_process";

const args = process.argv.slice(2);
if (args.length === 0) {
  console.error("Usage: node scripts/py.mjs <script.py> [args...]");
  process.exit(2);
}

const candidates = process.env.PYTHON
  ? [process.env.PYTHON]
  : ["python", "python3", "py"];

for (const command of candidates) {
  const probe = spawnSync(command, ["--version"], { stdio: "ignore" });
  if (probe.error || probe.status !== 0) continue;
  const result = spawnSync(command, args, { stdio: "inherit" });
  if (result.error) {
    console.error(`Failed to run ${command}: ${result.error.message}`);
    process.exit(1);
  }
  process.exit(result.status ?? 1);
}

console.error(
  "Python 3.11 or newer was not found. Install Python or set the PYTHON environment variable."
);
process.exit(1);
