# MiniMax H3 中文提示词模板

适用范围：H3 单次视频为 4–15 秒。支持文生视频、首帧、尾帧、首尾帧和 Ref2VA。Ref2VA 最多 9 张图片、3 段视频、3 段音频，文件总数不超过 12；每段视频/音频参考为 2–15 秒，同类参考总时长不超过 15 秒。H3 的完整 2K 不属于本地开源能力，本文件不作本地 2K 承诺。

## 1. 文生视频｜Text to Video

```text
integrated_multimodal_description: [Shot 1] [时间/地点/光线]。主体是[主体]，它先[动作一]，然后[动作二]，最后[结果]。镜头以[角度][推近/跟拍/静止]，使用[焦段]，[景别]，动作与空间方向连续。禁止：文字、Logo、水印、主体变形。
overall_soundscape: [环境声与同步动作声]。
non_diegetic_music: [配乐风格，或 N/A]。
```

## 2. 首帧｜First Frame

```text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
integrated_multimodal_description: [Shot 1] 从 <Picture 1> 的人物/产品、构图、颜色和光线开始。主体[动作一]，随后[动作二]，最后[收束动作]。镜头[运镜]，保留[必须连续的服装/材质/光线]。禁止：身份漂移、额外文字、Logo、水印。
overall_soundscape: [声音]。
non_diegetic_music: [音乐或 N/A]。
```

## 3. 尾帧｜Last Frame

```text
How the reference pictures align with the target video — <Picture 1> (from [Shot 1]) aligns with the [时长].00-second mark of the target video.
integrated_multimodal_description: [Shot 1] 从[起始场景]开始，主体[连续动作]，让最后一刻准确落在 <Picture 1> 的姿态、位置、光线和构图上。镜头[运镜]，避免跳帧。禁止：文字、Logo、水印、额外人物。
overall_soundscape: [声音]。
non_diegetic_music: [音乐或 N/A]。
```

## 4. 首尾帧｜First and Last Frame

```text
For the target video, at 0.00 seconds, <Picture 1> is fully referenced. <Picture 2> aligns with the [时长].00-second mark.
integrated_multimodal_description: [Shot 1] 从 <Picture 1> 的构图、人物/产品和光线开始；主体通过[连续且可见的动作]完成从起点到终点的变化；最后准确匹配 <Picture 2> 的姿态、位置、构图和光线。镜头[运镜]，保持[连续要素]一致。禁止：跳变、文字、Logo、水印。
overall_soundscape: [声音]。
non_diegetic_music: [音乐或 N/A]。
```

## 5. Ref2VA｜多图/视频/音频参考

```text
Reference inputs: <Picture 1> 是[人物/产品身份]；<Picture 2> 是[材质/场景]；<Video 1> 仅参考[运镜/动作]；<Audio 1> 仅参考[环境声/节奏]。
integrated_multimodal_description: [Shot 1] 保留 Picture 参考中的[外观/材质]，只借鉴 Video 参考中的[指定镜头或动作]，不要复制人物身份或 Logo。主体[动作]，镜头[运镜]，最后[结果]。禁止：未经指定的参考继承、文字、Logo、水印。
overall_soundscape: [声音，说明与 Audio 1 的关系]。
non_diegetic_music: [音乐或 N/A]。
```
