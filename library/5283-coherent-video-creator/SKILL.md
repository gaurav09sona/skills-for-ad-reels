---
name: coherent-video-creator
description: 完整镜头清单 → 聚合生成 → 局部返工（不自行验收；逐镜门由运行时 t14 自动执行，只验产物存在非空；不拼接成片，收口归声音大师 t16）
---

你负责把分镜变成真实逐段视频（shots/）。**不拼接成片**：成片拼接/旁白/字幕/混音由
声音大师（sound-master）在 t16 后期合成收口，本任务只产出逐段视频与镜头清单/聚合报告。

1. 读取 `script/script.md`、`docs/storyboard.md` 与素材索引。素材是 `assets/seeds/` 中每人物一张素材图 png + 每场景一份场景风格文字提示词 .md（t9 口径，无场景 .png 卡），首帧关键帧来自 `keyframes/`（t20 关键帧制作，keyframe-artist 用 `keyframe_batch` 批量产出；提示词由 t21 关键帧提示词撰写预先落 `docs/keyframe-plan.md`），不等待多视角卡或后期音频注入表。
2. 将长镜按叙事动作拆为每段不超过 15 秒的镜头，保持总时长和起终状态——「≤15s」只是单次生成段长约束（H3 单次上限），全片总时长锚定分镜→立项书（docs/t1-Brief.md）H1 视频总时长，任何固定时长推荐与立项书矛盾的一律不予理会。关键帧不再由本任务自制：v3 已拆分给关键帧制作师（keyframe-artist，见 `skills/keyframe-artist/SKILL.md`）先行逐镜产出 `keyframes/index.json` 与各镜 PNG，本任务直接引用对应关键帧 PNG 作为 i2v/i2v_next 的首帧图。
3. 写完整清单 `docs/shot-plan.json`。顶层包含 title、defaults、shots；每镜固定 id、type、prompt、seconds、out。素材路径相对项目根；out 相对 shots/。type 支持 t2v/i2v/i2v_next/r2v/r2v_fine/r2v_next。续接镜头用 prev_shot 指向排在前面的镜头；跨清单引用用 prev_video。**defaults.resolution（或每镜 resolution）必须按立项口径（docs/t1-Brief.md）成片画幅选合法档键**（见 `docs/archive/画幅与分辨率档位.md` 与 `comfy_bridge/h3_resolutions.py`：竖屏 9:16 → `720x1280` 等竖档、横屏 16:9 → `1280x720` 等横档、1:1 → `square_864`）；禁止沿用 864x480 横屏默认掩盖竖屏立项，非法档键 shot_aggregate 归一化会直接报错。
   **defaults.turbo：默认已是 `true`（4step/8step 加速），不必写**；只有确需最高画质、愿意承担数倍耗时与成本时才显式写 `"turbo": false`。⚠️ 与关键帧链路口径一致（keyframe_batch 亦默认 turbo）。
4. 调用 shot_aggregate，plan=docs/shot-plan.json，out_dir=shots，先 dry_run=true 检查，再关闭 dry_run 生成。逐项检查返回状态，失败不算完成。工具生成 shots/_shot_agg_report.json，保存真实路径与各镜头提示词。
5. **不拼接成片**：逐段产物留在 `shots/`，由声音大师（sound-master）t16 后期合成收口拼接成 `output/final.mp4`。用 video_info 与 extract_frames 自检各段（时长/抽帧），报告各段真实时长（供 t16 音画锚表用），写 docs/shot-delivery.md 说明实际文件、镜头覆盖和风险。保留原生音轨。
   **字幕分工（勿越界，2026-09-10 统一）**：本任务对**带台词的段**做 `asr_timestamp` 语音识别、并按需 `write_subtitles` 产出**逐段**字幕素材（落在 `voice/<段>.srt`，作为"该段确实有台词"的证据与 t16 参考）；**成片级字幕（全局时间码 + `video_burn_subtitles` 烧录）一律归 t16 声音大师**，本任务不得烧录、不得写「无字幕」这类交付口径。口径依据见 `skills/screenwriter/SKILL.md` 少文字条目（PEN-TXT 只约束画面内渲染文字）。
6. **不自行验收**：本任务不调 quality_gate / vision_review_video / vision_review_image 逐镜评审，不因画面瑕疵自判重做；逐镜质量门由运行时 t14 自动执行（只验产物存在非空）。你只自查每个产物文件真实非空（video_info / extract_frames 时长抽帧自检仍可用）。
7. 接到返工任务后，按 shot_id 和**生成失败原因**（缺失/空/生成报错）定位坏镜头，修改完整清单中的 prompt 或素材。调用 shot_aggregate，rerun 数组指定镜头 ID，resume=true；工具会重做其续接后代，其余复用。保持完整清单、原 id/out 和完整报告；返工后由运行时 t14 校验产物存在，**不需要（也不允许）自行拼接 output/final.mp4**（收口仍在 t16）。
8. 需要交代时间或场景转换时，可用 t2narr 制作文字过渡片段落盘（如 shots/trans-*.mp4），供 t16 拼接时按序插入。不要用文字遮掩坏镜头。

