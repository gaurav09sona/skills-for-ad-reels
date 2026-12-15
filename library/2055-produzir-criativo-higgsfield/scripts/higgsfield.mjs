import { createHash, randomUUID } from 'node:crypto';
import { createWriteStream } from 'node:fs';
import { chmod, link, mkdir, readdir, readFile, rename, rm, stat, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { extname, join, resolve } from 'node:path';
import { createInterface } from 'node:readline/promises';
import { Readable, Transform, Writable } from 'node:stream';
import { pipeline } from 'node:stream/promises';

const base = 'https://api.higgsfield.ai';
const directory = resolve(process.env.CORTE_HF_DIR || join(homedir(), '.corte-lab', 'higgsfield'));
const keyPath = join(directory, 'api.key');
const quoteAge = 30 * 60_000;
const R2 = ['480p', '720p'];
const R3 = ['480p', '720p', '1080p'];
const A3 = ['9:16', '1:1', '16:9'];
const A5 = ['9:16', '3:4', '1:1', '4:3', '16:9'];
const AI = ['1:1', '2:3', '3:2', '3:4', '4:3', '9:16', '16:9'];
const IK = ['1k', '2k'];
// kind: video ou image. input: frames (image_url/end_image_url) ou refs (image_urls). seed: aceita seed.
const models = {
  'wan-3.0': { path: 'alibaba/wan-3.0/text-to-video', kind: 'video', min: 2, max: 30, res: R3, aspect: A5, seed: true },
  'seedance-2.0': { path: 'bytedance/seedance-2.0/text-to-video', kind: 'video', min: 4, max: 15, res: R2, aspect: A3 },
  'seedance-2.5': { path: 'bytedance/seedance-2.5/text-to-video', kind: 'video', min: 4, max: 30, res: R2, aspect: A3 },
  'wan-3.0-i2v': { path: 'alibaba/wan-3.0/image-to-video', kind: 'video', min: 2, max: 30, res: R3, aspect: A5, seed: true, input: 'frames' },
  'seedance-2.0-i2v': { path: 'bytedance/seedance-2.0/image-to-video', kind: 'video', min: 4, max: 15, res: R3, aspect: A3, input: 'frames' },
  'seedance-2.5-i2v': { path: 'bytedance/seedance-2.5/image-to-video', kind: 'video', min: 4, max: 30, res: R3, aspect: null, input: 'frames' },
  'wan-3.0-ref': { path: 'alibaba/wan-3.0/reference-to-video', kind: 'video', min: 2, max: 30, res: R3, aspect: A5, seed: true, input: 'refs', refs: [1, 10] },
  'seedance-2.5-ref': { path: 'bytedance/seedance-2.5/reference-to-video', kind: 'video', min: 4, max: 30, res: R3, aspect: A5, input: 'refs', refs: [1, 30] },
  'qwen-image-3': { path: 'alibaba/qwen-image-3/text-to-image', kind: 'image', res: IK, aspect: AI, seed: true, qwen: true },
  'qwen-image-3-edit': { path: 'alibaba/qwen-image-3/edit', kind: 'image', res: IK, aspect: AI, seed: true, qwen: true, input: 'refs', refs: [1, 3] },
  'grok-image-2': { path: 'xai/grok-imagine-image-2.0', kind: 'image', res: IK, aspect: AI, grok: true, input: 'refs', refs: [0, 10] },
};
const fields = new Set(['model', 'prompt', 'duration', 'resolution', 'aspect_ratio', 'generate_audio', 'image_url', 'end_image_url', 'image_urls', 'seed', 'negative_prompt', 'prompt_extend', 'quality']);
const imageTypes = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const httpsUrl = value => typeof value === 'string' && /^https:\/\/[^\s]+$/u.test(value);
const terminal = new Set(['completed', 'failed', 'nsfw', 'canceled']);
const idPattern = /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/u;
const requestPattern = /^[\w-]{8,200}$/u;
const hash = value => createHash('sha256').update(value).digest('hex');

function micros(value) {
  const match = /^(\d{1,6})(?:\.(\d{1,6}))?$/u.exec(String(value));
  if (!match) throw Error('Use um valor em USD com ponto decimal e até seis casas.');
  return Number(match[1]) * 1e6 + Number((match[2] || '').padEnd(6, '0'));
}
const dollars = value => String(value / 1e6);
const display = value => console.log(JSON.stringify(value, null, 2));

async function readOptional(path) {
  try { return await readFile(path, 'utf8'); }
  catch (error) { if (error.code === 'ENOENT') return null; throw error; }
}

async function writeAtomic(path, text) {
  const temporary = join(directory, randomUUID() + '.tmp');
  try {
    await writeFile(temporary, text, { flag: 'wx', mode: 0o600 });
    await rename(temporary, path);
  } finally {
    await rm(temporary, { force: true });
  }
}

async function key(required = true) {
  const value = process.env.HF_API_KEY?.trim() || (await readOptional(keyPath))?.trim();
  if (!value && required) throw Error('Chave indisponível. Execute setup no seu terminal.');
  return value;
}

function normalize(input) {
  const source = input ?? {};
  const model = source.model ?? 'wan-3.0';
  if (!Object.hasOwn(models, model)) throw Error('Modelo fora do catálogo do script: ' + Object.keys(models).join(', ') + '.');
  const unknown = Object.keys(source).filter(name => !fields.has(name) && !name.startsWith('_'));
  if (unknown.length) throw Error('Campos não reconhecidos: ' + unknown.join(', ') + '. Use o prefixo _ para anotações.');
  const m = models[model];
  const video = m.kind === 'video';
  const { prompt, duration, seed, image_url, end_image_url, image_urls, negative_prompt, prompt_extend, quality } = source;
  const resolution = source.resolution ?? (video ? '480p' : '1k');
  const generate_audio = source.generate_audio ?? true;
  const fail = text => { throw Error(model + ': ' + text); };
  if (typeof prompt !== 'string' || !prompt.trim() || prompt.length > 4000) fail('prompt é obrigatório, com até 4000 caracteres.');
  if (!m.res.includes(resolution)) fail('resolution aceita ' + m.res.join(', ') + '.');
  const body = { prompt: prompt.trim() };
  if (video) {
    if (!Number.isInteger(duration) || duration < m.min || duration > m.max) fail('duration deve ser inteiro de ' + m.min + ' a ' + m.max + ' segundos.');
    if (typeof generate_audio !== 'boolean') fail('generate_audio deve ser booleano.');
    // Criativo sai sempre com áudio. Só um vídeo sem fala de propósito (como demonstração de exercício)
    // pode desligar, e precisa dizer o motivo em _sem_audio.
    if (!generate_audio && !(typeof source._sem_audio === 'string' && source._sem_audio.trim())) {
      fail('criativos são gerados sempre com áudio. Para um vídeo sem som de propósito, adicione "_sem_audio": "<motivo>".');
    }
    Object.assign(body, { duration, resolution, generate_audio });
  } else {
    if (duration !== undefined || source.generate_audio !== undefined) fail('modelos de imagem não usam duration nem generate_audio.');
    body.resolution = resolution;
  }
  if (m.aspect) {
    const aspect_ratio = source.aspect_ratio ?? (video ? '9:16' : '1:1');
    if (!m.aspect.includes(aspect_ratio)) fail('aspect_ratio aceita ' + m.aspect.join(', ') + '.');
    body.aspect_ratio = aspect_ratio;
  } else if (source.aspect_ratio !== undefined) fail('o enquadramento segue a imagem de image_url; remova aspect_ratio.');
  if (seed !== undefined) {
    if (!m.seed) fail('este modelo não aceita seed.');
    if (!Number.isInteger(seed) || seed < 1 || seed > 2147483647) fail('seed deve ser inteiro de 1 a 2147483647 (a API ignora 0).');
    body.seed = seed;
  }
  if (m.input === 'frames') {
    if (!httpsUrl(image_url) || (end_image_url !== undefined && !httpsUrl(end_image_url))) fail('pede image_url (e opcionalmente end_image_url) em https. Use o comando upload para obter a URL.');
    Object.assign(body, { image_url }, end_image_url ? { end_image_url } : {});
  } else if (image_url !== undefined || end_image_url !== undefined) fail('image_url e end_image_url só valem para os modelos -i2v.');
  if (m.input === 'refs') {
    const [low, high] = m.refs;
    const list = image_urls ?? [];
    if (!Array.isArray(list) || list.length < low || list.length > high || !list.every(httpsUrl)) fail('image_urls deve ter de ' + low + ' a ' + high + ' URLs https. Use o comando upload para obtê-las.');
    if (list.length) body.image_urls = list;
  } else if (image_urls !== undefined) fail('image_urls só vale para modelos de referência (-ref, qwen-image-3-edit, grok-image-2).');
  if (negative_prompt !== undefined || prompt_extend !== undefined) {
    if (!m.qwen) fail('negative_prompt e prompt_extend só valem para os modelos qwen.');
    if (negative_prompt !== undefined) {
      if (typeof negative_prompt !== 'string' || !negative_prompt.trim() || negative_prompt.length > 2000) fail('negative_prompt deve ter texto, até 2000 caracteres.');
      body.negative_prompt = negative_prompt.trim();
    }
    if (prompt_extend !== undefined) {
      if (typeof prompt_extend !== 'boolean') fail('prompt_extend deve ser booleano.');
      // A API exige prompt_extend=true quando enable_thinking=true; ao desligar a reescrita, desliga as duas.
      Object.assign(body, { prompt_extend }, prompt_extend ? {} : { enable_thinking: false });
    }
  }
  if (quality !== undefined) {
    if (!m.grok || !['low', 'medium'].includes(quality)) fail('quality (low ou medium) só vale para grok-image-2.');
    body.quality = quality;
  }
  return { path: m.path, kind: m.kind, body };
}

async function api(path, credential, body, { unwrap = true } = {}) {
  const reply = await fetch(new URL(path, base), {
    method: body ? 'POST' : 'GET',
    headers: { Authorization: 'Key ' + credential, 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
    redirect: 'error', signal: AbortSignal.timeout(30000),
  });
  if (!reply.ok) throw Object.assign(Error('Higgsfield respondeu HTTP ' + reply.status + '.'), { status: reply.status });
  const response = await reply.json();
  return unwrap ? response?.data ?? response : response;
}

function fromUsd(value) {
  if (typeof value !== 'string' && (typeof value !== 'number' || !Number.isFinite(value))) return null;
  const match = /^(\d{1,6})(?:\.(\d+))?$/u.exec(String(value).trim());
  if (!match) return null;
  const fractional = match[2] || '';
  const amount = micros(match[1] + (fractional ? '.' + fractional.slice(0, 6) : ''));
  return amount + Number(/[1-9]/u.test(fractional.slice(6)));
}

// Tabelas de preço por segundo que a API devolve em /estimate. Só formatos conhecidos são aceitos;
// qualquer frase nova (por exemplo, uma taxa extra) deixa o preço ilegível e bloqueia o envio.
const rateList = String.raw`((?:[a-z0-9]+: \$\d+(?:\.\d+)?(?:; |, ))*[a-z0-9]+: \$\d+(?:\.\d+)?)`;
const totalRule = String.raw`Total price = selected rate × output duration in seconds\.`;
const knownNotes = String.raw`(?: Input video duration is not added to the billed duration\.)?(?: Image or audio references alone use the rate without video input\.)?`;
const cardFormats = [
  // Uma tabela só: modelos de texto e de imagem-para-vídeo.
  new RegExp('^Standard self-serve rates in USD per video second: ' + rateList + String.raw`\. ` + totalRule + '$', 'iu'),
  // Duas tabelas (com e sem vídeo de entrada): modelos de referência. O script nunca envia video_urls,
  // então vale a linha "Without video input".
  new RegExp(String.raw`^Standard self-serve rates in USD per second of generated video\.\n\n- Without video input: ` + rateList
    + String.raw`\.\n- With video input: (?:[a-z0-9]+: \$\d+(?:\.\d+)?(?:; |, ))*[a-z0-9]+: \$\d+(?:\.\d+)?\.\n\n` + totalRule + knownNotes + '$', 'iu'),
];

function rateCard(text) {
  for (const format of cardFormats) {
    const card = format.exec(text.trim());
    if (!card) continue;
    const entries = card[1].split(/; |, /u).map(entry => {
      const [resolution, rate] = entry.split(': $');
      return [resolution.toLowerCase(), fromUsd(rate)];
    });
    const rates = new Map(entries);
    if (rates.size === entries.length && entries.every(([, rate]) => rate !== null)) return rates;
  }
  return null;
}

function quoteAmount(payload, { body }) {
  for (const fields of [payload, payload?.data]) {
    for (const value of [fields?.usd, fields?.cost_usd, fields?.estimated_cost_usd]) {
      const amount = fromUsd(value);
      if (amount !== null) return { amount, source: 'provider_estimate' };
    }
    if (fields?.type !== 'description' || typeof fields.pricing_description !== 'string') continue;
    const rates = rateCard(fields.pricing_description);
    const rate = rates?.get(body.resolution);
    if (rate !== undefined && rate !== null && Number.isInteger(body.duration)) {
      return { amount: rate * body.duration, source: 'provider_rate_card' };
    }
  }
  return null;
}

function estimateResponse(spec, credential) {
  return api('/estimate/' + spec.path, credential, spec.body, { unwrap: false });
}

async function estimate(spec, credential) {
  const price = quoteAmount(await estimateResponse(spec, credential), spec);
  if (!price) throw Error('A Higgsfield aceitou a conexão, mas a resposta de preço ainda não está em um formato reconhecido. Nenhuma geração foi enviada.');
  return price;
}

function file(id, kind) {
  if (!idPattern.test(id || '')) throw Error('Informe o ID local da cotação.');
  return join(directory, id + '.' + kind + '.json');
}

async function record(id, kind) {
  const raw = await readOptional(file(id, kind));
  return raw && JSON.parse(raw);
}

function summary(job) {
  const { id, status, request_id, estimatedUsd, priceSource, message } = job;
  const outputs = job.video ? 'video' : job.images?.length ? job.images.length + ' imagem(ns)' : undefined;
  return { id, status, request_id, estimatedUsd, priceSource, outputs, message };
}

async function send(id, ceiling, credential) {
  const existing = await record(id, 'job');
  if (existing) return existing;
  const quote = await record(id, 'quote');
  if (!quote || Date.now() - quote.at > quoteAge || quote.account !== hash(credential)) {
    throw Error('Cotação vencida ou de outra chave. Consulte uma nova estimativa.');
  }
  const approved = micros(ceiling);
  if (quote.cost > approved) throw Error('A cotação original já excede o valor autorizado.');
  const { amount: live, source: priceSource } = await estimate(quote.spec, credential);
  if (live > approved || live > quote.cost) throw Error('O preço subiu para US$ ' + dollars(live) + '. Solicite nova aprovação.');
  const path = file(id, 'job');
  const job = { id, status: 'submitting', estimatedUsd: dollars(live), priceSource, account: quote.account };
  try {
    await writeFile(path, JSON.stringify(job), { flag: 'wx', mode: 0o600 });
  } catch (error) {
    if (error.code === 'EEXIST') return record(id, 'job');
    throw error;
  }
  try {
    const result = await api('/' + quote.spec.path, credential, quote.spec.body);
    if (!requestPattern.test(result.request_id || '')) throw Error('A resposta não continha um ID válido.');
    Object.assign(job, { request_id: result.request_id, status: result.status || 'queued' });
  } catch (error) {
    const rejected = [400, 401, 402, 403, 404, 422, 429].includes(error.status);
    job.status = rejected ? 'failed' : 'unknown';
    job.message = rejected ? error.message : 'Envio incerto. Confira a geração no console antes de tentar outra.';
  }
  await writeAtomic(path, JSON.stringify(job));
  return job;
}

async function loadJob(id, credential) {
  const job = await record(id, 'job');
  if (!job || job.account !== hash(credential)) throw Error('Requisição local não encontrada para esta chave.');
  return job;
}

async function status(id, credential) {
  const job = await loadJob(id, credential);
  if (!job.request_id || (terminal.has(job.status) && job.status !== 'completed')) return job;
  const result = await api('/requests/' + job.request_id + '/status', credential);
  const images = Array.isArray(result.images) ? result.images.map(item => item?.url).filter(httpsUrl) : [];
  const next = {
    ...job, status: result.status || job.status,
    message: typeof result.error === 'string' && result.error ? result.error.slice(0, 500) : undefined,
    video: result.video?.url || job.video, images: images.length ? images : job.images,
  };
  await writeAtomic(file(id, 'job'), JSON.stringify(next));
  return next;
}

const mediaTypes = { 'video/mp4': '.mp4', 'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp' };

async function download(job, filename, index = 1) {
  const isVideo = Boolean(job.video);
  const source = isVideo ? job.video : job.images?.[index - 1];
  if (job.status !== 'completed' || !source) throw Error(job.images?.length ? 'Escolha uma imagem de 1 a ' + job.images.length + '.' : 'A geração ainda não tem mídia disponível.');
  const extension = extname(filename || '').toLowerCase();
  if (isVideo ? extension !== '.mp4' : !['.png', '.jpg', '.jpeg', '.webp'].includes(extension)) {
    throw Error(isVideo ? 'Informe um caminho de saída com extensão .mp4.' : 'Informe um caminho de saída .png, .jpg ou .webp.');
  }
  const url = new URL(source);
  if (url.protocol !== 'https:' || url.username || url.password) throw Error('URL de mídia inválida.');
  const destination = resolve(filename);
  try { await stat(destination); throw Error('Já existe um arquivo nesse caminho.'); }
  catch (error) { if (error.code !== 'ENOENT') throw error; }
  const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(120000) });
  if (!response.ok || !response.body) throw Error('A mídia não pôde ser baixada. Confira a validade do arquivo no console.');
  const served = mediaTypes[(response.headers.get('content-type') || '').split(';')[0].trim().toLowerCase()];
  if (served && served !== (extension === '.jpeg' ? '.jpg' : extension)) {
    await response.body.cancel();
    throw Error('A Higgsfield entregou ' + served + '. Use essa extensão no arquivo de saída.');
  }
  let written = 0;
  const limit = new Transform({
    transform(chunk, encoding, callback) {
      written += chunk.length;
      callback(written > 250 * 1024 * 1024 ? Error('A mídia excede 250 MB.') : null, chunk);
    },
  });
  const temporary = destination + '.' + randomUUID() + '.tmp';
  try {
    await pipeline(Readable.fromWeb(response.body), limit, createWriteStream(temporary, { flags: 'wx', mode: 0o600 }));
    await link(temporary, destination);
  } finally {
    await rm(temporary, { force: true });
  }
  return destination;
}

