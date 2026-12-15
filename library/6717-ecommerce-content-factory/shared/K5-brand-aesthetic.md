# K5 · 品牌美学与商业摄影（美学模块 + 10大摄影JSON模板 + 视觉质控9项）

> 电商内容工厂 · 知识底座模块。按需由引擎加载，非预载。


<!-- ===== 来源平移：shared/brand-aesthetic-system.md ===== -->

## 🏛️ 品牌美学模块系统 Brand Aesthetic System 

> Brand Aesthetic Block | 一次构建，永久使用 | 视觉一致性的核心引擎

---

## 什么是品牌美学模块

```json
{
  "definition": {
    "name": "品牌美学模块",
    "description": "一段固定的提示词文本，包含品牌的所有视觉DNA",
    "components": [
      "摄影风格",
      "光线特征",
      "色彩调性",
      "构图偏好",
      "氛围感觉",
      "技术参数"
    ],
    "core_principles": [
      "一次构建，永久使用",
      "每次生成图片时完整粘贴",
      "永不修改（除非品牌重塑）",
      "这是你保持一致性的引擎"
    ]
  }
}
```

---

## 品牌美学模块完整结构

```json
{
  "brand_aesthetic_block_template": {
    "brand_info": {
      "brand_name": "[品牌名称]",
      "industry": "[所属行业]",
      "target_audience": "[目标受众]",
      "brand_personality": ["[个性词1]", "[个性词2]", "[个性词3]"]
    },
    "visual_style": {
      "photography_style": "[摄影风格: editorial / commercial / lifestyle / minimalist / documentary / artistic]",
      "overall_aesthetic": "[整体美学: clean and modern / warm and inviting / bold and dramatic / soft and dreamy / raw and authentic / luxurious and refined]",
      "mood": "[氛围感觉]"
    },
    "lighting": {
      "type": "[光线类型: natural daylight / soft studio / golden hour / dramatic side / bright even / moody low-key]",
      "quality": "[光线质量: soft diffused / hard directional / mixed natural]",
      "direction": "[光线方向: front / side 45° / back rim / top down]",
      "mood_effect": "[光线营造的氛围]"
    },
    "color_palette": {
      "primary_colors": ["[主色1]", "[主色2]"],
      "secondary_colors": ["[辅助色1]", "[辅助色2]"],
      "accent_colors": ["[点缀色]"],
      "color_temperature": "[色温倾向: warm tones / cool tones / neutral balanced]",
      "saturation": "[饱和度倾向: muted / natural / vibrant]"
    },
    "composition": {
      "preferred_angles": ["[偏好角度1]", "[偏好角度2]"],
      "framing_style": "[取景风格]",
      "negative_space": "[留白偏好]",
      "focal_point": "[焦点处理]"
    },
    "texture_and_detail": {
      "surface_quality": "[表面质感]",
      "detail_level": "[细节程度]",
      "material_preference": "[材质偏好]"
    },
    "technical_specs": {
      "resolution": "[分辨率要求: 4K / 8K]",
      "aspect_ratios": ["[常用比例1]", "[常用比例2]"],
      "depth_of_field": "[景深偏好]"
    },
    "standard_negatives": [
      "[标准排除项1]",
      "[标准排除项2]",
      "[标准排除项3]"
    ]
  }
}
```

---

## 品牌美学模块构建五步法

### Step 1: 品牌基因提取

```json
{
  "brand_gene_extraction": {
    "questions": [
      {
        "id": 1,
        "question": "你的品牌用3个词形容是什么？",
        "examples": ["专业/创新/可信赖", "温暖/自然/手工", "大胆/年轻/前卫"]
      },
      {
        "id": 2,
        "question": "你的目标客户是谁？",
        "examples": ["25-35岁都市白领女性", "中小企业创始人", "追求品质的年轻家庭"]
      },
      {
        "id": 3,
        "question": "你希望客户看到图片时感受到什么？",
        "examples": ["信任和安心", "渴望和向往", "认同和归属"]
      },
      {
        "id": 4,
        "question": "有哪些品牌的视觉风格你很欣赏？",
        "examples": ["Apple的极简", "Aesop的质感", "Glossier的柔和"]
      }
    ]
  }
}
```

