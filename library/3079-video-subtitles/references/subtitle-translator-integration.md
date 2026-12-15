# Subtitle Translator Integration

## External Tool: subtitle-translator

GitHub: https://github.com/rockbenben/subtitle-translator
Live: https://tools.newzone.top/en/subtitle-translator

### Why Use It Instead of Custom Translation

| Custom Translation | subtitle-translator |
|-------------------|---------------------|
| 7 languages | 120+ languages |
| Single file | Batch processing |
| No caching | IndexedDB cache |
| No bilingual | Bilingual output |
| Custom code to maintain | Battle-tested, MIT licensed |

### Integration Pattern (Option C: Replace)

User chose to replace custom translator with subtitle-translator:

1. **YSub** handles: YouTube download + subtitle extraction
2. **subtitle-translator** handles: translation via browser
3. **User flow**: Download → Upload .srt → Translate → Download result

### Implementation

```python
# app/config.py - Add subtitle-translator URL
self.subtitle_translator_url: str = os.getenv(
    "SUBTITLE_TRANSLATOR_URL", "http://localhost:3000"
)

# app/main.py - Add translate link to job detail
if job.status == "completed" and job.subtitle_en_path:
    dl += f'<a href="{translator_url}" target="_blank" class="translate-btn">🌐 Translate</a>'

# .env - Configure
SUBTITLE_TRANSLATOR_URL=http://localhost:3000
```

### Deployment

```bash
# Deploy subtitle-translator (npm works, yarn optional)
git clone https://github.com/rockbenben/subtitle-translator.git
cd subtitle-translator
npm install
npm run build
# IMPORTANT: next.config.ts has output:export, so use serve, not next start
npx serve@latest out -l 3000
# Runs on localhost:3000
```

**Docker alternative:**
```bash
# May fail on Windows due to credential issues
docker build -t subtitle-translator .
docker run -d -p 3000:3000 --name subtitle-translator subtitle-translator
```

**API Configuration — Manual (in browser):**
1. Open http://localhost:3000/en
2. Click ⚙️ Settings (top-right)
3. Select **Custom (OpenAI-compatible)** provider
4. Fill:
   - Base URL: `https://rk7xybk.abc-tunnel.us/v1`
   - API Key: `sk-b85...3c28`
   - Model: `mimo/mimo-v2.5`
5. Click Save

**Note:** API keys are stored in browser localStorage, not in config files.

**API Configuration — Programmatic (via Playwright/JS):**

subtitle-translator is client-side only. You can configure it programmatically by setting localStorage keys:

```javascript
// Provider key for "Custom (OpenAI-compatible)" is "llm"
localStorage.setItem('translation-method', 'llm');

const configs = JSON.parse(localStorage.getItem('translation-configs') || '{}');
configs['llm'] = {
  apiKey: 'sk-...',
  url: 'https://rk7xybk.abc-tunnel.us/v1/chat/completions',  // Full path!
  model: 'mimo/mimo-v2.5',
  temperature: 0.3,
  maxTokens: 4096,
  sendSystemPrompt: true
};
localStorage.setItem('translation-configs', JSON.stringify(configs));
localStorage.setItem('translation-targetLanguage', 'id');
```

**Critical localStorage keys:**
| Key | Value | Description |
|-----|-------|-------------|
| `translation-method` | `"llm"` | Custom OpenAI-compatible provider |
| `translation-configs` | `{"llm": {...}}` | API credentials per provider |
| `translation-targetLanguage` | `"id"` | Target language code |

**Pitfalls:**
- Provider key is `llm`, not `customOpenAI` — source code uses `llm` as the registry key
- URL field needs full path: `https://base/v1/chat/completions` not just `https://base/v1`
- After setting localStorage, MUST reload page (`page.goto()`) for React state to pick up changes
- When Playwright navigates between multiple web apps (localhost:3000 and localhost:3100), use `browser_tabs(action='new', url=...)` to open a new tab instead of navigating the current one

### User Flow

```
1. Paste YouTube URL → YSub downloads video + .srt
2. Job complete → "Translate Subtitle" button appears
3. Click → opens subtitle-translator (localhost:3000)
4. Upload .srt → translate → download translated file
```

### When to Use This Pattern

- When an existing open-source tool does the job better than custom code
- When the user explicitly says "use X instead of building"
- When the translation quality from your tool isn't good enough
- When you need features your tool doesn't have (batch, bilingual, 120+ languages)

### When NOT to Use This Pattern

- When you need backend integration (API calls, not browser-based)
- When the external tool is client-side only (can't call from Python)
- When the user wants a fully integrated single-app experience

## Related Tools

| Tool | Purpose | URL |
|------|---------|-----|
| subtitle-translator | Batch translation | github.com/rockbenben/subtitle-translator |
| yt-dlp | Video download | yt-dlp.org |
| ffmpeg | Video processing | ffmpeg.org |
| pysrt | SRT parsing | pypi.org/project/pysrt |
