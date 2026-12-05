// News front page for 4 December 2026 — entry program.
//
// What this repo ships: entry.png, a one-page newspaper front page drawn by
// draw.py (PIL, no photos). The six stories on the page were picked for
// breadth, not drama alone: one lead (the Sarov blast — the day's biggest
// loss of life, with a nuclear-safety angle), two diplomacy rows (the fake
// Burnham–Macron call, Rubio on Russia), two conflict rows (the Houthi
// strike in Riyadh, the Gaza peace force), and a foot strip of three short
// items (Papua, Venezuela, Sydney). This program does not redraw anything:
// it hands the finished page to the grader, after checking the file still
// meets the competition limits.
//
// Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// Node 22, standard library only, no network.

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

// --- competition limits (from the kit) ---
const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024; // px, either side
const MIN_HEADER_BYTES = 24; // bytes needed to read the IHDR chunk

// PNG signature, per the PNG spec.
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const ENTRY_FILE = "entry.png";
const DEFAULT_OUTPUT_DIR = "/output";

function resolveOutputDir(): string {
  return process.env.MAKEFUN_OUTPUT_DIR ?? DEFAULT_OUTPUT_DIR;
}

function entryPath(): URL {
  return new URL(`./${ENTRY_FILE}`, import.meta.url);
}

interface PageInfo {
  bytes: number;
  width: number;
  height: number;
}

// Returns null when the bytes are not a PNG at all.
function readPageInfo(data: Buffer): PageInfo | null {
  if (data.length < MIN_HEADER_BYTES) return null;
  if (!PNG_MAGIC.every((byte, i) => data[i] === byte)) return null;
  return {
    bytes: data.length,
    width: data.readUInt32BE(16),
    height: data.readUInt32BE(20),
  };
}

function checkLimits(info: PageInfo): string[] {
  const problems: string[] = [];
  if (info.bytes > MAX_BYTES) {
    problems.push(`${ENTRY_FILE} is ${info.bytes} bytes (max ${MAX_BYTES})`);
  }
  if (info.width > MAX_SIDE || info.height > MAX_SIDE) {
    problems.push(
      `${ENTRY_FILE} is ${info.width}x${info.height} (max ${MAX_SIDE}x${MAX_SIDE})`,
    );
  }
  return problems;
}

// One place for every complaint about the page: not a PNG, or over a limit.
function validatePage(data: Buffer): { info: PageInfo | null; problems: string[] } {
  const info = readPageInfo(data);
  if (info === null) return { info, problems: [`${ENTRY_FILE} is not a PNG`] };
  return { info, problems: checkLimits(info) };
}

function describePage(info: PageInfo | null): string {
  if (info === null) return ENTRY_FILE;
  return `${ENTRY_FILE} (${info.bytes} bytes, ${info.width}x${info.height})`;
}

function main(): void {
  const outDir = resolveOutputDir();
  const data = readFileSync(entryPath());
  const { info, problems } = validatePage(data);
  for (const problem of problems) console.error(problem);
  mkdirSync(outDir, { recursive: true });
  copyFileSync(entryPath(), join(outDir, ENTRY_FILE));
  console.log(`copied ${describePage(info)} to ${outDir}`);
}

main();
