/**
 * CLIProxyAPI Client for image and video generation
 */

import { defaultConfig, type Config } from "./config.js";
import type {
  ChatCompletionsRequest,
  ChatCompletionsResponse,
  GenerationResult,
  GeneratedImage,
  GeneratedVideo,
  ContentPart,
  Message,
} from "./types.js";
import { saveBase64ToFile, getAbsolutePath, imageSourcesToDataUrls } from "./utils.js";

export class CLIProxyAPIClient {
  private config: Config;
  private baseUrl: string;
  private headers: Record<string, string>;

  constructor(config: Partial<Config> = {}) {
    this.config = { ...defaultConfig, ...config };
    this.baseUrl = this.config.apiEndpoint;
    this.headers = {
      "Authorization": `Bearer ${this.config.authToken}`,
      "Content-Type": "application/json",
    };
  }

  /**
   * Make a request to the chat completions endpoint
   */
  private async chatCompletions(
    request: ChatCompletionsRequest
  ): Promise<ChatCompletionsResponse> {
    const url = `${this.baseUrl}/chat/completions`;
    
    const response = await fetch(url, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`API request failed: ${response.status} ${response.statusText} - ${errorText}`);
    }

    return response.json() as Promise<ChatCompletionsResponse>;
  }

  /**
   * Build message content with reference images
   */
  private async buildMessageContent(
    prompt: string,
    referenceImages?: string[]
  ): Promise<string | ContentPart[]> {
    if (!referenceImages || referenceImages.length === 0) {
      return prompt;
    }

    // Convert reference images to data URLs
    const imageDataUrls = await imageSourcesToDataUrls(referenceImages);

    // Build multipart content
    const content: ContentPart[] = [];

    // Add reference images first
    for (const dataUrl of imageDataUrls) {
      content.push({
        type: "image_url",
        image_url: {
          url: dataUrl,
          detail: "auto",
        },
      });
    }

    // Add text prompt
    content.push({
      type: "text",
      text: prompt,
    });

    return content;
  }

  /**
   * Generate an image using CLIProxyAPI
   */
  async generateImage(
    prompt: string,
    options: {
      model?: string;
      aspectRatio?: string;
      imageSize?: string;
      outputDir?: string;
      saveToFile?: boolean;
      referenceImages?: string[];
    } = {}
  ): Promise<GenerationResult> {
    const {
      model = this.config.imageDefaults.model,
      aspectRatio = this.config.imageDefaults.aspectRatio,
      imageSize = this.config.imageDefaults.imageSize,
      outputDir = this.config.outputDir,
      saveToFile = true,
      referenceImages,
    } = options;

    try {
      // Build message content (with optional reference images)
      const content = await this.buildMessageContent(prompt, referenceImages);

      const message: Message = {
        role: "user",
        content,
      };

      const request: ChatCompletionsRequest = {
        model,
        messages: [message],
        modalities: ["image", "text"],
        image_config: {
          aspect_ratio: aspectRatio,
          image_size: imageSize,
        },
      };

      const response = await this.chatCompletions(request);

      if (response.error) {
        return {
          success: false,
          message: "Image generation failed",
          error: response.error.message,
        };
      }

      const images: GeneratedImage[] = [];
      const absoluteOutputDir = getAbsolutePath(outputDir);

      if (response.choices && response.choices.length > 0) {
        const responseMessage = response.choices[0].message;

        if (responseMessage.images && responseMessage.images.length > 0) {
          for (const imageObj of responseMessage.images) {
            const dataUrl = imageObj.image_url?.url;
            if (dataUrl) {
              let filePath = "";
              if (saveToFile) {
                const savedPath = saveBase64ToFile(dataUrl, absoluteOutputDir, "image");
                filePath = savedPath || "";
              }

              images.push({
                path: filePath,
                dataUrl,
                aspectRatio,
                size: imageSize,
              });
            }
          }
        }
      }

      if (images.length === 0) {
        return {
          success: false,
          message: "No images were generated",
          error: "Response did not contain any images",
        };
      }

      const refCount = referenceImages?.length || 0;
      const refMsg = refCount > 0 ? ` (using ${refCount} reference image(s))` : "";
      
      return {
        success: true,
        message: `Successfully generated ${images.length} image(s)${refMsg}`,
        images,
      };
    } catch (error) {
      return {
        success: false,
        message: "Image generation failed",
        error: error instanceof Error ? error.message : String(error),
      };
    }
  }

  /**
   * Generate a video using CLIProxyAPI (Veo)
   * Supports image-to-video generation with reference images
   */
  async generateVideo(
    prompt: string,
    options: {
      model?: string;
      durationSeconds?: string;
      aspectRatio?: string;
      resolution?: string;
      negativePrompt?: string;
      outputDir?: string;
      saveToFile?: boolean;
      referenceImages?: string[];
    } = {}
  ): Promise<GenerationResult> {
    const {
      model = this.config.videoDefaults.model,
      durationSeconds = this.config.videoDefaults.durationSeconds,
      aspectRatio = this.config.videoDefaults.aspectRatio,
      resolution = this.config.videoDefaults.resolution,
      negativePrompt,
      outputDir = this.config.outputDir,
      saveToFile = true,
      referenceImages,
    } = options;

    try {
      // Build message content (with optional reference images for image-to-video)
      const content = await this.buildMessageContent(prompt, referenceImages);

      const message: Message = {
        role: "user",
        content,
      };

      const request: ChatCompletionsRequest = {
        model,
        messages: [message],
        modalities: ["video", "text"],
        video_config: {
          duration_seconds: durationSeconds,
          aspect_ratio: aspectRatio,
          resolution,
          ...(negativePrompt && { negative_prompt: negativePrompt }),
        },
      };

      const response = await this.chatCompletions(request);

      if (response.error) {
        return {
          success: false,
          message: "Video generation failed",
          error: response.error.message,
        };
      }

      const videos: GeneratedVideo[] = [];
      const absoluteOutputDir = getAbsolutePath(outputDir);

      if (response.choices && response.choices.length > 0) {
        const responseMessage = response.choices[0].message;

        if (responseMessage.videos && responseMessage.videos.length > 0) {
          for (const videoObj of responseMessage.videos) {
            const dataUrl = videoObj.video_url?.url;
            if (dataUrl) {
              let filePath = "";
              if (saveToFile) {
                const savedPath = saveBase64ToFile(dataUrl, absoluteOutputDir, "video");
                filePath = savedPath || "";
              }

              videos.push({
                path: filePath,
                dataUrl,
                aspectRatio,
                resolution,
                durationSeconds,
              });
            }
          }
        }
      }

      if (videos.length === 0) {
        return {
          success: false,
          message: "No videos were generated",
          error: "Response did not contain any videos",
        };
      }

      const refCount = referenceImages?.length || 0;
      const refMsg = refCount > 0 ? ` (image-to-video with ${refCount} reference image(s))` : "";

      return {
        success: true,
        message: `Successfully generated ${videos.length} video(s)${refMsg}`,
        videos,
      };
    } catch (error) {
      return {
        success: false,
        message: "Video generation failed",
        error: error instanceof Error ? error.message : String(error),
      };
    }
  }
}
