#!/usr/bin/env python3
"""
将旁白文案按镜头数分段

用法：
python3 split_script.py <文案文件> <镜头数> [输出文件]

示例：
python3 split_script.py narration.txt 5 segments.txt
"""

import sys
import re

def split_script(text, num_shots):
    """将文案按句号分割，并平均分配到各镜头"""
    
    # 按句号分割，保留句号
    sentences = re.split(r'([。！？])', text)
    
    # 重新组合句子（句号和前面的文字合并）
    combined = []
    for i in range(0, len(sentences)-1, 2):
        if sentences[i].strip():
            combined.append(sentences[i].strip() + (sentences[i+1] if i+1 < len(sentences) else ''))
    
    # 如果最后一段没有标点
    if len(sentences) % 2 == 1 and sentences[-1].strip():
        combined.append(sentences[-1].strip())
    
    # 如果句子数少于镜头数，按字数拆分
    if len(combined) < num_shots:
        # 按字数平均分配
        chars_per_shot = len(text.replace('。', '').replace('！', '').replace('？', '')) // num_shots
        combined = []
        temp = text
        for i in range(num_shots - 1):
            # 找到最近的标点位置
            target = chars_per_shot * (i + 1)
            pos = min(target, len(temp))
            # 向后找标点
            while pos < len(temp) and temp[pos] not in '。！？':
                pos += 1
            if pos < len(temp):
                combined.append(temp[:pos+1])
                temp = temp[pos+1:]
            else:
                combined.append(temp)
                temp = ''
        if temp:
            combined.append(temp)
    
    # 平均分配到各镜头
    if len(combined) <= num_shots:
        # 句子数刚好或少于镜头数
        segments = combined + [''] * (num_shots - len(combined))
    else:
        # 句子数多于镜头数，合并
        sentences_per_shot = len(combined) // num_shots
        remainder = len(combined) % num_shots
        segments = []
        idx = 0
        for i in range(num_shots):
            count = sentences_per_shot + (1 if i < remainder else 0)
            segment = ''.join(combined[idx:idx+count])
            segments.append(segment)
            idx += count
    
    return segments

def main():
    if len(sys.argv) < 3:
        print("用法: python3 split_script.py <文案文件> <镜头数> [输出文件]")
        print("示例: python3 split_script.py narration.txt 5 segments.txt")
        sys.exit(1)
    
    input_file = sys.argv[1]
    num_shots = int(sys.argv[2])
    output_file = sys.argv[3] if len(sys.argv) > 3 else None
    
    # 读取文案
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read().strip()
    
    print(f"文案长度: {len(text)} 字")
    print(f"镜头数: {num_shots}")
    print()
    
    # 分段
    segments = split_script(text, num_shots)
    
    # 输出结果
    print("=== 分段结果 ===")
    for i, seg in enumerate(segments, 1):
        print(f"镜头{i}: {seg}")
    
    # 保存到文件
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            for i, seg in enumerate(segments, 1):
                f.write(f"镜头{i}: {seg}\n")
        print(f"\n✅ 已保存到: {output_file}")
    else:
        print("\n提示: 添加第三个参数可保存到文件")

if __name__ == '__main__':
    main()