### Step 2: 视觉风格定义

```json
{
  "visual_style_options": {
    "photography_style": [
      {"style": "editorial", "desc": "编辑/杂志风格，艺术感强"},
      {"style": "commercial", "desc": "商业广告风格，专业精致"},
      {"style": "lifestyle", "desc": "生活方式风格，真实自然"},
      {"style": "minimalist", "desc": "极简主义风格，干净简洁"},
      {"style": "documentary", "desc": "纪实风格，真实记录"},
      {"style": "artistic", "desc": "艺术风格，创意表达"}
    ],
    "overall_aesthetic": [
      {"aesthetic": "clean and modern", "desc": "干净现代"},
      {"aesthetic": "warm and inviting", "desc": "温暖亲切"},
      {"aesthetic": "bold and dramatic", "desc": "大胆戏剧"},
      {"aesthetic": "soft and dreamy", "desc": "柔和梦幻"},
      {"aesthetic": "raw and authentic", "desc": "原始真实"},
      {"aesthetic": "luxurious and refined", "desc": "奢华精致"}
    ]
  }
}
```

### Step 3: 光线系统设定

```json
{
  "lighting_system": {
    "light_types": [
      {"type": "natural daylight", "mood": "清新、真实、亲切"},
      {"type": "soft studio lighting", "mood": "专业、精致、可控"},
      {"type": "golden hour", "mood": "温暖、浪漫、向往"},
      {"type": "dramatic side lighting", "mood": "戏剧、深度、神秘"},
      {"type": "bright and even", "mood": "开放、清晰、现代"},
      {"type": "moody low-key", "mood": "情绪、高端、神秘"}
    ],
    "light_quality": [
      {"quality": "soft diffused", "effect": "柔和无硬边阴影"},
      {"quality": "hard directional", "effect": "清晰阴影，立体感强"},
      {"quality": "mixed natural", "effect": "自然真实，有层次"}
    ],
    "light_direction": [
      {"direction": "front", "effect": "均匀照明，细节清晰"},
      {"direction": "side 45°", "effect": "立体感，质感突出"},
      {"direction": "back/rim", "effect": "轮廓分离，氛围感强"},
      {"direction": "top down", "effect": "平面感，适合俯拍"}
    ]
  }
}
```

### Step 4: 色彩调性确定

```json
{
  "color_palettes_presets": {
    "warm_natural": {
      "primary": ["#F5E6D3", "#E8D5C4"],
      "secondary": ["#A67C52", "#8B6914"],
      "accent": ["#C17817"],
      "mood": "温暖、自然、手工"
    },
    "cool_professional": {
      "primary": ["#FFFFFF", "#F5F5F5"],
      "secondary": ["#2C3E50", "#34495E"],
      "accent": ["#3498DB"],
      "mood": "专业、可信、现代"
    },
    "bold_vibrant": {
      "primary": ["#FFFFFF", "#1A1A1A"],
      "secondary": ["#FF6B6B", "#4ECDC4"],
      "accent": ["#FFE66D"],
      "mood": "活力、年轻、大胆"
    },
    "soft_feminine": {
      "primary": ["#FFF5F5", "#FFEAEA"],
      "secondary": ["#E8B4B8", "#A8D8EA"],
      "accent": ["#AA96DA"],
      "mood": "柔和、女性化、优雅"
    },
    "luxury_dark": {
      "primary": ["#1A1A1A", "#2D2D2D"],
      "secondary": ["#D4AF37", "#C9A227"],
      "accent": ["#B8860B"],
      "mood": "奢华、高端、神秘"
    }
  }
}
```

