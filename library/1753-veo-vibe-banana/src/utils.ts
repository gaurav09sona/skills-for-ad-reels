/**
 * Utility functions for file operations and data handling
 */

import * as fs from "fs";
import * as path from "path";

/**
 * Ensure a directory exists, creating it if necessary
 */
export function ensureDir(dirPath: string): void {
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
  }
}

/**
 * Generate a unique filename with timestamp
 */
export function generateFilename(prefix: string, extension: string): string {
  const timestamp = new Date().toISOString().replace(/[:.]/g, "-");
  const random = Math.random().toString(36).substring(2, 8);
  return `${prefix}_${timestamp}_${random}.${extension}`;
}

/**
 * Extract base64 data and mime type from a data URL
 */
export function parseDataUrl(dataUrl: string): { mimeType: string; base64Data: string } | null {
  const match = dataUrl.match(/^data:([^;]+);base64,(.+)$/);
  if (!match) {
    return null;
  }
  return {
    mimeType: match[1],
    base64Data: match[2],
  };
}

/**
 * Save base64 data to a file
 */
export function saveBase64ToFile(
  dataUrl: string,
  outputDir: string,
  prefix: string
): string | null {
  const parsed = parseDataUrl(dataUrl);
  if (!parsed) {
    return null;
  }

  // Determine extension from mime type
  const mimeToExt: Record<string, string> = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
    "image/gif": "gif",
    "video/mp4": "mp4",
    "video/webm": "webm",
  };

  const extension = mimeToExt[parsed.mimeType] || "bin";
  const filename = generateFilename(prefix, extension);
  const filePath = path.join(outputDir, filename);

  ensureDir(outputDir);

  const buffer = Buffer.from(parsed.base64Data, "base64");
  fs.writeFileSync(filePath, buffer);

  return filePath;
}

/**
 * Format file size for display
 */
export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Sleep for a specified duration
 */
export function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * Get absolute path, resolving relative paths from cwd
 */
export function getAbsolutePath(inputPath: string): string {
  if (path.isAbsolute(inputPath)) {
    return inputPath;
  }
  return path.resolve(process.cwd(), inputPath);
}

/**
 * Get MIME type from file extension
 */
export function getMimeTypeFromExtension(filePath: string): string {
  const ext = path.extname(filePath).toLowerCase();
  const extToMime: Record<string, string> = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".svg": "image/svg+xml",
  };
  return extToMime[ext] || "image/png";
}

/**
 * Check if a string is a URL
 */
export function isUrl(str: string): boolean {
  return str.startsWith("http://") || str.startsWith("https://");
}

/**
 * Check if a string is a data URL
 */
export function isDataUrl(str: string): boolean {
  return str.startsWith("data:");
}

/**
 * Convert an image source to a data URL
 * Supports: file paths, URLs, and existing data URLs
 */
export async function imageSourceToDataUrl(source: string): Promise<string> {
  // Already a data URL
  if (isDataUrl(source)) {
    return source;
  }

  // URL - fetch and convert
  if (isUrl(source)) {
    const response = await fetch(source);
    if (!response.ok) {
      throw new Error(`Failed to fetch image from URL: ${response.statusText}`);
    }
    const buffer = await response.arrayBuffer();
    const base64 = Buffer.from(buffer).toString("base64");
    const contentType = response.headers.get("content-type") || "image/png";
    return `data:${contentType};base64,${base64}`;
  }

  // File path - read and convert
  const absolutePath = getAbsolutePath(source);
  if (!fs.existsSync(absolutePath)) {
    throw new Error(`Image file not found: ${absolutePath}`);
  }

  const buffer = fs.readFileSync(absolutePath);
  const base64 = buffer.toString("base64");
  const mimeType = getMimeTypeFromExtension(absolutePath);
  return `data:${mimeType};base64,${base64}`;
}

/**
 * Convert multiple image sources to data URLs
 */
export async function imageSourcesToDataUrls(sources: string[]): Promise<string[]> {
  return Promise.all(sources.map(imageSourceToDataUrl));
}
