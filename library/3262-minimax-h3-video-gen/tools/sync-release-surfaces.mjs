#!/usr/bin/env node

import { cp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const readme = await readFile(path.join(root, "README.md"), "utf8");

const npmReadme = readme.replaceAll(
  "utm_source=github&utm_medium=readme",
  "utm_source=npm&utm_medium=package",
);
await writeFile(path.join(root, "README.npm.md"), npmReadme);

const localizedNotices = {
  "README.de.md":
    "> Sprachhinweis: Die technische Referenz bleibt bewusst auf Englisch, damit Befehle, Modell-IDs und API-Verträge exakt bleiben.",
  "README.es.md":
    "> Nota de idioma: La referencia técnica se mantiene en inglés para preservar exactamente los comandos, los identificadores de modelo y el contrato de la API.",
  "README.fr.md":
    "> Note linguistique : la référence technique reste en anglais afin de préserver exactement les commandes, les identifiants de modèle et le contrat API.",
  "README.ja.md":
    "> 言語について: コマンド、モデル ID、API 契約を正確に保つため、技術リファレンスは英語のまま掲載しています。",
  "README.ko.md":
    "> 언어 안내: 명령어, 모델 ID, API 계약을 정확히 유지하기 위해 기술 문서는 영어로 제공합니다.",
  "README.pt.md":
    "> Nota de idioma: A referência técnica permanece em inglês para preservar com exatidão os comandos, IDs de modelo e o contrato da API.",
  "README.ru.md":
    "> Примечание о языке: техническая справка сохранена на английском, чтобы команды, идентификаторы моделей и контракт API оставались точными.",
  "README.tr.md":
    "> Dil notu: Komutların, model kimliklerinin ve API sözleşmesinin doğruluğunu korumak için teknik başvuru İngilizce tutulmuştur.",
  "README.zh-CN.md":
    "> 语言说明：为确保命令、模型 ID 与 API 契约完全准确，技术参考保留英文。",
  "README.zh-TW.md":
    "> 語言說明：為確保指令、模型 ID 與 API 契約完全準確，技術參考保留英文。",
};

const titleEnd = readme.indexOf("\n");
for (const [filename, notice] of Object.entries(localizedNotices)) {
  const localized =
    readme.slice(0, titleEnd + 1) +
    `\n${notice}\n` +
    readme.slice(titleEnd + 1);
  await writeFile(path.join(root, filename), localized);
}

const skillRoot = path.join(root, "skills", "minimax-h3-video-gen");
await rm(skillRoot, { recursive: true, force: true });
await mkdir(skillRoot, { recursive: true });

for (const filename of ["SKILL.md", "LICENSE"]) {
  await cp(path.join(root, filename), path.join(skillRoot, filename));
}
for (const directory of ["docs", "examples", "references"]) {
  await cp(path.join(root, directory), path.join(skillRoot, directory), {
    recursive: true,
  });
}
await mkdir(path.join(skillRoot, "scripts"), { recursive: true });
await cp(
  path.join(root, "scripts", "minimax-h3-video-gen.sh"),
  path.join(skillRoot, "scripts", "minimax-h3-video-gen.sh"),
);

console.log("Synchronized README.npm.md, localized README entrypoints, and nested skill files.");