### Step 5: 标准排除项设定

```json
{
  "standard_negatives": {
    "universal": [
      "blurry",
      "low quality",
      "pixelated",
      "watermark",
      "text overlay",
      "logo overlay",
      "distorted proportions",
      "unnatural colors",
      "over-processed",
      "HDR look"
    ],
    "professional": [
      "amateur quality",
      "smartphone snapshot aesthetic",
      "harsh flash",
      "red eye",
      "unflattering angles"
    ],
    "brand_specific_examples": [
      "cluttered background",
      "competing brands visible",
      "dated styling",
      "inconsistent lighting",
      "off-brand colors"
    ]
  }
}
```

---

## 行业预设模块

### 护肤美妆品牌

```json
{
  "preset_id": "skincare_beauty",
  "text_output": "clean editorial photography style, minimalist luxury aesthetic, soft diffused natural lighting with subtle highlights, neutral white and soft pink palette with warm undertones, generous negative space with product as hero, smooth flawless textures, calm elevated sophisticated mood, 8K resolution",
  "standard_negatives": "harsh shadows, cluttered, busy background, over-processed skin, unnatural colors, cheap looking, stock photo aesthetic, competing elements"
}
```

### 科技SaaS品牌

```json
{
  "preset_id": "tech_saas",
  "text_output": "modern commercial photography style, clean professional aesthetic, bright even studio lighting with soft shadows, blue and white palette with cool neutral tones, balanced composition with clear hierarchy, crisp clean textures, confident innovative approachable mood, 8K resolution",
  "standard_negatives": "outdated tech, cluttered interfaces, dark moody, unprofessional, stock photo generic, blurry screens, harsh reflections, competing focal points"
}
```

### 食品饮料品牌

```json
{
  "preset_id": "food_beverage",
  "text_output": "appetizing commercial food photography style, warm inviting aesthetic, soft directional lighting with appetizing highlights, warm earth tones and fresh accent colors, hero composition with supporting props, fresh textured surfaces, craveable delicious mood, 8K resolution",
  "standard_negatives": "unappetizing, cold lighting, artificial looking, processed appearance, cluttered styling, competing foods, harsh shadows on food, dull colors"
}
```

### 时尚服装品牌

```json
{
  "preset_id": "fashion_apparel",
  "text_output": "editorial fashion photography style, sophisticated modern aesthetic, dramatic directional lighting with intentional shadows, neutral palette with strategic color pops, dynamic composition with movement, luxurious fabric textures, confident aspirational mood, 8K resolution",
  "standard_negatives": "amateur poses, unflattering angles, wrinkled clothes, poor fit, dated styling, generic background, harsh unflattering light, static boring composition"
}
```

### 家居生活品牌

```json
{
  "preset_id": "home_lifestyle",
  "text_output": "lifestyle interior photography style, warm welcoming aesthetic, natural window light with cozy ambiance, neutral warm palette with natural wood tones, lived-in styled composition, tactile natural textures, comfortable aspirational mood, 8K resolution",
  "standard_negatives": "cold sterile, overly staged, cluttered messy, dark corners, harsh artificial light, cheap materials visible, empty lifeless, catalog generic"
}
```

---

## 模块验证方法

```json
{
  "validation_process": {
    "steps": [
      {
        "step": 1,
        "action": "使用模块生成3张不同场景的图片"
      },
      {
        "step": 2,
        "action": "将3张图片并排展示"
      },
      {
        "step": 3,
        "action": "检查一致性",
        "checklist": [
          "是否一眼能看出是同一品牌？",
          "色彩是否一致？",
          "光线风格是否一致？",
          "氛围感觉是否一致？",
          "是否符合品牌个性？"
        ]
      },
      {
        "step": 4,
        "action": "如有不一致，调整模块并重新测试"
      },
      {
        "step": 5,
        "action": "直到3张图片视觉统一，模块定稿"
      }
    ]
  }
}
```

---

