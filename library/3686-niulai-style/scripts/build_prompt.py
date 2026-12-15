#!/usr/bin/env python3
"""
Build prompts for the NiuLai (牛来) style skill.

Supports two styles:
  - poster   : Chinese ink-wash poster style (official promotional look)
  - animation: Crude low-poly 3D style of the actual film

Supports two media types:
  - image : static image
  - video : video clip (adds motion/camera keywords for animation style)

Example:
  python scripts/build_prompt.py \
      --style animation --media image --scene grassland \
      --subject "小牛牛来站在草原上望着远方"

Output is JSON written to stdout:
  {
    "style": "animation",
    "media": "image",
    "subject": "...",
    "positive_zh": "...",
    "positive_en": "...",
    "negative_zh": "...",
    "negative_en": "...",
    "recommended_image_size": "1024x1024 | 1024x1536 | 1536x1024",
    "recommended_video_resolution": "720P | 1080P"
  }
"""

import argparse
import json
import sys


POSTER_STYLE = {
    "fixed_zh": (
        "国风水墨动画海报，写意山水，淡墨晕染，留白，意境悠远，东方美学，"
        "上美影厂水墨动画质感，温润治愈，软萌可爱的小黄牛主角，圆润身形，"
        "大眼睛，温和表情，蜿蜒山河，层叠远山，云雾缭绕，晨雾，柔和低饱和配色，"
        "宣纸纹理，毛笔笔触，画面下方小主角，大面积留白，雅致构图，电影海报级构图"
    ),
    "fixed_en": (
        "Chinese ink-wash animated film poster, oriental freehand landscape, "
        "ink wash splashing, misty mountains, winding rivers, ethereal ancient "
        "atmosphere, soft muted warm colors, negative space, adorable chubby "
        "little yellow calf with big gentle eyes, rounded form, warm and healing "
        "mood, rice-paper texture, brushstroke texture, layered distant mountains, "
        "morning fog, elegant poster composition, Studio Ghibli-like serenity "
        "mixed with Chinese painting aesthetics"
    ),
    "negative_zh": (
        "低精度3D，低多边形建模，粗糙贴图，破面，穿模，卡通渲染，皮克斯，迪士尼，"
        "赛璐璐，写实照片，高饱和刺眼配色，硬阴影，3D渲染感，塑料质感，电影级光效，"
        "粒子特效，现代都市，霓虹灯"
    ),
    "negative_en": (
        "low-poly 3D, crude modeling, broken mesh, clipping, flat lighting, "
        "3D rendered look, plastic material, Pixar, Disney, anime cel-shading, "
        "photorealistic, oversaturated garish colors, hard shadows, cinematic VFX, "
        "neon lights"
    ),
}


