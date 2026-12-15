#!/usr/bin/env node
/**
 * Veo Vibe Banana - MCP Server for Image and Video Generation
 * 
 * Uses CLIProxyAPI at 127.0.0.1:8317/v1 to generate images (Imagen)
 * and videos (Veo) using Google's generative AI models.
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  type Tool,
} from "@modelcontextprotocol/sdk/types.js";
import { CLIProxyAPIClient } from "./client.js";
import {
  IMAGE_MODELS,
  VIDEO_MODELS,
  ASPECT_RATIOS,
  IMAGE_SIZES,
  VIDEO_RESOLUTIONS,
  VIDEO_DURATIONS,
  defaultConfig,
} from "./config.js";

// Initialize the client
const client = new CLIProxyAPIClient();

// Define the available tools
const tools: Tool[] = [
  {
    name: "generate_image",
    description: `Generate an image using Google Imagen via CLIProxyAPI.

Creates AI-generated images based on text prompts. The image is saved to the output directory and returned as a base64 data URL.

REFERENCE IMAGES: You can provide reference images to guide the generation. Reference images can be:
- File paths (absolute or relative)
- URLs (http:// or https://)
- Base64 data URLs (data:image/...)

Use cases for reference images:
- Style transfer: Generate an image in the style of reference images
- Image editing: Modify or enhance existing images
- Composition: Combine elements from multiple reference images

Supported models: ${IMAGE_MODELS.join(", ")}
Supported aspect ratios: ${ASPECT_RATIOS.image.join(", ")}
Supported sizes: ${IMAGE_SIZES.join(", ")}`,
    inputSchema: {
      type: "object",
      properties: {
        prompt: {
          type: "string",
          description: "Text description of the image to generate",
        },
        reference_images: {
          type: "array",
          items: { type: "string" },
          description: "Array of reference images (file paths, URLs, or data URLs) to guide generation",
        },
        model: {
          type: "string",
          description: `Model to use for generation. Default: ${defaultConfig.imageDefaults.model}`,
          enum: IMAGE_MODELS,
        },
        aspect_ratio: {
          type: "string",
          description: `Aspect ratio of the generated image. Default: ${defaultConfig.imageDefaults.aspectRatio}`,
          enum: ASPECT_RATIOS.image,
        },
        image_size: {
          type: "string",
          description: `Size/resolution of the generated image. Default: ${defaultConfig.imageDefaults.imageSize}`,
          enum: IMAGE_SIZES,
        },
        output_dir: {
          type: "string",
          description: `Directory to save the generated image. Default: ${defaultConfig.outputDir}`,
        },
        save_to_file: {
          type: "boolean",
          description: "Whether to save the image to a file. Default: true",
        },
      },
      required: ["prompt"],
    },
  },
  {
    name: "generate_video",
    description: `Generate a video using Google Veo via CLIProxyAPI.

Creates AI-generated videos based on text prompts. The video is saved to the output directory and returned as a base64 data URL.

IMAGE-TO-VIDEO: You can provide reference images to create videos from still images. Reference images can be:
- File paths (absolute or relative)
- URLs (http:// or https://)
- Base64 data URLs (data:image/...)

Use cases for reference images:
- Animate a still image: Bring a photo or artwork to life
- Character animation: Animate a character from a reference image
- Scene transition: Create video transitions between images

NOTE: Video generation may take 1-5 minutes as it uses an asynchronous API.

Supported models: ${VIDEO_MODELS.join(", ")}
Supported aspect ratios: ${ASPECT_RATIOS.video.join(", ")}
Supported resolutions: ${VIDEO_RESOLUTIONS.join(", ")}
Supported durations: ${VIDEO_DURATIONS.join("s, ")}s`,
    inputSchema: {
      type: "object",
      properties: {
        prompt: {
          type: "string",
          description: "Text description of the video to generate",
        },
        reference_images: {
          type: "array",
          items: { type: "string" },
          description: "Array of reference images (file paths, URLs, or data URLs) for image-to-video generation",
        },
        model: {
          type: "string",
          description: `Model to use for generation. Default: ${defaultConfig.videoDefaults.model}`,
          enum: VIDEO_MODELS,
        },
        duration_seconds: {
          type: "string",
          description: `Duration of the video in seconds. Default: ${defaultConfig.videoDefaults.durationSeconds}`,
          enum: VIDEO_DURATIONS,
        },
        aspect_ratio: {
          type: "string",
          description: `Aspect ratio of the generated video. Default: ${defaultConfig.videoDefaults.aspectRatio}`,
          enum: ASPECT_RATIOS.video,
        },
        resolution: {
          type: "string",
          description: `Resolution of the generated video. Default: ${defaultConfig.videoDefaults.resolution}`,
          enum: VIDEO_RESOLUTIONS,
        },
        negative_prompt: {
          type: "string",
          description: "What NOT to include in the video (e.g., 'cartoon, low quality')",
        },
        output_dir: {
          type: "string",
          description: `Directory to save the generated video. Default: ${defaultConfig.outputDir}`,
        },
        save_to_file: {
          type: "boolean",
          description: "Whether to save the video to a file. Default: true",
        },
      },
      required: ["prompt"],
    },
  },
];

// Create the MCP server
const server = new Server(
  {
    name: "veo-vibe-banana",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Handle tool listing
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return { tools };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "generate_image") {
      const prompt = args?.prompt as string;
      if (!prompt) {
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({ error: "prompt is required" }),
            },
          ],
          isError: true,
        };
      }

      // Parse reference images
      let referenceImages: string[] | undefined;
      if (args?.reference_images) {
        if (Array.isArray(args.reference_images)) {
          referenceImages = args.reference_images as string[];
        } else if (typeof args.reference_images === "string") {
          referenceImages = [args.reference_images];
        }
      }

      const result = await client.generateImage(prompt, {
        model: args?.model as string | undefined,
        aspectRatio: args?.aspect_ratio as string | undefined,
        imageSize: args?.image_size as string | undefined,
        outputDir: args?.output_dir as string | undefined,
        saveToFile: args?.save_to_file as boolean | undefined,
        referenceImages,
      });

      // For successful image generation, include a summary
      if (result.success && result.images && result.images.length > 0) {
        const summary = {
          success: true,
          message: result.message,
          referenceImagesUsed: referenceImages?.length || 0,
          images: result.images.map((img) => ({
            path: img.path,
            aspectRatio: img.aspectRatio,
            size: img.size,
            // Truncate data URL for readability
            dataUrlPreview: img.dataUrl.substring(0, 50) + "...",
          })),
        };

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(summary, null, 2),
            },
          ],
        };
      }

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(result, null, 2),
          },
        ],
        isError: !result.success,
      };
    }

    if (name === "generate_video") {
      const prompt = args?.prompt as string;
      if (!prompt) {
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({ error: "prompt is required" }),
            },
          ],
          isError: true,
        };
      }

      // Parse reference images
      let referenceImages: string[] | undefined;
      if (args?.reference_images) {
        if (Array.isArray(args.reference_images)) {
          referenceImages = args.reference_images as string[];
        } else if (typeof args.reference_images === "string") {
          referenceImages = [args.reference_images];
        }
      }

      const result = await client.generateVideo(prompt, {
        model: args?.model as string | undefined,
        durationSeconds: args?.duration_seconds as string | undefined,
        aspectRatio: args?.aspect_ratio as string | undefined,
        resolution: args?.resolution as string | undefined,
        negativePrompt: args?.negative_prompt as string | undefined,
        outputDir: args?.output_dir as string | undefined,
        saveToFile: args?.save_to_file as boolean | undefined,
        referenceImages,
      });

      // For successful video generation, include a summary
      if (result.success && result.videos && result.videos.length > 0) {
        const summary = {
          success: true,
          message: result.message,
          referenceImagesUsed: referenceImages?.length || 0,
          videos: result.videos.map((vid) => ({
            path: vid.path,
            aspectRatio: vid.aspectRatio,
            resolution: vid.resolution,
            durationSeconds: vid.durationSeconds,
            // Truncate data URL for readability
            dataUrlPreview: vid.dataUrl.substring(0, 50) + "...",
          })),
        };

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(summary, null, 2),
            },
          ],
        };
      }

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(result, null, 2),
          },
        ],
        isError: !result.success,
      };
    }

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify({ error: `Unknown tool: ${name}` }),
        },
      ],
      isError: true,
    };
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify({
            error: error instanceof Error ? error.message : String(error),
          }),
        },
      ],
      isError: true,
    };
  }
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Veo Vibe Banana MCP server running on stdio");
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