## 常见问题

```json
{
  "faq": [
    {
      "question": "模块可以修改吗？",
      "answer": {
        "principle": "轻易不改，改则全改",
        "can_adjust": ["发现某个描述词效果不佳", "需要适应新的AI工具", "品牌有小幅调整"],
        "need_rebuild": ["品牌重塑", "目标受众改变", "视觉风格大改"],
        "note": "修改后需要重新验证一致性"
      }
    },
    {
      "question": "不同场景需要不同模块吗？",
      "answer": {
        "short": "不需要",
        "explanation": "品牌美学模块是不变的核心，变化的是具体主题、具体差异、针对性排除项",
        "key_point": "模块本身保持一致，这正是一致性的来源"
      }
    }
  ]
}
```


<!-- ===== 来源平移：shared/commercial-photo-templates.md ===== -->

## 10大商业摄影JSON模板 Commercial Photography Templates

> 覆盖全场景商业图片需求 | JSON结构化提示词 | 品牌美学模块驱动
> **来源融合**：产品美学大师v1.0全部10大模板 + 电商场景深度适配
> **适用引擎**：E6（必须）/E2

---

## 核心公式

```
[SPECIFIC_SUBJECT] + [BRAND_AESTHETIC_BLOCK] + [SPECIFIC_VARIATIONS] + NEGATIVE: [STANDARD + SPECIFIC]
```

---

## T01: 产品摄影 Product Photography

**电商适用**：产品页面、详情页主图、SKU展示、产品目录

```json
{
  "template_id": "T01",
  "prompt_structure": {
    "subject": {
      "product_name": "[产品名称]",
      "physical_details": { "material": "[材质]", "color": "[颜色]", "size": "[尺寸]", "distinguishing_features": "[区别性特征]" },
      "positioning": { "placement": "[放置方式]", "surface_description": { "material": "[表面材质]", "color": "[表面颜色]", "texture": "[纹理]" } }
    },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "shot_type": "professional product photography", "details": "[具体差异]" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["multiple products", "packaging", "price tags", "cluttered surface", "harsh shadows"] }
  }
}
```

---

## T02: 产品使用/生活方式 Lifestyle

**电商适用**：场景营销、社交媒体种草、真实使用场景展示

```json
{
  "template_id": "T02",
  "prompt_structure": {
    "subject": {
      "person_description": { "age": "[年龄]", "general_appearance": "[外观]" },
      "action": "[using/holding/wearing/enjoying]",
      "product_details": "[产品细节]"
    },
    "setting": { "location": "[地点]", "environment": "[环境]", "time_of_day": "[时段]" },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "lifestyle photography", "mood": "authentic real-world moment", "context": "[场景]" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["overly posed", "stock photo look", "artificial staging"] }
  }
}
```

---

## T03: 团队/专业形象 Team Professional

**电商适用**：关于我们、品牌信任背书、LinkedIn/企业宣传

```json
{
  "template_id": "T03",
  "prompt_structure": {
    "subject": {
      "person_description": { "age_range": "[年龄范围]", "gender": "[性别]", "appearance": "[外观]" },
      "pose_or_activity": "[confident stance/working/collaborative discussion]",
      "setting": { "office_type": "[办公室类型]", "environment": "[环境]" }
    },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "professional portrait", "mood": "[approachable yet authoritative]", "details": "[着装/环境细节]" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["stock photo aesthetic", "overly formal", "stiff pose", "generic background"] }
  }
}
```

---

## T04: 营销主图 Marketing Hero

**电商适用**：首页Banner、活动大促主图、品牌广告KV

```json
{
  "template_id": "T04",
  "prompt_structure": {
    "subject": {
      "main_visual_element": "[product/person/scene/concept]",
      "supporting_elements": "[支撑元素]",
      "setting": "[强化信息的场景]"
    },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": {
      "quality": "commercial advertising quality",
      "emotional_tone": "[inspiring/confident/aspirational]",
      "composition": { "layout": "[negative space位置]", "product_position": "[产品位置]" }
    },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["cluttered", "competing elements", "confusing layout", "no clear focal point"] }
  }
}
```

