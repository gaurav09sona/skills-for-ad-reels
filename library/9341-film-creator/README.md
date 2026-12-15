# 🎬 Film Creator - AI Film Production Assistant

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Node Version](https://img.shields.io/badge/node-%3E%3D18.0.0-brightgreen)](https://nodejs.org/)

Transform a single sentence or image into a complete 30-second cinematic film with AI.

[English](#english) | [中文](#中文)

---

## English

### 🌟 What is Film Creator?

Film Creator is an end-to-end AI film production assistant that:

1. Takes your creative concept (text or image)
2. Generates a professional screenplay with 5 scenes
3. Creates high-quality video for each scene using AI
4. Assembles them into a polished 30-second film

**Perfect for:**
- Social media content creators
- Marketing professionals
- Filmmakers and storytellers
- AI enthusiasts
- Anyone who wants to create videos quickly

### ✨ Features

- 🎭 **Professional Screenplay Generation** - 5-scene structure with camera directions
- 🎥 **Multi-Model Support** - Google Veo, OpenAI Sora, BytePlus Seedance
- 🎨 **Style Control** - Specify genre, mood, and visual style
- 📐 **Flexible Aspect Ratios** - 16:9, 9:16, 1:1, and custom
- 🖼️ **Image Input** - Use images as creative inspiration
- 🎬 **Automatic Assembly** - Seamlessly combines scenes with FFmpeg

### 🚀 Quick Start

#### Prerequisites

- Node.js 18+
- AI_GATEWAY_API_KEY environment variable

#### Installation

\`\`\`bash
# Clone the repository
git clone https://github.com/Y1fe1-Yang/film-creator-skill.git
cd film-creator-skill

# Install FFmpeg dependencies
npm install @ffmpeg-installer/ffmpeg @ffprobe-installer/ffprobe fluent-ffmpeg
\`\`\`

#### Basic Usage

\`\`\`bash
# Create a film from text
node scripts/create_film.js "A lonely robot discovers the last flower on Earth"

# Create vertical video for social media
node scripts/create_film.js "A street dancer performs in the rain" --aspect-ratio "9:16"

# Use premium model
node scripts/create_film.js "A cyberpunk detective story" --model "openai/sora-2-pro"
\`\`\`

### 📖 Examples

See [examples.md](references/examples.md) for detailed usage examples.

### 🎯 Supported Models

- \`google/veo-3.1-generate-preview\` (Recommended)
- \`openai/sora-2-pro\` (Highest quality)
- \`byteplus/seedance-1-0-pro\` (Flexible ratios)

### 📚 Documentation

- [Complete Documentation](SKILL.md)
- [Usage Guide (中文)](USAGE_GUIDE.md)
- [Examples](references/examples.md)

---

## 中文

### 🌟 Film Creator 是什么？

Film Creator 是一个端到端的 AI 电影制作助手。

### 🚀 快速开始

\`\`\`bash
# 克隆仓库
git clone https://github.com/Y1fe1-Yang/film-creator-skill.git
cd film-creator-skill

# 安装依赖
npm install @ffmpeg-installer/ffmpeg @ffprobe-installer/ffprobe fluent-ffmpeg

# 创建电影
node scripts/create_film.js "一个孤独的机器人发现了地球上最后一朵花"
\`\`\`

详细文档请查看 [USAGE_GUIDE.md](USAGE_GUIDE.md)

---

## 📄 License

MIT License - see [LICENSE](LICENSE)

**Made with ❤️ by [Y1fe1-Yang](https://github.com/Y1fe1-Yang)**
