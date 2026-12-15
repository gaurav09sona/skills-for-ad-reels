#!/bin/bash
# 提示词自动校验 + 修复
# 用法: bash validate_prompts.sh <script.json>

set -e

SCRIPT_FILE="${1:?需要 script.json 路径}"
ERRORS=0
FIXED=0

echo "=== 提示词校验 ==="
echo "文件: $SCRIPT_FILE"

TOTAL_SHOTS=$(jq '.shots | length' "$SCRIPT_FILE")
echo "镜头数: $TOTAL_SHOTS"
echo ""

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    PROMPT=$(jq -r ".shots[$i].video_prompt" "$SCRIPT_FILE")
    SCENE_TYPE=$(jq -r ".shots[$i].scene_type // \"ancient_palace\"" "$SCRIPT_FILE")
    AUDIO=$(jq -r ".shots[$i].audio_text" "$SCRIPT_FILE")
    IS_ANCIENT=false
    if [ "$SCENE_TYPE" = "ancient_palace" ] || [ "$SCENE_TYPE" = "ancient_temple" ]; then
        IS_ANCIENT=true
    fi
    ISSUES=()
    FIXED_THIS=false

    # 检查1: 古代场景必须包含 "Tang Dynasty"
    if $IS_ANCIENT; then
        if ! echo "$PROMPT" | grep -qi "tang dynasty"; then
            ISSUES+=("❌ 缺少 'Tang Dynasty'")
            PROMPT="$PROMPT, Tang Dynasty"
            FIXED_THIS=true
        fi
        # 检查2: 古代场景必须包含 "ancient Chinese"
        if ! echo "$PROMPT" | grep -qi "ancient chinese"; then
            ISSUES+=("❌ 缺少 'ancient Chinese'")
            PROMPT="$PROMPT, ancient Chinese"
            FIXED_THIS=true
        fi
    fi

    # 检查3: 所有场景必须包含 "cinematic"
    if ! echo "$PROMPT" | grep -qi "cinematic"; then
        ISSUES+=("❌ 缺少 'cinematic'")
        PROMPT="$PROMPT, cinematic"
        FIXED_THIS=true
    fi

    # 检查4: temple 必须加 Chinese 限定
    if echo "$PROMPT" | grep -qi "temple" && ! echo "$PROMPT" | grep -qi "chinese.*temple\|chinese.*nunnery\|chinese.*palace"; then
        ISSUES+=("❌ 'temple' 未加 Chinese 限定 → 可能生成印度风格")
        PROMPT=$(echo "$PROMPT" | sed 's/[Bb]uddhist [Tt]emple/Chinese Buddhist nunnery/g; s/[Tt]emple/Chinese Buddhist nunnery/g')
        FIXED_THIS=true
    fi

    # 检查5: Buddha statue 必须加 Chinese 限定
    if echo "$PROMPT" | grep -qi "buddha" && ! echo "$PROMPT" | grep -qi "chinese"; then
        ISSUES+=("❌ 'Buddha' 未加 Chinese 限定 → 可能生成印度佛像")
        PROMPT=$(echo "$PROMPT" | sed 's/[Bb]uddha/Chinese Buddhist statue/g')
        FIXED_THIS=true
    fi

    # 检查6: 禁止风格污染
    for BAD in "Indian" "Japanese" "Korean" "Southeast Asian"; do
        if echo "$PROMPT" | grep -qi "$BAD"; then
            ISSUES+=("❌❌❌ 包含禁止词 '$BAD'，必须重写！")
            ERRORS=$((ERRORS + 1))
        fi
    done

    # 检查7: 古代场景不能有现代元素
    if $IS_ANCIENT; then
        for MODERN in "modern office" "computer" "laptop" "smartphone" "car " "airplane"; do
            if echo "$PROMPT" | grep -qi "$MODERN"; then
                ISSUES+=("⚠️ 古代场景包含现代元素 '$MODERN'，请确认是否需要")
            fi
        done
    fi

    # 检查8: 人物描述是否够具体（应含身份或服饰）
    # ⚠️ transition 场景可能无人物，跳过
    if [ "$SCENE_TYPE" != "transition" ]; then
        PERSON_KEYWORDS="empress\\|emperor\\|king\\|queen\\|girl\\|woman\\|man\\|official\\|eunuch\\|nun\\|warrior\\|servant\\|maid\\|boss\\|colleague\\|professional"
        CLOTHING_KEYWORDS="robe\|crown\|hanfu\|armor\|silk\|gown\|dress\|robes\|costume\|phoenix\|dragon\|blazer\|shirt\|suit\|blouse\|jacket"
        if ! echo "$PROMPT" | grep -qiE "$PERSON_KEYWORDS"; then
            ISSUES+=("⚠️ 人物描述缺少身份词（如 empress/emperor/girl/woman/man/boss/colleague）")
        fi
        if ! echo "$PROMPT" | grep -qiE "$CLOTHING_KEYWORDS"; then
            ISSUES+=("⚠️ 人物描述缺少服饰词（如 robe/crown/silk/blazer/shirt/suit）")
        fi
    fi

    # 输出结果
    if [ ${#ISSUES[@]} -eq 0 ]; then
        echo "✅ Shot $SHOT_NUM: 合格"
    else
        if $FIXED_THIS; then
            echo "🔧 Shot $SHOT_NUM: 已修复"
            for issue in "${ISSUES[@]}"; do
                echo "   $issue"
            done
            jq ".shots[$i].video_prompt = \"$PROMPT\"" "$SCRIPT_FILE" > /tmp/script_validate.json
            mv /tmp/script_validate.json "$SCRIPT_FILE"
            FIXED=$((FIXED + 1))
        else
            echo "❌ Shot $SHOT_NUM: 需要重写"
            for issue in "${ISSUES[@]}"; do
                echo "   $issue"
            done
            echo "   旁白: $AUDIO"
            echo "   当前: $PROMPT"
        fi
    fi
done

echo ""
echo "=== 校验结果 ==="
echo "总计: $TOTAL_SHOTS 个镜头"
echo "修复: $FIXED 个"
echo "错误: $ERRORS 个"

if [ $ERRORS -gt 0 ]; then
    echo ""
    echo "❌ 有 $ERRORS 个镜头需要重写，不能进入渲染流程！"
    exit 1
else
    echo ""
    echo "✅ 校验通过，可以开始渲染"
    exit 0
fi
