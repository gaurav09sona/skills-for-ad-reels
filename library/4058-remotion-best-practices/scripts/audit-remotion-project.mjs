#!/usr/bin/env node

import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const root = path.resolve(process.argv[2] ?? process.cwd());
const packageJsonPath = path.join(root, 'package.json');

const fail = (message) => {
  console.error(`ERROR: ${message}`);
  process.exitCode = 1;
};

if (!fs.existsSync(packageJsonPath)) {
  fail(`No package.json found at ${packageJsonPath}`);
  process.exit();
}

let pkg;
try {
  pkg = JSON.parse(fs.readFileSync(packageJsonPath, 'utf8'));
} catch (error) {
  fail(`Could not parse ${packageJsonPath}: ${error.message}`);
  process.exit();
}

const dependencyGroups = [
  ['dependencies', pkg.dependencies ?? {}],
  ['devDependencies', pkg.devDependencies ?? {}],
  ['peerDependencies', pkg.peerDependencies ?? {}],
];

const remotionPackages = dependencyGroups
  .flatMap(([group, dependencies]) =>
    Object.entries(dependencies).map(([name, spec]) => ({group, name, spec})),
  )
  .filter(({name}) => name === 'remotion' || name.startsWith('@remotion/'))
  .sort((a, b) => a.name.localeCompare(b.name));

const lockfiles = [
  ['pnpm', 'pnpm-lock.yaml'],
  ['yarn', 'yarn.lock'],
  ['npm', 'package-lock.json'],
  ['bun', 'bun.lock'],
  ['bun', 'bun.lockb'],
].filter(([, file]) => fs.existsSync(path.join(root, file)));

const candidates = [
  'remotion.config.ts',
  'remotion.config.js',
  'remotion.config.mjs',
  'src/index.ts',
  'src/index.tsx',
  'src/Root.tsx',
  'src/RemotionRoot.tsx',
].filter((file) => fs.existsSync(path.join(root, file)));

const remotionScripts = Object.entries(pkg.scripts ?? {}).filter(([, command]) =>
  /\bremotion\b/.test(command),
);

console.log(`Project: ${root}`);
console.log(`package.json: ${packageJsonPath}`);
console.log(`packageManager field: ${pkg.packageManager ?? '(not set)'}`);
console.log(
  `Detected lockfiles: ${lockfiles.length ? lockfiles.map(([manager, file]) => `${manager}:${file}`).join(', ') : '(none)'}`,
);

if (lockfiles.length > 1) {
  console.log('WARN: Multiple package-manager lockfiles detected; preserve the repository-authoritative one.');
}

console.log('\nRemotion packages:');
if (remotionPackages.length === 0) {
  console.log('  (none found in root package.json)');
} else {
  for (const {group, name, spec} of remotionPackages) {
    console.log(`  ${name.padEnd(32)} ${String(spec).padEnd(16)} ${group}`);
  }
}

const specs = [...new Set(remotionPackages.map(({spec}) => spec))];
if (specs.length > 1) {
  console.log(`WARN: Remotion package specs are not identical: ${specs.join(', ')}`);
}

const nonExactSpecs = remotionPackages.filter(({spec}) => !/^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$/.test(spec));
if (nonExactSpecs.length > 0) {
  console.log(
    `INFO: Non-exact Remotion version specs found: ${nonExactSpecs.map(({name, spec}) => `${name}@${spec}`).join(', ')}`,
  );
}

console.log('\nRemotion-related scripts:');
if (remotionScripts.length === 0) console.log('  (none)');
for (const [name, command] of remotionScripts) console.log(`  ${name}: ${command}`);

console.log('\nKnown entry/config candidates:');
if (candidates.length === 0) console.log('  (none at conventional paths)');
for (const file of candidates) console.log(`  ${file}`);

console.log('\nNext checks:');
console.log('  - Inspect the authoritative lockfile for resolved Remotion versions.');
console.log('  - Find registerRoot(), <Composition>, <Still>, and calculateMetadata().');
console.log('  - Confirm the intended composition ID, props, dimensions, FPS, duration, and output.');