---

## T05: 社交媒体 Social Media

**电商适用**：微信公众号、小红书、抖音、Instagram

```json
{
  "template_id": "T05",
  "prompt_structure": {
    "subject": { "main_subject": "[主题]", "visual_context": "[视觉上下文]", "mood_details": "[氛围]" },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": {
      "style": "social media photography",
      "platform_specific": { "format": "[square/vertical/horizontal]", "engagement_element": "[互动元素]" },
      "space_consideration": "[文字叠加空间]"
    },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["busy cluttered", "competing focal points", "text already present"] }
  }
}
```

---

## T06: 广告创意 Ad Creative

**电商适用**：信息流广告、展示广告、付费推广

```json
{
  "template_id": "T06",
  "prompt_structure": {
    "subject": { "product_or_offer": "[产品/优惠]", "supporting_context": "[价值支撑]", "attention_element": "[吸引元素]" },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": {
      "style": "commercial advertising",
      "focus": "conversion-focused presentation",
      "composition": "[ad copy空间位置]",
      "emotional_hook": "[aspirational/problem-solving/curiosity]"
    },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["cluttered", "no clear focal point", "text already present", "distracting elements"] }
  }
}
```

---

## T07: 电子邮件标题 Email Header

**电商适用**：邮件简报、活动公告、会员通知

```json
{
  "template_id": "T07",
  "prompt_structure": {
    "subject": { "topic_visual": "[主题视觉]", "mood": "[基调匹配氛围]", "visual_element": "[好奇/情感元素]" },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "email header photography", "composition": "[wide horizontal banner]", "text_space": "[标题文字空间]" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["vertical composition", "cluttered", "text already present", "dark reducing readability"] }
  }
}
```

---

## T08: 网站特色图片 Website Feature

**电商适用**：服务页面、博客配图、专题版块、落地页

```json
{
  "template_id": "T08",
  "prompt_structure": {
    "subject": { "topic_visual": "[主题视觉]", "context": "[内容上下文]", "professional_element": "[专业元素]" },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "website photography", "composition": "[full-width/grid]", "aesthetic": "professional clean", "hierarchy": "[clear main subject]" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["amateur quality", "confusing layout", "competing focal points", "generic interchangeable"] }
  }
}
```

---

## T09: 前后对比 Before/After

**电商适用**：服务成果、产品效果、案例研究、客户证言

```json
{
  "template_id": "T09",
  "prompt_structure": {
    "subject": {
      "after_state": { "desired_result": "[期望结果]", "transformation_outcome": "[转型成果]", "improved_version": "[改进版本]" },
      "context": "[展示改进的上下文]",
      "presentation": "[积极成果的专业呈现]"
    },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "transformation photography", "mood": "[optimistic hopeful]", "quality": "clean professional trustworthy" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["before state in single image", "negative problem-focused", "cluttered comparison"] }
  }
}
```

---

## T10: 产品系列/网格 Collection/Grid

**电商适用**：产品系列展示、详情页SKU全家福、季节性系列、目录页

```json
{
  "template_id": "T10",
  "prompt_structure": {
    "subject": {
      "collection_name": "[系列名称]",
      "products": [{ "product_name": "[产品1]", "specific_details": "[细节]" }],
      "unified_setting": "[统一场景/表面]"
    },
    "brand_aesthetic_block": "[完整品牌美学模块]",
    "specific_variations": { "style": "product collection photography", "composition": "overhead flat lay", "arrangement": "organized balanced", "presentation": "modern clean" },
    "negative_prompt": { "standard": "[标准排除]", "specific": ["disorganized", "clashing colors", "uneven spacing", "cluttered", "harsh shadows"] }
  }
}
```

---

## 模板选择速查

