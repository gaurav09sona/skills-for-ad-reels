/**
 * Type definitions for CLIProxyAPI requests and responses
 */

// Text content part
export interface TextContent {
  type: "text";
  text: string;
}

// Image URL content part (for reference images)
export interface ImageUrlContent {
  type: "image_url";
  image_url: {
    url: string; // data:image/png;base64,... or https://...
    detail?: "auto" | "low" | "high";
  };
}

// Content part union type
export type ContentPart = TextContent | ImageUrlContent;

// Common message format - supports both string and multipart content
export interface Message {
  role: "user" | "assistant" | "system";
  content: string | ContentPart[];
}

// Image configuration
export interface ImageConfig {
  aspect_ratio?: string;
  image_size?: string;
}

// Video configuration
export interface VideoConfig {
  duration_seconds?: string;
  aspect_ratio?: string;
  resolution?: string;
  negative_prompt?: string;
}

// Base request structure
export interface ChatCompletionsRequest {
  model: string;
  messages: Message[];
  modalities?: string[];
  image_config?: ImageConfig;
  video_config?: VideoConfig;
}

// Image response structure
export interface ImageObject {
  image_url: {
    url: string; // data:image/png;base64,...
  };
}

// Video response structure
export interface VideoObject {
  video_url: {
    url: string; // data:video/mp4;base64,...
  };
}

// Message in response
export interface ResponseMessage {
  role?: string;
  content?: string;
  images?: ImageObject[];
  videos?: VideoObject[];
}

// Choice in response
export interface ResponseChoice {
  index?: number;
  message: ResponseMessage;
  finish_reason?: string;
}

// Full response structure
export interface ChatCompletionsResponse {
  id?: string;
  object?: string;
  created?: number;
  model?: string;
  choices: ResponseChoice[];
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
  error?: {
    message: string;
    type?: string;
    code?: string;
  };
}

// Reference image input
export interface ReferenceImage {
  // Can be a file path, URL, or base64 data URL
  source: string;
  // Optional detail level for vision processing
  detail?: "auto" | "low" | "high";
}

// Tool result structures
export interface GeneratedImage {
  path: string;
  dataUrl: string;
  aspectRatio: string;
  size: string;
}

export interface GeneratedVideo {
  path: string;
  dataUrl: string;
  aspectRatio: string;
  resolution: string;
  durationSeconds: string;
}

export interface GenerationResult {
  success: boolean;
  message: string;
  images?: GeneratedImage[];
  videos?: GeneratedVideo[];
  error?: string;
}
