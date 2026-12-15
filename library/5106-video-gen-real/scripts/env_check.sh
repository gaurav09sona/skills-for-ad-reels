#!/bin/bash
# Environment Check Script for Video Generation
# Called by run_video_gen.sh before starting

COMFYUI_URL="http://YOUR_COMFYUI_HOST:8188"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() { echo -e "${GREEN}[$(date +'%H:%M:%S')] $1${NC}"; }
warn() { echo -e "${YELLOW}[⚠️ WARN] $1${NC}"; }
err() { echo -e "${RED}[❌ ERROR] $1${NC}"; }

ERRORS=0

echo "=== 环境预检 ==="

# 1. ComfyUI 连接
echo -n "ComfyUI 连接... "
if curl -s --connect-timeout 5 "${COMFYUI_URL}/system_stats" > /dev/null 2>&1; then
    echo "✅ 正常"
else
    echo "❌ 无法连接"
    err "请检查 ComfyUI 是否启动: ${COMFYUI_URL}"
    ERRORS=$((ERRORS + 1))
fi

# 2. 显存检查
echo -n "显存检查... "
VRAM_FREE=$(curl -s "${COMFYUI_URL}/system_stats" | jq '.devices[0].vram_free / 1024 / 1024 / 1024' 2>/dev/null)
if [ -n "$VRAM_FREE" ]; then
    if awk "BEGIN{exit($VRAM_FREE > 7 ? 0 : 1)}" 2>/dev/null; then
        echo "✅ ${VRAM_FREE}GB 可用"
    else
        warn "仅 ${VRAM_FREE}GB 可用，需要至少7GB"
        ERRORS=$((ERRORS + 1))
    fi
else
    echo "⚠️ 无法获取显存信息"
fi

# 3. 队列检查
echo -n "队列检查... "
QUEUE=$(curl -s "${COMFYUI_URL}/queue" | jq '.queue_pending | length' 2>/dev/null)
if [ -n "$QUEUE" ]; then
    if [ "$QUEUE" -gt 5 ]; then
        warn "队列中有 ${QUEUE} 个任务，建议清空"
    else
        echo "✅ 队列正常 (${QUEUE} 个任务)"
    fi
else
    echo "⚠️ 无法获取队列信息"
fi

# 4. Wan2.1 节点检查
echo -n "Wan2.1 节点... "
if curl -s "${COMFYUI_URL}/object_info" | jq -e '.WanVideoModelLoader' > /dev/null 2>&1; then
    echo "✅ 可用"
else
    echo "❌ 不可用"
    err "WanVideoWrapper 节点未安装"
    ERRORS=$((ERRORS + 1))
fi

# 5. ComfyUI输出目录检查
echo -n "ComfyUI输出目录... "
REMOTE_OUTPUT_DIR="/path/to/ComfyUI/output"
SSH_CMD="sshpass -p '${REMOTE_PASS:-123456}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 ${REMOTE_HOST:-YOUR_SSH_USER@YOUR_COMFYUI_HOST}"

# 检查远程目录中是否有shot*.mp4或shot*.png文件
JUNK_FILES=$($SSH_CMD "ls ${REMOTE_OUTPUT_DIR}/shot*.mp4 ${REMOTE_OUTPUT_DIR}/shot*.png 2>/dev/null | wc -l" 2>/dev/null || echo "0")
if [ "$JUNK_FILES" -gt 0 ]; then
    warn "发现 ${JUNK_FILES} 个旧文件，建议清理"
    echo "  清理命令: sshpass -p 'YOUR_PASSWORD' ssh YOUR_SSH_USER@YOUR_COMFYUI_HOST 'rm -f /path/to/ComfyUI/output/shot*.mp4 /path/to/ComfyUI/output/shot*.png'"
else
    echo "✅ 目录干净"
fi

# 6. 磁盘空间
echo -n "磁盘空间... "
DISK_FREE=$(df -h /data | awk 'NR==2{print $4}')
DISK_FREE_GB=$(echo "$DISK_FREE" | sed 's/G//')
if awk "BEGIN{exit($DISK_FREE_GB > 10 ? 0 : 1)}" 2>/dev/null; then
    echo "✅ /data 可用 ${DISK_FREE}"
else
    warn "/data 仅剩 ${DISK_FREE}，建议清理"
fi

# 7. ffmpeg 检查
echo -n "ffmpeg... "
if command -v ffmpeg &> /dev/null; then
    echo "✅ 可用"
else
    echo "❌ 未安装"
    ERRORS=$((ERRORS + 1))
fi

# 8. jq 检查
echo -n "jq... "
if command -v jq &> /dev/null; then
    echo "✅ 可用"
else
    echo "❌ 未安装"
    ERRORS=$((ERRORS + 1))
fi

# 9. basicsr 兼容性修复（Python 3.12 + torchvision 移除了 functional_tensor）
echo -n "basicsr 兼容性... "
REMOTE_PYTHON="/path/to/ComfyUI/venv/bin/python3"
REMOTE_BASISR="/path/to/ComfyUI/venv/lib/python3.12/site-packages/basicsr/data/degradations.py"
SSH_CMD="sshpass -p '${REMOTE_PASS:-123456}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 ${REMOTE_HOST:-YOUR_SSH_USER@YOUR_COMFYUI_HOST}"
if $SSH_CMD "test -f '$REMOTE_BASISR'" 2>/dev/null; then
    NEEDS_FIX=$($SSH_CMD "grep -c 'functional_tensor' '$REMOTE_BASISR'" 2>/dev/null || echo "0")
    if [ "$NEEDS_FIX" -gt 0 ]; then
        $SSH_CMD "echo 'YOUR_PASSWORD' | sudo -S sed -i 's/functional_tensor/functional/' '$REMOTE_BASISR'" 2>/dev/null
        echo "✅ 已修复 (functional_tensor → functional)"
    else
        echo "✅ 已修复"
    fi
else
    echo "⚠️ basicsr 未安装或路径不同"
fi

# 10. edge-tts 检查（带超时保护）
echo -n "edge-tts... "
EDGE_TTS_OK=0

# 方法1: 系统 PATH 中直接可用
if timeout 3 bash -c 'command -v edge-tts &> /dev/null' 2>/dev/null; then
    echo "✅ 可用"
    EDGE_TTS_OK=1
fi

# 方法2: 虚拟环境中
if [ "$EDGE_TTS_OK" -eq 0 ]; then
    VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
    if [ -f "$VENV_EDGE_TTS" ] && [ -x "$VENV_EDGE_TTS" ]; then
        echo "✅ 可用 (虚拟环境)"
        EDGE_TTS_OK=1
    fi
fi

# 方法3: pip 安装的 edge-tts（可能在其他位置）
if [ "$EDGE_TTS_OK" -eq 0 ]; then
    if timeout 5 python3 -c "import edge_tts" 2>/dev/null; then
        echo "✅ 可用 (Python 模块)"
        EDGE_TTS_OK=1
    fi
fi

# 方法4: 尝试自动安装
if [ "$EDGE_TTS_OK" -eq 0 ]; then
    echo -n "❌ 未安装，尝试自动安装... "
    if timeout 60 pip install edge-tts -q 2>/dev/null; then
        echo "✅ 安装成功"
        EDGE_TTS_OK=1
    else
        echo "❌ 安装失败"
        ERRORS=$((ERRORS + 1))
    fi
fi

echo ""

if [ $ERRORS -gt 0 ]; then
    err "环境检查失败，有 ${ERRORS} 个错误"
    exit 1
else
    log "✅ 环境检查通过"
    exit 0
fi