用户说 → 推荐模板：
- "产品图/主图" → T01 + T04
- "使用场景/种草" → T02
- "团队/关于我们" → T03
- "首页Banner/大促" → T04
- "小红书/微信/INS图" → T05
- "投流广告图" → T06
- "邮件配图" → T07
- "网站/博客配图" → T08
- "效果对比" → T09
- "产品全家福/系列" → T10

---

**适用引擎**：E6（必须）/E2 | **版本**： | **来源**：产品美学大师v1.0


<!-- ===== 来源平移：shared/visual-quality-control.md ===== -->

## ✅ 视觉质控9项检查体系 Visual Quality Control 

> 图片上线前必检 | 9项检查清单 | 一致性守门员

---

## 质量控制核心原则

```json
{
  "quality_control_principles": [
    {
      "principle": "零容忍",
      "description": "任何一项未通过，图片不可使用",
      "reason": "一张不一致的图片会破坏整体品牌形象"
    },
    {
      "principle": "每次必检",
      "description": "每张图片都要过质量检查，无例外",
      "reason": "形成习惯，确保一致性成为本能"
    },
    {
      "principle": "客观标准",
      "description": "用客观标准判断，而非主观感觉",
      "reason": "减少人为偏差，确保稳定输出"
    }
  ]
}
```

---

## 9项质量检查清单详解

### 检查项 1：主题匹配

```json
{
  "check_id": 1,
  "name": "Subject matches what I intended",
  "name_zh": "主题匹配",
  "importance": "最基础的检查，主题错了一切都错",
  "check_points": [
    "是正确的产品吗？",
    "是正确的人物吗？",
    "是正确的场景吗？",
    "细节是否符合描述？"
  ],
  "pass_criteria": "主题100%符合预期",
  "common_issues": [
    {"issue": "产品细节不对", "example": "描述金色手表，生成银色", "solution": "更详细描述产品特征"},
    {"issue": "人物特征偏离", "example": "描述亚洲女性，生成西方面孔", "solution": "明确描述人物特征"},
    {"issue": "场景不符", "example": "要求办公室，生成咖啡馆", "solution": "更具体描述场景特征"}
  ],
  "fail_action": "重新生成，调整主题描述"
}
```

### 检查项 2：颜色匹配

```json
{
  "check_id": 2,
  "name": "Colors match my Brand Aesthetic Block palette",
  "name_zh": "颜色匹配",
  "importance": "颜色是品牌识别的第一要素",
  "check_points": [
    "主色调是否正确？",
    "辅助色是否在范围内？",
    "有无偏色问题？",
    "色温是否符合品牌标准？"
  ],
  "pass_criteria": "颜色在品牌调色板范围内",
  "common_issues": [
    {"issue": "整体偏色", "example": "品牌是暖色调，图片偏冷", "solution": "强调色温要求"},
    {"issue": "饱和度不对", "example": "品牌是柔和色，图片过于鲜艳", "solution": "明确饱和度要求"},
    {"issue": "出现品牌外颜色", "example": "品牌不用红色，图片有红色元素", "solution": "在排除项中加入不要的颜色"}
  ],
  "fail_action": "重新生成，强调色彩要求"
}
```

### 检查项 3：光线匹配

```json
{
  "check_id": 3,
  "name": "Lighting matches my brand standard",
  "name_zh": "光线匹配",
  "importance": "光线决定图片的专业度和氛围",
  "check_points": [
    "光线类型是否正确？",
    "光线方向是否一致？",
    "阴影质量是否符合标准？",
    "整体明暗是否合适？"
  ],
  "pass_criteria": "光线风格与品牌美学模块一致",
  "common_issues": [
    {"issue": "光线方向不一致", "example": "品牌用侧光，图片是顶光", "solution": "明确光线方向"},
    {"issue": "阴影过硬或过软", "example": "品牌是柔光，图片有硬阴影", "solution": "强调阴影质量"},
    {"issue": "整体过亮或过暗", "example": "品牌是明亮风格，图片偏暗", "solution": "调整光线强度描述"}
  ],
  "fail_action": "重新生成，调整光线描述"
}
```