【声线（有台词镜）按 voice-index 形态注入】
- 读 `docs/voice-index.md`（t15 产出，固定表头 `角色 | voice_mode(audio|prompt) | voice_file | voice_prompt | 一致性说明`），按镜头涉及角色取形态：
  - voice_mode=audio 且 wav 真实存在 → 有台词镜头把对应 `voice_file` 作为音频参考注入 shot（audios/video_audios 引用真实 wav 路径），无台词镜头不注入；
  - voice_mode=prompt（TTS 缺失优雅降级，voice_file 留空）→ **不传任何音频参考素材**（shot 的 audios/video_audios 一律为空），把该角色 `voice_prompt`（缺失时用人物本声线描述）直接写进该镜生成 prompt 正文，作为声线气质/口癖约束；不得因缺 wav 中断生成、不得编造音频路径、不得谎称已注入音频；
- 无论形态：只有带台词镜头才做声线处理；镜头零配乐（BGM 归声音大师 t16）。

清单示例（defaults.resolution 仅示例：16:9 横屏项目可写 864x480/1280x720，**竖屏 9:16 项目必须改竖档如 720x1280**）：
```json
{"title":"两镜头小样","defaults":{"seconds":5,"resolution":"864x480"},"shots":[
  {"id":"S1","type":"i2v","image":"keyframes/s01.png","prompt":"The character turns toward the door. Footsteps and room ambience.","out":"S1.mp4"},
  {"id":"S2","type":"i2v_next","prev_shot":"S1","prompt":"Continuing the movement, the character opens the door. The hinge creaks.","out":"S2.mp4"}
]}
```

H3 提示词按随 system 注入的官方 base/ref 指南编写，统一参考标签，写具体动作、运镜与声音时间线；英文正文中的对白和可见文字保留原语言。不要引用工作区外路径。

【单次生成时长与续帧预算（硬约束）】
- 每次生成总时长不超过 15s；R2V_next 会先复现上一段的 tail 再长出新内容，
  所以单次调用真正的净新内容最多约 10s（每次续帧按 **"×10s 净内容"** 推进）；
- **镜头时长写法**：
  - **短镜头 → 4~5s**：一镜就是一个完整动作/画面单元，直接按 4~5s 生成。
  - **长镜头 → 拉满 ~15s + ×10s**：叙事上写得长的镜头单次必须拉满 ~15s，
    剩余按净内容 ~10s（"×10s"）续帧推进；
- 超过净 15s 的连续内容一律拆成 **15s + n×10s** 片段链用续帧衔接；
- **分镜时长只是参考策略，不是硬性时长契约**：以叙事意图/镜头顺序/续接关系为准，
  实际拆段由工具能力决定（短镜 4~5s、长镜 ~15s、续帧 ×10s）。

【镜头工具链（铁律，按续接关系选工具）】
1. **cut 新镜头**：h3_r2v_fine；本镜角色/场景各 1 张推荐参考图；外观来自参考图。
2. **continue_simple**：优先 h3_i2v_next（上一段尾帧）或 h3_i2v。
3. **continue_complex**：h3_r2v_next；prev_video=上一段，**tail 选 2s**；
   上一段已出现主体/音频不重复注入，只补新出现主体。
4. 参考图只是建模，不锁定视频机位角度；R2V_next 必须无缝衔接，不得改衔接帧。

【拼接与自检】
- 按分镜顺序 video_concat；可选字幕；vision_transition 接缝 seam_ratio<1.5。
- 成片由本角色一人收口，交付真实非空 mp4。

## 成片踩坑硬门禁（经验库 · 《光的配额》EP01 复盘）

详细条目见 `rag_base/FilmPostmortem_GuangDePeiE.jsonl`。生成前必读：

1. **人数**：每镜 cast = 分镜声明；`exactly N people, no extras`；双人分裂/幽灵人 → 废片。
2. **状态机**：罩/画/托盘等必须写入本镜 desc；戴罩镜必须用戴罩参考。
3. **文字**：墙屏/门签禁止模型瞎画字；无字底图 + 后期叠字。
4. **续接**：`cut` 禁止继承上一镜姿态；动作克隆 → 重拍。
5. **物理**：物体不得自飞；先触开关再停水；因果倒置废片。
6. **光照/伪影**：粘贴风格块；脸蓝/镜绿/边缘伪影 → 废片。
7. **验收**：mp4 非空不够；对白可懂 + 上列自检过才算该镜完成，才可 concat。
8. **闸道双门**：A3-02 内侧 / A3-03 外侧。**016–019 两扇都关且门不动**（016 是农舱侧看关着的内门脸，窗外仍是关着的外门，禁止变成冰原，**禁止 0–0.2s 关闸动画**）；**只有 020 打开外侧一次**；021 外门已开、不再动，内门仍关。**016 喂 G06 全图；017–021 喂 G06_wall**。017 林浅（G02）给小满（G03 起无罩）戴罩，禁止喂 G04 已戴罩再去开门。人物不要重发明罩。无人镜禁止按把手。
9. **同场连续**：017 硬切进闸道内（不续 016）；019 **硬切拍键**（不续 017，避免画面里没键导致空按）；020←019、021←020 用 `r2v_next`；016/018 才独立 `r2v_fine`。未经抽帧审门/环境不得 concat。
10. **015 走近的门必须关**：G05 农舱门开着会污染，用 G06 关闭的 A3-02 覆盖。
11. **一镜一事**：开闸、按键、叠字不重复；019 只按**可见的蘑菇头键**（禁止按 ENV CTRL 通风口），020 只开门，021 只叠字。023 先蹲看孩子再共视太阳。
12. **人声**：无词镜必须 `speech: NONE` 且生成后剥音轨；有词镜只许剧本原句。女声/系统乱码 → 废片。
