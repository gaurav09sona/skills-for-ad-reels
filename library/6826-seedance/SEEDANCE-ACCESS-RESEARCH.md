# Seedance Direct Access Research
**Date:** February 11, 2026
**Researcher:** Alex Rivera (Multi-Perspective Analyst)

---

## 1. Volcengine (火山引擎) API Access

### Key Finding: Volcengine is the CHINA-DOMESTIC platform. BytePlus is the INTERNATIONAL version.

**Volcengine (domestic China):**
- Requires Chinese business license and real-name verification
- Chinese phone number required for registration
- Payment in RMB via WeChat Pay / Alipay
- Console: console.volcengine.com
- NOT practical for Singapore-based users

**BytePlus (international -- THIS IS YOUR PATH):**
- BytePlus is ByteDance's international cloud platform (byteplus.com)
- ModelArk is their AI model marketplace on BytePlus
- Available in 40+ countries including Singapore explicitly
- BytePlus Pte. Ltd. is actually a Singapore-registered entity
- No Chinese phone number required
- Standard international payment methods accepted
- Free tier: 500K tokens for new users, no credit card required
- Real-name registration for China mainland nodes only (not required for international use)

**Current Seedance models on BytePlus ModelArk:**
- Seedance 1.5 Pro (latest available via API)
- Seedance 1.0 Pro
- Seedance 1.0 Pro-Fast
- Seedance 1.0 Lite
- Seedance 2.0 is NOT yet on BytePlus ModelArk as of Feb 11, 2026

**API Documentation:** docs.byteplus.com/en/docs/ModelArk/1366799

---

## 2. Volcengine/BytePlus Pricing vs fal.ai

### BytePlus ModelArk Official Pricing (USD per million tokens):

| Model | Online Inference | Offline Inference |
|-------|-----------------|-------------------|
| Seedance 1.5 Pro (no audio) | $1.20/M tokens | $0.60/M tokens |
| Seedance 1.5 Pro (with audio) | $2.40/M tokens | $1.20/M tokens |
| Seedance 1.0 Pro | $2.50/M tokens | $1.25/M tokens |
| Seedance 1.0 Pro-Fast | $1.00/M tokens | $0.50/M tokens |
| Seedance 1.0 Lite | $1.80/M tokens | $0.90/M tokens |

Token formula: (Width x Height x FPS x Duration) / 1024

### fal.ai Pricing:

| Model | Cost per 5s Video | Per Million Tokens |
|-------|-------------------|-------------------|
| Seedance 1.0 Pro (1080p) | ~$0.62 | $2.50/M |
| Seedance 1.0 Lite (720p) | ~$0.18 | $1.80/M |
| Seedance 1.5 Pro (720p, with audio) | ~$0.26 | $2.40/M |
| Seedance 1.5 Pro (720p, no audio) | - | $1.20/M |

### Comparison Analysis:

**BytePlus is CHEAPER for high volume** -- the per-token rates are identical or lower, especially with offline inference (async/batch) at 50% discount. fal.ai appears to use the same token pricing as BytePlus for online inference, meaning fal.ai likely adds zero or minimal markup on the raw model cost. The real advantage of BytePlus direct is the offline/batch inference at half price.

**fal.ai advantages:** Simpler DX, no account setup friction, pay-per-use, already integrated if you're using their SDK.

---

## 3. Dreamina Access

### What is Dreamina?
- Dreamina is the INTERNATIONAL consumer-facing brand for ByteDance's Jimeng AI (即梦)
- Accessible at dreamina.capcut.com
- Integrated with CapCut ecosystem
- Provides web-based access to Seedance models including 2.0

### Access Details:
- **Web interface only** -- no API access through Dreamina
- Available internationally via CapCut account (Google/email sign-up)
- No Chinese phone number required for Dreamina/CapCut
- Seedance 2.0 IS available on Dreamina as of Feb 2026
- Free trial available with limited credits
- Paid subscription plans through CapCut (Standard/Pro tiers)

### Jimeng AI (Chinese version):
- The domestic Chinese version of Dreamina
- Requires Douyin (Chinese TikTok) account
- Subscription ~69 RMB/month (~$9.60 USD)
- Has Seedance 2.0 with full features
- Payment requires WeChat Pay / Alipay

### Little Skylark (Xiao Yunque) App:
- Mobile app with free Seedance 2.0 access during promo period
- 3 free generations for new users
- 120 daily points (enough for ~15 seconds of video)
- No commercial rights

---

## 4. Seedance 2.0 Access -- Current State (Feb 11, 2026)

### Where Seedance 2.0 is available RIGHT NOW:

| Platform | Available? | Access Type | International? |
|----------|-----------|-------------|----------------|
| Jimeng AI (China) | YES | Web UI | No (Douyin account needed) |
| Dreamina (capcut) | YES | Web UI | Yes |
| Little Skylark app | YES | Mobile app | Limited |
| BytePlus ModelArk API | NO | API | N/A (not yet) |
| Volcengine Ark API | NO | API | N/A (China only) |
| fal.ai | NO | API | N/A (not yet) |
| WaveSpeed | YES | API | Yes |
| Replicate | Coming soon | API | Yes |
| Atlas Cloud | Coming late Feb | API | Yes |

### Timeline:
- Feb 8, 2026: Seedance 2.0 launched in limited beta on Jimeng/Dreamina
- Late Feb 2026: Expected expansion to CapCut, Higgsfield, Imagine.Art
- BytePlus/Volcengine API: No confirmed date for Seedance 2.0 API yet
- Third-party APIs (fal.ai, Replicate): Expanding -- fal.ai likely to add it soon given they already carry 1.0 and 1.5

### WaveSpeed (only confirmed third-party API with Seedance 2.0 NOW):
- wavespeed.ai
- Seedance 2.0 available as of early Feb 2026
- Free trial available
- Standard REST API
- Pricing not publicly documented yet

---

## 5. Region Restrictions for Singapore/Southeast Asia

### BytePlus (RECOMMENDED PATH):
- Singapore is EXPLICITLY listed as supported region
- BytePlus Pte. Ltd. is incorporated in Singapore
- No Chinese identity verification required
- Standard international payment methods
- English documentation available
- Legal jurisdiction: Singapore International Arbitration Centre
- **Verdict: FULLY ACCESSIBLE from Singapore**

### Volcengine (China domestic):
- Requires Chinese real-name registration (business license)
- Chinese phone number required
- RMB payment only (WeChat Pay / Alipay)
- Console and docs primarily in Chinese
- **Verdict: NOT PRACTICAL from Singapore**

### Dreamina (consumer):
- Available internationally via CapCut
- No Chinese phone required
- Standard international sign-up
- **Verdict: ACCESSIBLE but no API, web UI only**

### fal.ai:
- Globally accessible
- Standard payment methods
- No region restrictions
- Only has up to Seedance 1.5 Pro currently
- **Verdict: FULLY ACCESSIBLE, but no 2.0 yet**

---

## Synthesis: Best Paths for Singapore-based Access

### For Seedance 1.0/1.5 API access (available now):
1. **fal.ai** -- Simplest, pay-per-use, same token pricing as BytePlus online
2. **BytePlus ModelArk** -- Direct from ByteDance international, 50% cheaper with offline inference, Singapore supported
3. **Volcengine** -- Skip this, use BytePlus instead

### For Seedance 2.0 API access (right now, Feb 2026):
1. **WaveSpeed** -- Only confirmed third-party API with 2.0 currently
2. **Dreamina web UI** -- Available now but no API, good for testing/demos

### For Seedance 2.0 API access (coming weeks):
1. **BytePlus ModelArk** -- Will likely be the cheapest once available
2. **fal.ai** -- Will likely add it soon, simplest integration
3. **Replicate / Atlas Cloud** -- Coming late Feb 2026

---

## Sources

- BytePlus ModelArk Pricing: https://docs.byteplus.com/en/docs/ModelArk/1544106
- BytePlus International Availability: https://docs.byteplus.com/en/docs/ModelArk/availability
- BytePlus Real Name Registration: https://docs.byteplus.com/en/docs/byteplus-platform/docs-real-name-registration
- fal.ai Seedance Models: https://fal.ai/models/fal-ai/bytedance/seedance/v1/pro/image-to-video
- fal.ai Seedance 1.5 Pro: https://fal.ai/models/fal-ai/bytedance/seedance/v1.5/pro/text-to-video
- Dreamina Seedance 2.0: https://dreamina.capcut.com/tools/seedance-2-0
- Seedance 2.0 Access Guide: https://www.glbgpt.com/hub/how-to-access-seedance-2-0/
- WaveSpeed Seedance 2.0: https://wavespeed.ai/blog/posts/blog-how-to-use-seedance-2-0-wavespeed/
- Apiyi Seedance 2.0 Guide: https://help.apiyi.com/en/seedance-2-api-video-generation-guide-en.html
- BytePlus Seedance Product Page: https://www.byteplus.com/en/product/seedance
- BytePlus Model Releases: https://docs.byteplus.com/en/docs/ModelArk/1159178
