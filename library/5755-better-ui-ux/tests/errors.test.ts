import { describe, it, expect } from 'vitest';
import {
  BetterUIError,
  ErrorCode,
  dataFileNotFound,
  invalidJson,
  dataFileMissingField,
  searchIndexNotLoaded,
  searchQueryEmpty,
  searchNoResults,
  invalidHexColor,
  invalidIconName,
  invalidAnimationType,
  invalidStyle,
  missingRequiredParam,
  generationFailed,
  svgRenderFailed,
  fileReadError,
  cacheError,
  validateHexColor,
  validateRequired,
  validateIconName,
  validateAnimationType,
  validateStyle,
} from '../src/errors.js';

describe('BetterUIError', () => {
  it('stores all constructor fields', () => {
    const cause = new Error('root cause');
    const err = new BetterUIError(
      ErrorCode.DATA_FILE_NOT_FOUND,
      'missing file',
      'User-facing msg',
      { filePath: '/test.json' },
      cause
    );

    expect(err).toBeInstanceOf(Error);
    expect(err).toBeInstanceOf(BetterUIError);
    expect(err.name).toBe('BetterUIError');
    expect(err.code).toBe(ErrorCode.DATA_FILE_NOT_FOUND);
    expect(err.message).toBe('missing file');
    expect(err.userMessage).toBe('User-facing msg');
    expect(err.context).toEqual({ filePath: '/test.json' });
    expect(err.cause).toBe(cause);
  });

  it('works without optional fields', () => {
    const err = new BetterUIError(
      ErrorCode.SEARCH_QUERY_EMPTY,
      'empty',
      'Provide a query.'
    );

    expect(err.context).toBeUndefined();
    expect(err.cause).toBeUndefined();
  });

  it('toJSON returns correct structure', () => {
    const err = new BetterUIError(
      ErrorCode.INVALID_HEX_COLOR,
      'bad color',
      'Use a valid hex.',
      { color: 'red' }
    );

    const json = err.toJSON();
    expect(json).toEqual({
      error: true,
      code: ErrorCode.INVALID_HEX_COLOR,
      message: 'bad color',
      userMessage: 'Use a valid hex.',
      context: { color: 'red' },
    });
  });
});

describe('error factory functions', () => {
  it('dataFileNotFound', () => {
    const err = dataFileNotFound('/data/palettes.json');
    expect(err.code).toBe(ErrorCode.DATA_FILE_NOT_FOUND);
    expect(err.message).toContain('/data/palettes.json');
    expect(err.context).toEqual({ filePath: '/data/palettes.json' });
  });

  it('dataFileNotFound with cause', () => {
    const cause = new Error('ENOENT');
    const err = dataFileNotFound('/data/fonts.json', cause);
    expect(err.cause).toBe(cause);
  });

  it('invalidJson', () => {
    const err = invalidJson('/data/bad.json');
    expect(err.code).toBe(ErrorCode.DATA_FILE_INVALID_JSON);
    expect(err.message).toContain('/data/bad.json');
  });

  it('dataFileMissingField', () => {
    const err = dataFileMissingField('/data/palettes.json', 'palettes');
    expect(err.code).toBe(ErrorCode.DATA_FILE_MISSING_FIELD);
    expect(err.context).toEqual({ filePath: '/data/palettes.json', field: 'palettes' });
  });

  it('searchIndexNotLoaded', () => {
    const err = searchIndexNotLoaded();
    expect(err.code).toBe(ErrorCode.SEARCH_INDEX_NOT_LOADED);
    expect(err.userMessage).toBeTruthy();
  });

  it('searchQueryEmpty', () => {
    const err = searchQueryEmpty();
    expect(err.code).toBe(ErrorCode.SEARCH_QUERY_EMPTY);
  });

  it('searchNoResults', () => {
    const err = searchNoResults('xyz123');
    expect(err.code).toBe(ErrorCode.SEARCH_NO_RESULTS);
    expect(err.context).toEqual({ query: 'xyz123' });
  });

  it('invalidHexColor', () => {
    const err = invalidHexColor('not-a-color', 'primary');
    expect(err.code).toBe(ErrorCode.INVALID_HEX_COLOR);
    expect(err.context).toEqual({ color: 'not-a-color', fieldName: 'primary' });
  });

  it('invalidIconName', () => {
    const err = invalidIconName('unicorn', ['home', 'search']);
    expect(err.code).toBe(ErrorCode.INVALID_ICON_NAME);
    expect(err.context).toEqual({ iconName: 'unicorn', available: ['home', 'search'] });
  });

  it('invalidAnimationType', () => {
    const err = invalidAnimationType('wiggle', ['spin', 'bounce']);
    expect(err.code).toBe(ErrorCode.INVALID_ANIMATION_TYPE);
    expect(err.context).toEqual({ animationType: 'wiggle', valid: ['spin', 'bounce'] });
  });

  it('invalidStyle', () => {
    const err = invalidStyle('retro', ['glassmorphism', 'neumorphism']);
    expect(err.code).toBe(ErrorCode.INVALID_STYLE);
    expect(err.context).toEqual({ style: 'retro', valid: ['glassmorphism', 'neumorphism'] });
  });

  it('missingRequiredParam', () => {
    const err = missingRequiredParam('iconName');
    expect(err.code).toBe(ErrorCode.MISSING_REQUIRED_PARAM);
    expect(err.context).toEqual({ name: 'iconName' });
  });

  it('generationFailed', () => {
    const err = generationFailed('timeout');
    expect(err.code).toBe(ErrorCode.GENERATION_FAILED);
    expect(err.context).toEqual({ detail: 'timeout' });
  });

  it('svgRenderFailed', () => {
    const err = svgRenderFailed('malformed path');
    expect(err.code).toBe(ErrorCode.SVG_RENDER_FAILED);
  });

  it('fileReadError', () => {
    const err = fileReadError('/etc/config');
    expect(err.code).toBe(ErrorCode.FILE_READ_ERROR);
    expect(err.context).toEqual({ filePath: '/etc/config' });
  });

  it('cacheError', () => {
    const err = cacheError(' eviction failed');
    expect(err.code).toBe(ErrorCode.CACHE_ERROR);
    expect(err.context).toEqual({ detail: ' eviction failed' });
  });

  it('each error code has a distinct factory', () => {
    const factories = [
      dataFileNotFound('/'),
      invalidJson('/'),
      dataFileMissingField('/', 'f'),
      searchIndexNotLoaded(),
      searchQueryEmpty(),
      searchNoResults('q'),
      invalidHexColor('#000'),
      invalidIconName('x', []),
      invalidAnimationType('x', []),
      invalidStyle('x', []),
      missingRequiredParam('x'),
      generationFailed('x'),
      svgRenderFailed('x'),
      fileReadError('/'),
      cacheError('x'),
    ];
    const codes = factories.map((e) => e.code);
    expect(new Set(codes).size).toBe(Object.keys(ErrorCode).length);
  });
});

