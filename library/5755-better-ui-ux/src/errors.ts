/**
 * Typed error system for Better-UI-UX MCP server.
 * Every error has a code, message, and optional context.
 */

export enum ErrorCode {
  DATA_FILE_NOT_FOUND = 'DATA_FILE_NOT_FOUND',
  DATA_FILE_INVALID_JSON = 'DATA_FILE_INVALID_JSON',
  DATA_FILE_MISSING_FIELD = 'DATA_FILE_MISSING_FIELD',

  SEARCH_INDEX_NOT_LOADED = 'SEARCH_INDEX_NOT_LOADED',
  SEARCH_QUERY_EMPTY = 'SEARCH_QUERY_EMPTY',
  SEARCH_NO_RESULTS = 'SEARCH_NO_RESULTS',

  INVALID_HEX_COLOR = 'INVALID_HEX_COLOR',
  INVALID_ICON_NAME = 'INVALID_ICON_NAME',
  INVALID_ANIMATION_TYPE = 'INVALID_ANIMATION_TYPE',
  INVALID_STYLE = 'INVALID_STYLE',
  MISSING_REQUIRED_PARAM = 'MISSING_REQUIRED_PARAM',

  GENERATION_FAILED = 'GENERATION_FAILED',
  SVG_RENDER_FAILED = 'SVG_RENDER_FAILED',

  FILE_READ_ERROR = 'FILE_READ_ERROR',
  CACHE_ERROR = 'CACHE_ERROR',
}

export class BetterUIError extends Error {
  readonly code: ErrorCode;
  readonly context?: Record<string, unknown>;
  readonly userMessage: string;

  constructor(
    code: ErrorCode,
    message: string,
    userMessage: string,
    context?: Record<string, unknown>,
    cause?: Error
  ) {
    super(message);
    this.name = 'BetterUIError';
    this.code = code;
    this.userMessage = userMessage;
    this.context = context;
    if (cause) this.cause = cause;
  }

  toJSON() {
    return {
      error: true,
      code: this.code,
      message: this.message,
      userMessage: this.userMessage,
      context: this.context,
    };
  }
}

// ---------------------------------------------------------------------------
// Factory functions — one per error code
// ---------------------------------------------------------------------------

export function dataFileNotFound(filePath: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.DATA_FILE_NOT_FOUND,
    `Data file not found: ${filePath}`,
    'Required data file is missing. Please reinstall the skill.',
    { filePath },
    cause
  );
}

export function invalidJson(filePath: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.DATA_FILE_INVALID_JSON,
    `Invalid JSON in: ${filePath}`,
    'Data file is corrupted. Please reinstall the skill.',
    { filePath },
    cause
  );
}

export function dataFileMissingField(filePath: string, field: string) {
  return new BetterUIError(
    ErrorCode.DATA_FILE_MISSING_FIELD,
    `Missing field "${field}" in: ${filePath}`,
    'Data file is missing expected fields. Please reinstall the skill.',
    { filePath, field }
  );
}

export function searchIndexNotLoaded() {
  return new BetterUIError(
    ErrorCode.SEARCH_INDEX_NOT_LOADED,
    'Search index has not been loaded',
    'Search is not ready yet. Please try again shortly.'
  );
}

export function searchQueryEmpty() {
  return new BetterUIError(
    ErrorCode.SEARCH_QUERY_EMPTY,
    'Search query is empty',
    'Please provide a search query.'
  );
}

export function searchNoResults(query: string) {
  return new BetterUIError(
    ErrorCode.SEARCH_NO_RESULTS,
    `No results for query: ${query}`,
    'No matching results found. Try different keywords.',
    { query }
  );
}

export function invalidHexColor(color: string, fieldName: string = 'color') {
  return new BetterUIError(
    ErrorCode.INVALID_HEX_COLOR,
    `Invalid hex color "${color}" for field "${fieldName}"`,
    `Expected a valid hex color like #FF5733, got "${color}".`,
    { color, fieldName }
  );
}

export function invalidIconName(iconName: string, available: string[]) {
  return new BetterUIError(
    ErrorCode.INVALID_ICON_NAME,
    `Unknown icon "${iconName}"`,
    `Icon "${iconName}" is not available. Check availableIcons for valid names.`,
    { iconName, available }
  );
}

export function invalidAnimationType(animationType: string, valid: string[]) {
  return new BetterUIError(
    ErrorCode.INVALID_ANIMATION_TYPE,
    `Invalid animation type "${animationType}"`,
    `Expected one of: ${valid.join(', ')}.`,
    { animationType, valid }
  );
}

export function invalidStyle(style: string, valid: string[]) {
  return new BetterUIError(
    ErrorCode.INVALID_STYLE,
    `Invalid style "${style}"`,
    `Expected one of: ${valid.join(', ')}.`,
    { style, valid }
  );
}

export function missingRequiredParam(name: string) {
  return new BetterUIError(
    ErrorCode.MISSING_REQUIRED_PARAM,
    `Missing required parameter: ${name}`,
    `Parameter "${name}" is required but was not provided.`,
    { name }
  );
}

export function generationFailed(detail: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.GENERATION_FAILED,
    `Generation failed: ${detail}`,
    'Something went wrong while generating output. Please try again.',
    { detail },
    cause
  );
}

export function svgRenderFailed(detail: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.SVG_RENDER_FAILED,
    `SVG render failed: ${detail}`,
    'Failed to render SVG output.',
    { detail },
    cause
  );
}

export function fileReadError(filePath: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.FILE_READ_ERROR,
    `Failed to read file: ${filePath}`,
    'Could not read a required file. Check file permissions.',
    { filePath },
    cause
  );
}

export function cacheError(detail: string, cause?: Error) {
  return new BetterUIError(
    ErrorCode.CACHE_ERROR,
    `Cache error: ${detail}`,
    'An internal caching issue occurred.',
    { detail },
    cause
  );
}

// ---------------------------------------------------------------------------
// Validation utilities — throw BetterUIError on bad input
// ---------------------------------------------------------------------------

const HEX_COLOR_RE = /^#[0-9A-Fa-f]{6}$/;

export function validateHexColor(color: string, fieldName: string = 'color'): string {
  if (!HEX_COLOR_RE.test(color)) {
    throw invalidHexColor(color, fieldName);
  }
  return color;
}

export function validateRequired(value: unknown, name: string): void {
  if (value === undefined || value === null || value === '') {
    throw missingRequiredParam(name);
  }
}

export function validateIconName(name: string, available: string[]): string {
  if (!available.includes(name)) {
    throw invalidIconName(name, available);
  }
  return name;
}

export function validateAnimationType(type: string, valid: string[]): string {
  if (!valid.includes(type)) {
    throw invalidAnimationType(type, valid);
  }
  return type;
}

export function validateStyle(style: string, valid: string[]): string {
  if (!valid.includes(style)) {
    throw invalidStyle(style, valid);
  }
  return style;
}