async function upload(filename, credential) {
  const extension = (/\.[a-z]+$/iu.exec(filename || '')?.[0] || '').toLowerCase();
  const content_type = imageTypes[extension];
  if (!content_type) throw Error('Envie uma imagem .png, .jpg, .jpeg ou .webp.');
  const bytes = await readFile(filename);
  if (bytes.length > 30 * 1024 * 1024) throw Error('A imagem excede 30 MB.');
  const target = await api('/files/generate-upload-url', credential, { content_type });
  if (!httpsUrl(target?.upload_url) || !httpsUrl(target?.public_url)) throw Error('A Higgsfield não devolveu uma URL de upload válida.');
  const headers = { 'Content-Type': content_type, ...(target.upload_headers || {}) };
  const reply = await fetch(target.upload_url, { method: 'PUT', headers, body: bytes, redirect: 'error', signal: AbortSignal.timeout(120000) });
  if (!reply.ok) throw Error('Upload recusado com HTTP ' + reply.status + '.');
  return { file: resolve(filename), public_url: target.public_url };
}

async function setup() {
  if (!process.stdin.isTTY) throw Error('Execute setup num terminal interativo.');
  const muted = new Writable({ write(chunk, encoding, done) { done(); } });
  const reader = createInterface({ input: process.stdin, output: muted, terminal: true, historySize: 0 });
  reader.on('SIGINT', () => process.exit(130));
  let credential;
  try {
    process.stdout.write('Chave da API Higgsfield (entrada oculta): ');
    credential = (await reader.question('')).trim();
    process.stdout.write('\n');
  } finally { reader.close(); }
  if (!/^[!-~]{8,512}$/u.test(credential)) throw Error('Cole a chave completa copiada do console.');
  const result = await connectionTest(credential);
  await writeAtomic(keyPath, credential + '\n');
  display({ configured: true, ...result });
}

