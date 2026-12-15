"""Original, deterministic UI sound cues synthesized locally with zero external samples."""
from __future__ import annotations

import math
import random

DESCRIPTIONS = {
    'soft_click': '85ms 轻扣，用于选择确认或高亮切换',
    'soft_pop': '130ms 气泡，用于卡片或元素轻入场',
    'data_pluck': '200ms 拨弦，用于关键数值、节点或连线到达',
    'soft_whoosh': '320ms 掠过，用于场景切换或平面推进',
    'focus_air': '180ms 短气声，用于镜头聚焦推近',
    'success_pair': '460ms 双音完成，用于验证通过或阶段收束',
    'tick': '75ms 短点，用于步骤递增或刻度跳动',
    'page': '160ms 翻页，用于换页或清单展开',
    'error': '160ms 低沉警示，用于错误猜测、绕过或阻断',
}

DURATIONS = {
    'soft_click': 0.085,
    'soft_pop': 0.13,
    'data_pluck': 0.20,
    'soft_whoosh': 0.32,
    'focus_air': 0.18,
    'success_pair': 0.46,
    'tick': 0.075,
    'page': 0.16,
    'error': 0.16,
}


def make_cues(rate: int) -> dict[str, list[float]]:
    library: dict[str, list[float]] = {}
    for name, duration in DURATIONS.items():
        rng = random.Random('chao-sfx-v1:' + name)
        size = round(rate * duration)
        slow = fast = smooth = 0.0
        samples: list[float] = []
        for i in range(size):
            t = i / rate
            u = i / max(1, size - 1)
            noise = rng.uniform(-1, 1)
            slow += 0.025 * (noise - slow)
            fast += 0.19 * (noise - fast)
            band = fast - slow
            attack = min(1.0, t / 0.004)
            tail = min(1.0, (duration - 1 / rate - t) / 0.025)
            edge = math.sin(math.pi * max(0.0, attack) / 2) ** 2
            edge *= math.sin(math.pi * max(0.0, tail) / 2) ** 2

            if name == 'soft_click':
                value = (band * 1.8 + 0.18 * math.sin(2 * math.pi * 420 * t)) * math.exp(-t * 65) * edge
            elif name == 'soft_pop':
                phase = 210 * t + 420 * 0.022 * (1 - math.exp(-t / 0.022))
                value = math.sin(2 * math.pi * phase) * math.exp(-t * 30) * edge
            elif name == 'data_pluck':
                value = sum(
                    a * math.sin(2 * math.pi * hz * t) * math.exp(-decay * t)
                    for hz, a, decay in [(660, 1.0, 22), (1320, 0.25, 38), (1980, 0.08, 52)]
                ) * edge
            elif name == 'soft_whoosh':
                envelope = math.sin(math.pi * u) ** 2
                value = (band * (0.35 + 0.65 * u) + slow * 0.6) * envelope
            elif name == 'focus_air':
                value = (fast * 0.45 + slow) * (math.sin(math.pi * u) ** 3)
            elif name == 'success_pair':
                value = 0.0
                for start, hz in [(0.0, 523.25), (0.14, 783.99)]:
                    local = t - start
                    if local >= 0:
                        note_attack = min(1.0, local / 0.008) ** 2
                        value += note_attack * math.exp(-local * 16) * (
                            math.sin(2 * math.pi * hz * local) + 0.16 * math.sin(2 * math.pi * hz * 2 * local)
                        )
                value *= edge
            elif name == 'error':
                envelope = math.sin(math.pi * u) ** 2
                value = (math.sin(2 * math.pi * (410 * t - 450 * t * t)) * 0.65 + math.sin(2 * math.pi * 205 * t) * 0.2) * envelope
            elif name == 'tick':
                envelope = math.sin(math.pi * u) ** 2
                value = math.sin(2 * math.pi * 1050 * t) * math.exp(-u * 4) * envelope
            else:  # page
                envelope = math.sin(math.pi * u) ** 2
                smooth = 0.85 * smooth + 0.15 * noise
                value = smooth * envelope
            samples.append(value)
        peak = max(abs(x) for x in samples) or 1.0
        library[name] = [x / peak for x in samples]
    return library