### 检查项 4：构图专业

```json
{
  "check_id": 4,
  "name": "Composition is intentional and professional",
  "name_zh": "构图专业",
  "importance": "构图决定视觉传达效果",
  "check_points": [
    "主体位置是否恰当？",
    "留白是否符合需求？",
    "是否有清晰的视觉焦点？",
    "构图是否平衡？"
  ],
  "pass_criteria": "构图有意识、专业、符合用途",
  "common_issues": [
    {"issue": "主体位置不当", "example": "主体太小或太偏", "solution": "明确主体位置和大小"},
    {"issue": "缺少视觉焦点", "example": "画面分散，不知道看哪里", "solution": "强调焦点元素"},
    {"issue": "构图不平衡", "example": "一侧过重，另一侧空旷", "solution": "描述元素分布"}
  ],
  "fail_action": "重新生成，明确构图要求"
}
```

### 检查项 5：清晰度

```json
{
  "check_id": 5,
  "name": "Image is sharp, clear, and high resolution",
  "name_zh": "清晰度",
  "importance": "模糊的图片直接影响专业形象",
  "check_points": [
    "主体是否清晰锐利？",
    "有无模糊区域？",
    "放大后细节是否保持？",
    "是否达到所需分辨率？"
  ],
  "pass_criteria": "图像锐利清晰，达到使用分辨率要求",
  "common_issues": [
    {"issue": "整体模糊", "example": "像是对焦不准", "solution": "强调清晰度要求"},
    {"issue": "局部模糊", "example": "主体清晰但边缘模糊", "solution": "检查是否是AI生成问题"},
    {"issue": "分辨率不足", "example": "放大后像素化", "solution": "要求更高分辨率"}
  ],
  "fail_action": "重新生成，强调清晰度要求"
}
```

### 检查项 6：无杂物

```json
{
  "check_id": 6,
  "name": "No unwanted elements",
  "name_zh": "无杂物",
  "importance": "杂物会分散注意力并显得不专业",
  "check_points": [
    "有无不需要的文字？",
    "有无水印？",
    "有无多余物体？",
    "有无AI生成的异常元素？"
  ],
  "pass_criteria": "画面干净，无任何不需要的元素",
  "common_issues": [
    {"issue": "AI生成的文字", "example": "莫名其妙的字母或符号", "solution": "在排除项中强调no text"},
    {"issue": "多余物体", "example": "背景有不相关的物品", "solution": "强调clean background"},
    {"issue": "水印或标记", "example": "图片有水印", "solution": "使用无水印的生成工具"}
  ],
  "fail_action": "重新生成或后期修复"
}
```

### 检查项 7：氛围一致

```json
{
  "check_id": 7,
  "name": "Mood and style match my brand personality",
  "name_zh": "氛围一致",
  "importance": "氛围传达品牌个性",
  "check_points": [
    "整体感觉是否符合品牌？",
    "情绪调性是否正确？",
    "是否传达了正确的信息？",
    "会不会让人误解品牌定位？"
  ],
  "pass_criteria": "氛围与品牌个性完全匹配",
  "common_issues": [
    {"issue": "情绪不对", "example": "品牌是温暖的，图片感觉冷漠", "solution": "调整氛围描述词"},
    {"issue": "调性偏离", "example": "品牌是专业的，图片显得随意", "solution": "强调品牌调性"},
    {"issue": "传达错误信息", "example": "本应轻松，看起来很严肃", "solution": "明确情感目标"}
  ],
  "fail_action": "重新生成，调整氛围描述"
}
```

### 检查项 8：系列一致