ANIMATION_STYLE = {
    "fixed_zh": (
        "极其粗糙的业余3D渲染，角色是兽头人身的直立人形，躯干呈板砖方块状、"
        "像廉价毛绒公仔或纸扎玩偶，像山顶洞人一样僵硬站立，四肢短粗，"
        "兽头上生硬贴着人脸般的五官（人眼人鼻人嘴），像戴了张人皮面具，"
        "表情呆滞空洞，模型表面布满环形山般的坑洼凹洞，破面穿孔露出空洞，"
        "部件错位互相穿模，贴图模糊低分辨率、颜色糊成一片色块，"
        "厚重哑光塑料质感，完全平光无影、光影渲染几乎为零，高饱和刺眼配色，"
        "空旷平地布景极简，构图松散随意，千禧年代Flash动画或2000年代初"
        "游戏引擎测试画面质感，画面模糊低清像影院手机屏摄，国产低成本3D动画，"
        "廉价刺眼，荒诞怪诞，细看有点恐怖"
    ),
    "fixed_en": (
        "extremely crude amateur 3D render, upright bipedal animal-headed humanoid "
        "characters with blocky brick-shaped bodies like cheap plush toys or "
        "papier-mache effigy figures, standing stiffly like cavemen, short stubby "
        "limbs, realistic human facial features (human eyes, nose, mouth) eerily "
        "pasted onto animal heads like a human-skin mask, blank hollow expressions, "
        "model surface covered in crater-like pits and bumps, broken mesh with "
        "literal holes punched through, parts misaligned and interpenetrating each "
        "other (clipping), blurry low-res textures with colors smeared into flat "
        "blocks, heavy matte plastic look, completely flat unlit shading with "
        "near-zero lighting and no shadows, garish oversaturated colors, empty flat "
        "ground with bare minimal stage-set scenery, loose careless composition, "
        "millennium-era Flash animation or early-2000s game engine test footage "
        "quality, blurry low-definition like a phone photo of a cinema screen, "
        "low-budget Chinese 3D cartoon, cheap and jarring, absurd uncanny, "
        "slightly creepy on closer look"
    ),
    "negative_zh": (
        "精致渲染，电影级画质，8K超高清，细节丰富，皮克斯风格，迪士尼风格，"
        "疯狂动物城风格，日本动画风格，国风水墨，水墨海报风，写实照片感，PBR材质，"
        "毛发细节，柔光，体积光，电影布光，辉光光晕，景深，暗角，高级灰色调，"
        "专业三维渲染，商业大片质感，主角造型精美可爱，专业低多边形艺术，"
        "风格化卡通，干净拓扑，光滑完整无瑕疵的模型表面，讨喜的角色设计，"
        "柔和渐变天空，精心构图，四足动物，兽鼻兽嘴，卡通大眼，手工精致感"
    ),
    "negative_en": (
        "polished render, cinematic quality, 8K, ultra-detailed, Pixar style, "
        "Disney style, Zootopia style, anime style, Chinese ink-wash painting, "
        "photorealistic, PBR materials, fur detail, soft lighting, volumetric "
        "lighting, cinematic lighting, bloom, glow, depth of field, vignette, "
        "professional 3D rendering, blockbuster AAA quality, refined cute character "
        "design, professional low-poly art, stylized cartoon, clean topology, "
        "smooth flawless seamless model surface, appealing character design, "
        "soft gradient sky, careful composition, quadruped animals, animal snout, "
        "big cartoon eyes, artisanal craftsmanship"
    ),
}


ANIMATION_SCENES = {
    "grassland": {
        "zh": (
            "空旷纯绿大平地，一群直立行走的牛形人闲逛，远处零星相同团子树，"
            "纯色蓝天，舞台布景感"
        ),
        "en": (
            "empty flat green plain, a herd of upright bipedal bovine humanoids idly "
            "wandering, a few identical blob trees in the distance, solid-color blue "
            "sky, stage-set feel"
        ),
    },
    "forest": {
        "zh": (
            "昏暗粗糙低模森林，深色圆柱树干加团状树冠，两只毛绒质感方块身体的"
            "公牛人形站立对话"
        ),
        "en": (
            "dim crude low-poly forest, dark cylinder trunks with blob canopies, "
            "two plush-textured block-bodied bull humanoids standing and talking"
        ),
    },
    "crisis": {
        "zh": (
            "夜蓝纯色背景，三只一模一样的哈士奇样克隆狼，相同个体迁徙狂奔，"
            "纯白雪原，无戏剧光影"
        ),
        "en": (
            "night-blue solid backdrop, three identical husky-like clone wolves, "
            "identical stampeding herd, flat-white snowfield, no dramatic lighting"
        ),
    },
    "surreal": {
        "zh": (
            "低模超现实场景，飞天神牛反重力跃过河，全屏惊悚巨眼特写，疾驰火车，"
            "两个硕大方块怪物，荒诞梦境"
        ),
        "en": (
            "surreal low-poly scene, flying calf leaping over a river in defiance of "
            "gravity, horror giant-eye extreme close-up filling the screen, rushing "
            "train, two giant cube monsters, absurd dreamlike imagery"
        ),
    },
    "desert": {
        "zh": "土黄荒漠，白绳状成条垂落的雨丝，面片状风雪，小鸟长途飞行长镜头",
        "en": (
            "ochre desert, rope-like white rain streaks hanging in rows, flat snow "
            "planes, small bird long-flight shot"
        ),
    },
}


