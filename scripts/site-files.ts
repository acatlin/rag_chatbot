/**
 * Shared knowledge about which files make up the public site, used by the
 * build, the content checks and the link checkers.
 */
import { readdirSync, statSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const SITE_DIR = join(ROOT, "_site");

/** Folders that are published as they are. */
export const PUBLIC_DIRS = ["lessons", "reference", "assets"] as const;

/** Folder whose contents are zipped into a download for students. */
export const STARTER_KIT_DIR = join(ROOT, "starter-kit");
export const STARTER_KIT_ZIP = "downloads/rag-kit.zip";
export const STARTER_KIT_FOLDER_IN_ZIP = "rag-kit";

/**
 * What never goes into the download, given a path inside starter-kit/ with forward slashes:
 * a real .env (.env.example is safe and ships), anything named "solution", and whatever running
 * the kit leaves behind, so that a local build and a clean checkout make the same archive.
 * runs/.gitkeep is the one exception: it is what makes the empty runs/ folder exist for a student.
 */
export function staysOutOfKit(name: string): boolean {
  if (name === "runs/.gitkeep") {
    return false;
  }
  return (
    /(^|\/)(out|runs|index|__pycache__|\.venv|\.pytest_cache|\.ruff_cache|\.gradio|\.model-cache)\//u.test(name) ||
    /\.pyc$|(^|\/)\.env$|(^|\/)\.env\.(?!example$)[^/]*$/u.test(name) ||
    /solution/iu.test(name)
  );
}

/**
 * The embedding model's own files, given a path inside starter-kit/ with forward slashes: its weights
 * and its vocabulary, shipped exactly as their authors published them. They are data and not prose (the
 * vocabulary lists every punctuation mark, long dashes included), so the checks on wording leave them
 * out. The note on where the model came from and its licence sit beside them, and those are still read.
 */
export function isModelData(name: string): boolean {
  return /^models\/[^/]+\/(?:[^/]+\.safetensors|tokenizer\.json)$/u.test(name);
}

/** Every file under `dir`, as absolute paths, in a stable order. */
export function walk(dir: string): string[] {
  const found: string[] = [];
  for (const name of readdirSync(dir).sort()) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) {
      found.push(...walk(full));
    } else {
      found.push(full);
    }
  }
  return found;
}

/** A path relative to `from`, always with forward slashes. */
export function posixRelative(from: string, to: string): string {
  return relative(from, to).split(sep).join("/");
}

/** Root-level HTML pages of the site (index.html, resources.html, ...). */
export function rootPages(): string[] {
  return readdirSync(ROOT)
    .filter((name) => name.endsWith(".html"))
    .sort()
    .map((name) => join(ROOT, name));
}

/** Every HTML page in the source tree that is published. */
export function sourcePages(): string[] {
  const pages = rootPages();
  for (const dir of ["lessons", "reference"]) {
    const full = join(ROOT, dir);
    try {
      pages.push(...walk(full).filter((file) => file.endsWith(".html")));
    } catch {
      // The folder may not exist yet in a fresh workspace.
    }
  }
  return pages;
}
