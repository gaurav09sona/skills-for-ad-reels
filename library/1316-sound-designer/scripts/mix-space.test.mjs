import assert from 'node:assert/strict';
import test from 'node:test';
import { maxRt60, noteMs, tailAtNext } from './mix-space.mjs';

test('tail at the next line and the fit rule', () => {
  assert.deepEqual(tailAtNext(0.5, 0.4, -20, 0.02),
    { level: -65.6, fits: true });
  assert.equal(tailAtNext(1.4, 0.4, -20, 0.02).level, -36.3);
  assert.equal(tailAtNext(3, 0.4, -6, 0.02).fits, false);
  assert.equal(noteMs(100, 0.75), 450);
  assert.equal(maxRt60(0.4, -6), 1.2);
});

test('edge: gap inside the pre-delay, and bad input', () => {
  assert.equal(tailAtNext(0.5, 0.01, -20, 0.02).level, -20);
  assert.throws(() => tailAtNext(0, 0.4, -20), /rt60/);
  assert.throws(() => noteMs(0), /bpm/);
  assert.throws(() => maxRt60(0.01, -6), /pre-delay/);
});