VIDEO_MOTION_ZH = (
    "，动作卡顿像低帧率逐帧播放，PPT翻页式运动感，滑步，循环奔跑动画，"
    "无惯性无重量感，僵硬机械转身，角色站立说话嘴部微动口型不同步，"
    "固定机位或缓慢推拉，镜头绕物体旋转一周，硬切转场，偶发穿模，"
    "画面质朴认真不带炫技"
)

VIDEO_MOTION_EN = (
    ", jerky stop-motion-like low-framerate movement, PowerPoint slideshow feel, "
    "feet sliding, looping run cycle, no inertia no weight, rigid robotic turning, "
    "characters standing stiffly talking with mismatched lip-sync, static camera or "
    "slow dolly, camera orbiting an object once, hard cuts, occasional clipping "
    "through objects, earnest unpolished presentation"
)


def build_prompt(style: str, media: str, subject: str, scene: str = None) -> dict:
    """Assemble positive and negative prompts for the chosen style and media."""
    if style == "poster":
        positive_zh = f"{POSTER_STYLE['fixed_zh']}，{subject}"
        positive_en = f"{POSTER_STYLE['fixed_en']}, {subject}"
        negative_zh = POSTER_STYLE["negative_zh"]
        negative_en = POSTER_STYLE["negative_en"]
        recommended_image_size = "1024x1536"  # vertical poster default
        recommended_video_resolution = "720P"
    else:
        scene = scene or "grassland"
        scene_data = ANIMATION_SCENES.get(scene, ANIMATION_SCENES["grassland"])
        motion_zh = VIDEO_MOTION_ZH if media == "video" else ""
        motion_en = VIDEO_MOTION_EN if media == "video" else ""
        positive_zh = (
            f"{ANIMATION_STYLE['fixed_zh']}，{scene_data['zh']}，{subject}{motion_zh}"
        )
        positive_en = (
            f"{ANIMATION_STYLE['fixed_en']}, {scene_data['en']}, {subject}{motion_en}"
        )
        negative_zh = ANIMATION_STYLE["negative_zh"]
        negative_en = ANIMATION_STYLE["negative_en"]
        recommended_image_size = "1024x1024"
        recommended_video_resolution = "720P"

    return {
        "style": style,
        "media": media,
        "subject": subject,
        "scene": scene if style == "animation" else None,
        "positive_zh": positive_zh.strip(),
        "positive_en": positive_en.strip(),
        "negative_zh": negative_zh.strip(),
        "negative_en": negative_en.strip(),
        "recommended_image_size": recommended_image_size,
        "recommended_video_resolution": recommended_video_resolution,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Build NiuLai-style generation prompts."
    )
    parser.add_argument(
        "--style",
        choices=["poster", "animation"],
        required=True,
        help="视觉风格：poster=水墨海报风，animation=动画正片粗糙3D风",
    )
    parser.add_argument(
        "--media",
        choices=["image", "video"],
        required=True,
        help="生成媒介：image=静态图片，video=视频片段",
    )
    parser.add_argument(
        "--subject",
        required=True,
        help="主体描述，例如：小牛牛来站在草原上望着远方",
    )
    parser.add_argument(
        "--scene",
        choices=["grassland", "forest", "crisis", "surreal", "desert"],
        default="grassland",
        help=(
            "动画风格场景分类（仅 animation 生效）：grassland草原日常，"
            "forest森林，crisis梦境危机，surreal奇幻超现实，desert荒漠天气"
        ),
    )
    args = parser.parse_args()

    if args.media == "video" and args.style == "poster":
        # Poster style can still be used for still frames, but warn.
        print(
            "Warning: poster style is designed for static images; "
            "animation style is recommended for video.",
            file=sys.stderr,
        )

    result = build_prompt(args.style, args.media, args.subject, args.scene)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
