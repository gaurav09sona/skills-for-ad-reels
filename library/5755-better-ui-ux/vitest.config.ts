import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    include: ['tests/**/*.test.ts'],
    testTimeout: 10000,
    coverage: {
      include: ['src/**/*.ts'],
      exclude: ['src/search/cli.ts', 'src/index.ts'],
      provider: 'v8',
      reporter: ['text', 'text-summary'],
    },
  },
});