describe('validateHexColor', () => {
  it('accepts valid 6-digit hex colors', () => {
    expect(validateHexColor('#000000')).toBe('#000000');
    expect(validateHexColor('#FF5733')).toBe('#FF5733');
    expect(validateHexColor('#abcdef')).toBe('#abcdef');
    expect(validateHexColor('#ABCDEF')).toBe('#ABCDEF');
    expect(validateHexColor('#123456')).toBe('#123456');
  });

  it('rejects missing hash prefix', () => {
    expect(() => validateHexColor('FF5733')).toThrow(BetterUIError);
  });

  it('rejects 3-digit hex', () => {
    expect(() => validateHexColor('#FFF')).toThrow(BetterUIError);
  });

  it('rejects hex with invalid characters', () => {
    expect(() => validateHexColor('#GGHHII')).toThrow(BetterUIError);
  });

  it('rejects empty string', () => {
    expect(() => validateHexColor('')).toThrow(BetterUIError);
  });

  it('throws error with correct code', () => {
    try {
      validateHexColor('bad');
      expect.fail('should have thrown');
    } catch (e) {
      expect(e).toBeInstanceOf(BetterUIError);
      expect((e as BetterUIError).code).toBe(ErrorCode.INVALID_HEX_COLOR);
    }
  });

  it('uses custom fieldName in error context', () => {
    try {
      validateHexColor('#ZZZZZZ', 'accent');
      expect.fail('should have thrown');
    } catch (e) {
      expect((e as BetterUIError).context?.fieldName).toBe('accent');
    }
  });
});

describe('validateRequired', () => {
  it('does not throw for truthy values', () => {
    expect(() => validateRequired('hello', 'name')).not.toThrow();
    expect(() => validateRequired(42, 'count')).not.toThrow();
    expect(() => validateRequired(false, 'flag')).not.toThrow();
    expect(() => validateRequired(0, 'zero')).not.toThrow();
  });

  it('throws for undefined', () => {
    expect(() => validateRequired(undefined, 'iconName')).toThrow(BetterUIError);
  });

  it('throws for null', () => {
    expect(() => validateRequired(null, 'iconName')).toThrow(BetterUIError);
  });

  it('throws for empty string', () => {
    expect(() => validateRequired('', 'query')).toThrow(BetterUIError);
  });

  it('throws with MISSING_REQUIRED_PARAM code', () => {
    try {
      validateRequired(undefined, 'sourceCode');
      expect.fail('should have thrown');
    } catch (e) {
      expect((e as BetterUIError).code).toBe(ErrorCode.MISSING_REQUIRED_PARAM);
      expect((e as BetterUIError).context?.name).toBe('sourceCode');
    }
  });
});

describe('validateIconName', () => {
  it('returns name when valid', () => {
    expect(validateIconName('home', ['home', 'search'])).toBe('home');
  });

  it('throws for unknown icon', () => {
    expect(() => validateIconName('unicorn', ['home', 'search'])).toThrow(BetterUIError);
  });
});

describe('validateAnimationType', () => {
  it('returns type when valid', () => {
    expect(validateAnimationType('spin', ['spin', 'bounce'])).toBe('spin');
  });

  it('throws for invalid type', () => {
    expect(() => validateAnimationType('wiggle', ['spin', 'bounce'])).toThrow(BetterUIError);
  });
});

describe('validateStyle', () => {
  it('returns style when valid', () => {
    expect(validateStyle('glassmorphism', ['glassmorphism', 'neumorphism'])).toBe('glassmorphism');
  });

  it('throws for invalid style', () => {
    expect(() => validateStyle('retro', ['glassmorphism', 'neumorphism'])).toThrow(BetterUIError);
  });
});

describe('error chaining with cause', () => {
  it('preserves cause through factory', () => {
    const original = new Error('disk failure');
    const err = dataFileNotFound('/data/test.json', original);
    expect(err.cause).toBe(original);
    expect(err.code).toBe(ErrorCode.DATA_FILE_NOT_FOUND);
  });

  it('cause is accessible on caught error', () => {
    try {
      const root = new Error('permission denied');
      throw fileReadError('/etc/passwd', root);
    } catch (e) {
      expect(e).toBeInstanceOf(BetterUIError);
      expect((e as BetterUIError).cause).toBeInstanceOf(Error);
      expect((e as BetterUIError).cause?.message).toBe('permission denied');
    }
  });
});