function fieldTypes(value, depth = 0) {
  if (value === null) return 'null';
  if (Array.isArray(value)) return value.length && depth < 4 ? [fieldTypes(value[0], depth + 1)] : 'array';
  if (typeof value !== 'object' || depth >= 4) return typeof value;
  return Object.fromEntries(Object.entries(value)
    .filter(([name]) => /^[a-z][a-z0-9_]{0,27}$/iu.test(name))
    .slice(0, 20).map(([name, child]) => [name, fieldTypes(child, depth + 1)]));
}

async function connectionTest(credential) {
  const spec = normalize({ prompt: 'A blue sphere on a table.', duration: 4 });
  const response = await estimateResponse(spec, credential);
  const price = quoteAmount(response, spec);
  return !price
    ? { connected: true, quoteReadable: false, responseStructure: fieldTypes(response) }
    : { connected: true, quoteReadable: true, sampleEstimatedUsd: dollars(price.amount), priceSource: price.source };
}

async function jsonFiles(paths) {
  const found = [];
  for (const path of paths) {
    if ((await stat(path)).isDirectory()) {
      const names = (await readdir(path)).filter(name => name.endsWith('.json') && !name.startsWith('.')).sort();
      found.push(...names.map(name => join(path, name)));
    } else found.push(path);
  }
  if (!found.length) throw Error('Nenhum arquivo JSON encontrado.');
  return found;
}