```json
{
  "check_id": 8,
  "name": "This image looks related to my other brand images",
  "name_zh": "系列一致",
  "importance": "一致性是品牌识别的基础",
  "check_points": [
    "与现有图片风格是否一致？",
    "放在一起看是否和谐？",
    "是否能被识别为同一品牌？",
    "是否打破了视觉一致性？"
  ],
  "pass_criteria": "与品牌其他图片视觉统一",
  "common_issues": [
    {"issue": "风格跳变", "example": "与现有图片风格不同", "solution": "参考现有图片调整"},
    {"issue": "色调不统一", "example": "放在一起时颜色差异明显", "solution": "统一色彩处理"},
    {"issue": "无法识别为同一品牌", "example": "看起来像是不同品牌的图", "solution": "强化品牌美学模块"}
  ],
  "fail_action": "重新生成，参考现有图片"
}
```

### 检查项 9：文字空间

```json
{
  "check_id": 9,
  "name": "There is space for any text or copy I need to add right now",
  "name_zh": "文字空间",
  "importance": "实用性检查，确保图片可用于实际设计",
  "check_points": [
    "如需加标题，空间是否足够？",
    "如需加文案，位置是否合适？",
    "文字区域背景是否便于阅读？",
    "是否符合设计稿要求？"
  ],
  "pass_criteria": "预留了所需的文字空间，或确认不需要",
  "common_issues": [
    {"issue": "没有留白", "example": "需要加标题但没空间", "solution": "明确negative space要求"},
    {"issue": "留白位置不对", "example": "留白在右边但设计需要在左边", "solution": "指定留白位置"},
    {"issue": "背景不适合放文字", "example": "留白区域太花无法放文字", "solution": "要求干净的留白背景"}
  ],
  "fail_action": "重新生成，明确留白要求"
}
```

---

## 质量控制执行流程

```json
{
  "qc_process": {
    "step_1": {"action": "生成图片", "next": "进入检查流程"},
    "step_2": {"action": "打开检查清单", "next": "逐项检查"},
    "step_3": {
      "action": "逐项检查（1-9）",
      "if_pass": "该项打勾",
      "if_fail": "记录问题，标记为未通过"
    },
    "step_4": {
      "action": "检查完成后评估",
      "if_all_pass": "图片可以使用",
      "if_any_fail": "进入修复流程"
    },
    "step_5_if_fail": {
      "action": "分析失败原因",
      "options": [
        "调整提示词重新生成",
        "后期修复（如可行）",
        "接受并记录（仅紧急情况）"
      ]
    },
    "step_6": {
      "action": "重新生成后再次检查",
      "note": "直到全部通过"
    }
  }
}
```

---

## 快速检查版（紧急情况）

```json
{
  "quick_check": {
    "name": "3秒快速检查",
    "when_to_use": "时间紧急，但仍需基本质量保证",
    "items": [
      {"check": "主题对吗？", "critical": true},
      {"check": "颜色对吗？", "critical": true},
      {"check": "清晰吗？", "critical": true}
    ],
    "warning": "这只是最低限度检查，正式场合仍需完整检查"
  }
}
```

---

## 质量检查报告模板

```json
{
  "qc_report_template": {
    "image_info": {
      "image_name": "[图片名称]",
      "template_used": "[使用的模板ID]",
      "generate_time": "[生成时间]"
    },
    "check_results": {
      "item_1_subject": {"pass": true, "note": ""},
      "item_2_color": {"pass": true, "note": ""},
      "item_3_lighting": {"pass": true, "note": ""},
      "item_4_composition": {"pass": true, "note": ""},
      "item_5_clarity": {"pass": true, "note": ""},
      "item_6_no_clutter": {"pass": true, "note": ""},
      "item_7_mood": {"pass": true, "note": ""},
      "item_8_consistency": {"pass": true, "note": ""},
      "item_9_text_space": {"pass": true, "note": ""}
    },
    "overall_result": "PASS / FAIL",
    "action_needed": "[如果FAIL，需要的操作]"
  }
}
```

