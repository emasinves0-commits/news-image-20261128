// main.ts — entrypoint for the news-image-20261128 bounty.
// Copies the pre-rendered poster (entry.png) into $MAKEFUN_OUTPUT_DIR.
// The poster is drawn deterministically by draw28.py (PIL + Noto Sans
// Condensed); this file performs no generation, only a verified copy.
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, statSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "out";
const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");

const buf = readFileSync(src);
if (buf.length > 1024 * 1024) {
  throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB limit`);
}
if (buf.length === 0) {
  throw new Error("entry.png is empty");
}
const hash = createHash("sha256").update(buf).digest("hex");

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const written = statSync(dst);
console.log(`entry.png -> ${dst} (${written.size} bytes, sha256 ${hash})`);