async function quoteFiles(paths, credential) {
  const files = await jsonFiles(paths);
  // Valida todos antes de consultar qualquer preço.
  const specs = [];
  for (const path of files) {
    try { specs.push([path, normalize(JSON.parse(await readFile(path, 'utf8')))]); }
    catch (error) { throw Error(path + ': ' + error.message); }
  }
  const quotes = [];
  for (const [path, spec] of specs) {
    const { amount: cost, source: priceSource } = await estimate(spec, credential);
    const id = randomUUID();
    await writeAtomic(file(id, 'quote'), JSON.stringify({ spec, cost, file: resolve(path), at: Date.now(), account: hash(credential) }));
    const { prompt, image_url, end_image_url, image_urls, negative_prompt, ...settings } = spec.body;
    quotes.push({ id, file: path, model: spec.path, ...settings, references: image_urls?.length || (image_url ? 1 + Number(Boolean(end_image_url)) : 0), estimatedUsd: dollars(cost), priceSource, cost });
  }
  return quotes;
}

async function sendBatch(ceiling, ids, credential) {
  if (!ids.length) throw Error('Informe os IDs das cotações.');
  if (new Set(ids).size !== ids.length) throw Error('Há IDs repetidos.');
  const approved = micros(ceiling);
  const quotes = [];
  for (const id of ids) {
    const quote = await record(id, 'quote');
    if (!quote || Date.now() - quote.at > quoteAge || quote.account !== hash(credential)) throw Error('Cotação ' + id + ' vencida ou de outra chave. Consulte novas estimativas.');
    quotes.push([id, quote]);
  }
  const total = quotes.reduce((sum, [, quote]) => sum + quote.cost, 0);
  if (total > approved) throw Error('As cotações somam US$ ' + dollars(total) + ', acima do valor autorizado. Nada foi enviado.');
  // Cada envio usa a própria cotação como teto: o total nunca passa do autorizado.
  const results = [];
  for (const [id, quote] of quotes) {
    try { results.push(summary(await send(id, dollars(quote.cost), credential))); }
    catch (error) { results.push({ id, status: 'not_sent', message: error.message }); }
  }
  return { approvedUsd: dollars(approved), quotedTotalUsd: dollars(total), results };
}

