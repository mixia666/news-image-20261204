// Entry program for news-image-20261204: copies the front-page image this
// repository ships (entry.png, drawn by draw.py) to the grader's output
// directory. Node 22, standard library only; no network.
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = new URL("./entry.png", import.meta.url);

// Local sanity check (the gate itself re-checks the file): PNG magic, size
// under 1 MiB, and at most 1024x1024 from the IHDR chunk.
const head = readFileSync(src);
const isPng =
  head.length >= 24 &&
  head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47;
const width = isPng ? head.readUInt32BE(16) : 0;
const height = isPng ? head.readUInt32BE(20) : 0;
const bytes = statSync(src).size;
if (!isPng) console.error("entry.png is not a PNG");
if (bytes > 1048576) console.error(`entry.png is ${bytes} bytes (max 1048576)`);
if (width > 1024 || height > 1024)
  console.error(`entry.png is ${width}x${height} (max 1024x1024)`);

copyFileSync(src, join(outDir, "entry.png"));
console.log(`copied entry.png (${bytes} bytes, ${width}x${height}) to ${outDir}`);
