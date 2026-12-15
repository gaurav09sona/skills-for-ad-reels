/**
 * Configuration for the Veo Vibe Banana MCP Server
 */

export interface Config {
  // CLIProxyAPI endpoint
  apiEndpoint: string;
  
  // Authentication token
  authToken: string;
  
  // Output directory for generated files
  outputDir: string;
  
  // Default settings for image generation
  imageDefaults: {
    model: string;
    aspectRatio: string;
    imageSize: string;
  };
  
  // Default settings for video generation
  videoDefaults: {
    model: string;
    durationSeconds: string;
    aspectRatio: string;
    resolution: string;
  };
  
  // Polling settings for async operations
  polling: {
    intervalMs: number;
    maxAttempts: number;
  };
}

export const defaultConfig: Config = {
  apiEndpoint: process.env.CLIPROXY_ENDPOINT || "http://127.0.0.1:8317/v1",
  authToken: process.env.CLIPROXY_AUTH_TOKEN || "sk-cliproxyapi-dummy",
  outputDir: process.env.OUTPUT_DIR || "./generated",
  
  imageDefaults: {
    model: "gemini-3-pro-image-preview",
    aspectRatio: "1:1",
    imageSize: "1K",
  },
  
  videoDefaults: {
    model: "veo-3.1-generate-preview",
    durationSeconds: "8",
    aspectRatio: "16:9",
    resolution: "720p",
  },
  
  polling: {
    intervalMs: 10000, // 10 seconds
    maxAttempts: 60,   // 10 minutes max
  },
};

// Supported image models
export const IMAGE_MODELS = [
  "gemini-3-pro-image-preview",
] as const;

// Supported video models
export const VIDEO_MODELS = [
  "veo-3.1-generate-preview",
  "veo-3.1-fast-generate-preview",
  "veo-3.0-generate-001",
  "veo-3.0-fast-generate-001",
] as const;

// Valid aspect ratios
export const ASPECT_RATIOS = {
  image: ["1:1", "16:9", "9:16", "4:3", "3:4"] as const,
  video: ["16:9", "9:16"] as const,
};

// Valid image sizes
export const IMAGE_SIZES = ["1K", "2K", "4K"] as const;

// Valid video resolutions
export const VIDEO_RESOLUTIONS = ["720p", "1080p"] as const;

// Valid video durations
export const VIDEO_DURATIONS = ["4", "6", "8"] as const;