const usage = 'Uso: higgsfield.mjs setup | connection | test | models | upload IMAGEM... | estimate ARQUIVO_OU_PASTA... | submit ID TETO_USD | submit-batch TETO_TOTAL_USD ID... | status ID... | download ID ARQUIVO [N_IMAGEM] | attach ID ID_HIGGSFIELD';

try {
  const [command, ...args] = process.argv.slice(2);
  const [first, second, third] = args;
  await mkdir(directory, { recursive: true, mode: 0o700 });
  await chmod(directory, 0o700);
  if (command === 'setup') await setup();
  else if (command === 'connection') display({ configured: Boolean(await key(false)), file: keyPath });
  else if (command === 'test') display(await connectionTest(await key()));
  else if (command === 'models') {
    display(Object.fromEntries(Object.entries(models).map(([name, m]) => [name, {
      path: m.path, kind: m.kind, ...(m.kind === 'video' ? { duration: m.min + '-' + m.max } : {}), resolution: m.res,
      aspect_ratio: m.aspect || 'segue a imagem', seed: Boolean(m.seed), input: m.input === 'refs' ? 'image_urls ' + m.refs.join('-') : m.input === 'frames' ? 'image_url + end_image_url' : 'texto',
    }])));
  } else if (command === 'upload') {
    if (!args.length) throw Error('Informe ao menos uma imagem.');
    const credential = await key();
    const results = [];
    for (const name of args) results.push(await upload(name, credential));
    display(results.length === 1 ? results[0] : results);
  } else if (command === 'estimate') {
    if (!args.length) throw Error('Informe o arquivo JSON do criativo ou uma pasta com JSONs.');
    const quotes = await quoteFiles(args, await key());
    const clean = quotes.map(({ cost, ...quote }) => quote);
    if (clean.length === 1 && !(await stat(first)).isDirectory()) display({ ...clean[0], expiresInMinutes: 30 });
    else display({ quotes: clean, count: clean.length, totalUsd: dollars(quotes.reduce((sum, quote) => sum + quote.cost, 0)), expiresInMinutes: 30 });
  } else if (command === 'submit') display(summary(await send(first, second, await key())));
  else if (command === 'submit-batch') display(await sendBatch(first, args.slice(1), await key()));
  else if (command === 'status') {
    if (!args.length) throw Error('Informe o ID local.');
    const credential = await key();
    const results = [];
    for (const id of args) {
      try { results.push(summary(await status(id, credential))); }
      catch (error) { results.push({ id, message: error.message }); }
    }
    display(results.length === 1 ? results[0] : results);
  } else if (command === 'download') {
    const index = third === undefined ? 1 : Number(third);
    if (!Number.isInteger(index) || index < 1) throw Error('N_IMAGEM deve ser 1 ou maior.');
    const job = await status(first, await key());
    display({ ...summary(job), file: await download(job, second, index) });
  } else if (command === 'attach') {
    const job = await loadJob(first, await key());
    if (!['unknown', 'submitting'].includes(job.status) || !requestPattern.test(second || '')) throw Error('Informe o ID encontrado no console para um envio pendente.');
    job.request_id = second;
    job.status = 'queued';
    delete job.message;
    await writeAtomic(file(first, 'job'), JSON.stringify(job));
    display(summary(job));
  } else throw Error(usage);
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
