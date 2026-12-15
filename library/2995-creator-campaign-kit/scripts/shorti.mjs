// Shorti's keyless door from a shell, for a skill whose host holds no Shorti tools:
//   node scripts/shorti.mjs <tool> ['<json object>'] [--json]
// One JSON-RPC call to https://shorti.ai/mcp, which answers a single POST with no `initialize` and no key; it prints the
// answer's text, or with --json its structured answer. Where the door refuses the arguments, a second call reads the
// door's own list and one line on stderr says what the tool takes: a host that asks by this script never saw it.
// Node 18+, no dependency. It reads no environment variable and no file, writes no file, starts no process and asks no
// host but shorti.ai, so a skill folder can carry it anywhere.

const VERSION = '1.7.0'; // plugins/shorti/plugin.json's (backend/tests/sweep/release/test_skills_pack.py holds them equal)
const DOOR = 'https://shorti.ai/mcp';
const TOOLS = ['what_to_shoot', 'how_to_shoot', 'read', 'recipe', 'make', 'check', 'arena']; // what the keyless door lists
const WAIT_MS = 60_000;
// Each copy names the skill it serves: the folder that holds this script's `scripts/` folder.
const SKILL = decodeURIComponent(new URL('..', import.meta.url).pathname).split('/').filter(Boolean).pop();
const AGENT = `shorti-skills/${VERSION} (${SKILL})`;

const line = (text) => String(text).replace(/\s+/g, ' ').trim();
const known = (tool) => {
  const name = String(tool).replace(/^shorti_/, '');
  return TOOLS.includes(name) ? name : null;
};
const parse = (text) => {
  try {
    return JSON.parse(text);
  } catch {
    return undefined; // not JSON: a page or a proxy's error, or arguments a shell cut apart
  }
};

// What the door said about a refusal: a JSON-RPC error's message, or the door's own reason and wait.
const said = (reply) => {
  const words = [reply?.error?.message ?? reply?.reason, reply?.retry_after && `retry after ${reply.retry_after} s`];
  return words.some(Boolean) ? `: ${line(words.filter(Boolean).join('; '))}` : '';
};

// One JSON-RPC request of the door, and its result.
async function call(method, params, fetch) {
  const abort = new AbortController();
  const timer = setTimeout(() => abort.abort(), WAIT_MS);
  let status, body;
  try {
    const response = await fetch(DOOR, {
      method: 'POST',
      headers: { 'content-type': 'application/json', accept: 'application/json', 'user-agent': AGENT },
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method, params }),
      signal: abort.signal,
    });
    status = response.status;
    body = await response.text();
  } catch (error) {
    if (abort.signal.aborted) throw new Error(`no answer from shorti.ai in ${WAIT_MS / 1000} s`);
    throw new Error(line(`could not reach shorti.ai: ${error.cause?.message ?? error.message}`));
  } finally {
    clearTimeout(timer);
  }
  const reply = parse(body);
  if (status >= 400) throw new Error(`shorti.ai answered HTTP ${status}${said(reply)}`);
  if (reply?.error) throw new Error(`shorti.ai answered an error${said(reply)}`);
  if (!reply?.result) throw new Error(`shorti.ai answered HTTP ${status} with no JSON-RPC result`);
  return reply.result;
}

export async function ask(tool, args = {}, { fetch = globalThis.fetch } = {}) {
  const name = known(tool);
  if (!name) throw new Error(line(`unknown tool ${tool}; one of: ${TOOLS.join(', ')}`));
  return call('tools/call', { name: `shorti_${name}`, arguments: args }, fetch);
}

// What a tool takes, as the door lists it now: each argument's name, with its closed values where it has them.
export async function takes(tool, { fetch = globalThis.fetch } = {}) {
  const listed = (await call('tools/list', undefined, fetch)).tools ?? [];
  const named = listed.find((one) => one.name === `shorti_${known(tool)}`)?.inputSchema?.properties ?? {};
  return Object.entries(named).map(([name, { enum: closed }]) => (closed ? `${name} (${closed.join(' | ')})` : name));
}

export async function main(argv, { fetch = globalThis.fetch, stdout = process.stdout, stderr = process.stderr } = {}) {
  const fail = (code, text) => {
    stderr.write(`shorti: ${line(text)}\n`);
    return code;
  };
  const json = argv.includes('--json');
  const [tool, given = '{}', ...extra] = argv.filter((arg) => arg !== '--json');
  if (!known(tool)) return fail(2, `unknown tool ${tool ?? '(none)'}; one of: ${TOOLS.join(', ')}`);
  const args = parse(given);
  if (args === undefined) return fail(2, `the arguments are not JSON: ${given}`);
  if (typeof args !== 'object' || args === null || Array.isArray(args) || extra.length) {
    return fail(2, `the arguments are not one JSON object: ${[given, ...extra].join(' ')}`);
  }
  let result;
  try {
    result = await ask(tool, args, { fetch });
  } catch (error) {
    return fail(1, error.message);
  }
  // An answer that says isError is still the answer a person reads: its text says what was refused and why.
  const texts = (result.content ?? []).filter((item) => item?.type === 'text').map((item) => item.text);
  stdout.write(json ? `${JSON.stringify(result.structuredContent ?? {}, null, 2)}\n` : `${texts.join('\n\n')}\n`);
  // Refused arguments point at the tool's list, which a host that asks by this script never saw: say what the tool
  // takes. Where that list cannot be read, the refusal stands as the answer.
  if (result.structuredContent?.refusal === 'arguments_invalid') {
    const taken = await takes(tool, { fetch }).catch(() => []);
    if (taken.length) stderr.write(`shorti: shorti_${known(tool)} takes ${taken.join(', ')}\n`);
  }
  return 0;
}

// Run as `node …/shorti.mjs`, never on import. The file's name, not its path, decides: a host may reach the skill folder
// through a symlink, and Node names the module by its real path but argv by the path given.
const file = (path) => path.split(/[\\/]/).pop();
if (process.argv[1] && file(process.argv[1]) === file(decodeURIComponent(new URL(import.meta.url).pathname))) {
  process.stdout.on('error', (error) => {
    if (error.code !== 'EPIPE') throw error; // `| head` closes the pipe before the answer ends
  });
  process.exitCode = await main(process.argv.slice(2));
}
