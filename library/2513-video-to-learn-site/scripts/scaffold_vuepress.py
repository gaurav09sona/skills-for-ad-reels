#!/usr/bin/env python3
"""Scaffold a minimal VuePress 2 learning site.

Usage:
    python3 scaffold_vuepress.py <site_dir> [slides_dir=slides]

Creates the project, copies slides into docs/.vuepress/public/slides/,
and writes package.json, docs/.vuepress/config.js, and docs/README.md.
The assistant then authors the content pages and runs `pnpm install && pnpm docs:build`.
"""
import os, sys, shutil

SITE = sys.argv[1] if len(sys.argv) > 1 else "learn-site"
SLIDES = sys.argv[2] if len(sys.argv) > 2 else "slides"
DOCS = os.path.join(SITE, "docs")
PUB = os.path.join(DOCS, ".vuepress", "public", "slides")
os.makedirs(PUB, exist_ok=True)

if os.path.isdir(SLIDES):
    copied = 0
    for f in sorted(os.listdir(SLIDES)):
        if f.lower().endswith((".jpg", ".png")):
            shutil.copy(os.path.join(SLIDES, f), os.path.join(PUB, f))
            copied += 1
    print(f"copied {copied} slides -> {PUB}")
else:
    print(f"warning: {SLIDES} not found, skipping slide copy")

pkg = """{
  "name": "learn-site",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "docs:dev": "vuepress dev docs",
    "docs:build": "vuepress build docs",
    "docs:clean": "rm -rf docs/.vuepress/dist .cache"
  },
  "devDependencies": {
    "vue": "^3.4.0",
    "vuepress": "next",
    "@vuepress/bundler-vite": "next",
    "@vuepress/theme-default": "next",
    "sass-embedded": "^1.0.0"
  }
}
"""
with open(os.path.join(SITE, "package.json"), "w") as f:
    f.write(pkg)

cfg = """import { defineUserConfig } from "vuepress";
import { defaultTheme } from "@vuepress/theme-default";

export default defineUserConfig({
  base: "./",
  lang: "zh-CN",
  title: "学习站点",
  description: "由视频整理的学习站点",
  theme: defaultTheme({
    // 在这里加导航和侧边栏。示例：
    // navbar: [{ text: "首页", link: "/" }, { text: "总结", link: "/summary" }],
    // sidebar: [
    //   { text: "分享一", link: "/share1" },
    //   { text: "总结", link: "/summary" },
    // ],
  }),
});
"""
os.makedirs(os.path.join(DOCS, ".vuepress"), exist_ok=True)
with open(os.path.join(DOCS, ".vuepress", "config.js"), "w") as f:
    f.write(cfg)

readme = """# 学习站点

> 由视频整理而成。导航与侧边栏请在 `.vuepress/config.js` 中补充。

- [示例页面](/share1)（把本页替换成你的内容页）
"""
with open(os.path.join(DOCS, "README.md"), "w") as f:
    f.write(readme)

print(f"scaffolded VuePress site at {SITE}")
print("next: cd", SITE, "&& pnpm install && pnpm docs:build")
