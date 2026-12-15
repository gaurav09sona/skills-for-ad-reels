import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_package.py")
ROOT = SCRIPT.parent.parent


def scene(number: int, seconds: int = 8) -> str:
    return f"""### 第{number}幕｜纸门开启｜Ref2VA｜{seconds}秒
- 叙事任务：推动因果链
- 对应配音：新的变化发生，故事继续向前。
- 初始画面：只有独立空背景
- 结束画面：本幕事件完成并留下下一幕的因果结果
- 上传参考图：B0{number}背景、E0{number}本幕角色、E1{number}本幕物件
- 动作与镜头：本幕角色推动折纸机关，环境发生变化，镜头缓慢推进。

#### 背景板生成提示词
```text
16:9，1920×1080，原创成年治愈半立体纸雕，温暖棚拍光，中心留空。
```

#### 元素板生成提示词
```text
纯色#00FF00不透明背景；本幕角色和折纸机关两个元素，完整厚白纸边，彼此分离、不接触、不遮挡；文字“大步向前”必须准确、大号、粗体、高对比。
```

#### H3 Ref2VA生成提示词
```text
subject_definitions: B0{number}是空背景，E0{number}是本幕角色，E1{number}是本幕折纸机关。
summary: 本幕角色推动折纸机关，使环境产生新的结果。
retention_analysis: 保持半立体纸雕材质、暖光、主体造型和准确文字，只允许位置及门片角度变化。
detailed_description: 起始只有背景；本幕角色从左侧滑入，接触机关后将其推开，门片轻微回弹；镜头缓慢推进，最终停在文字清晰的完整画面。
overall_soundscape: 轻柔纸张摩擦、轨道滑动和纸门回弹声。
non_diegetic_music: 温暖木琴与轻弦乐，节奏随开门稍微上扬。
```
- 本幕声音：纸张摩擦与门片回弹声。
"""


def valid_package() -> str:
    sections = """# 《纸光》纸雕故事动画制作包
## 1. 项目总览
16:9，1920×1080，总时长32秒，4幕。
## 2. 核心表达与故事链
事件从封闭走向开放，形成不可交换的因果链，不依赖跨幕贯穿物。
## 3. 完整配音稿
一道门打开，引发下一处变化，最后让整座房间恢复明亮。
## 4. 连续视觉规则
统一纸张、光向、比例；每幕从独立空背景开始。
## 5. 角色与复用素材总表
各幕角色与物件按叙事需要生成；真实复用的素材才登记复用来源。
## 6. 逐幕制作方案
"""
    tail = """## 7. 统一声音设计
温暖木琴和纸张拟音贯穿全片。
## 8. 素材生成整理清单
逐项列出B01至B04和E01至E05的文件名、首次使用幕、复用幕及提示词位置。
## 9. 素材覆盖核验表
第1至4幕所需素材均有首次生成位置或复用来源，提示词存在，图内文字预置，H3已引用。
## 10. 发布前核验
- [x] 故事连续
- [x] 素材全覆盖
"""
    return sections + "\n".join(scene(i) for i in range(1, 5)) + tail


class ValidatorTests(unittest.TestCase):
    def run_validator(self, content: str):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "制作包.md"
            path.write_text(content, encoding="utf-8")
            return subprocess.run(
                ["python3", str(SCRIPT), str(path)], capture_output=True, text=True
            )

    def test_valid_package_passes(self):
        result = self.run_validator(valid_package())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_section_fails(self):
        result = self.run_validator(valid_package().replace("## 10. 发布前核验", "## 10. 完成"))
        self.assertNotEqual(result.returncode, 0)

    def test_placeholder_fails(self):
        result = self.run_validator(valid_package() + "\nTODO")
        self.assertNotEqual(result.returncode, 0)

    def test_scene_duration_outside_range_fails(self):
        result = self.run_validator(valid_package().replace("Ref2VA｜8秒", "Ref2VA｜12秒", 1))
        self.assertNotEqual(result.returncode, 0)

    def test_missing_h3_field_fails(self):
        result = self.run_validator(valid_package().replace("retention_analysis:", "retention_missing:", 1))
        self.assertNotEqual(result.returncode, 0)

    def test_narration_note_inside_h3_fails(self):
        result = self.run_validator(
            valid_package().replace("summary: 本幕角色", "summary: 对应配音，本幕角色", 1)
        )
        self.assertNotEqual(result.returncode, 0)

    def test_missing_green_screen_rule_fails(self):
        result = self.run_validator(valid_package().replace("纯色#00FF00不透明背景；", "白色背景；", 1))
        self.assertNotEqual(result.returncode, 0)

    def test_unclosed_fence_fails(self):
        result = self.run_validator(valid_package() + "\n```")
        self.assertNotEqual(result.returncode, 0)


class StoryContractTests(unittest.TestCase):
    def test_story_contract_does_not_require_a_relay_subject(self):
        checked_files = [
            ROOT / "SKILL.md",
            ROOT / "references" / "story-design.md",
            ROOT / "assets" / "制作包模板.md",
        ]
        combined = "\n".join(path.read_text(encoding="utf-8") for path in checked_files)

        self.assertNotIn("接力主体", combined)
        self.assertNotIn("同一作品只选一个主载体", combined)
        self.assertIn("故事连贯性来自因果、目标、情绪或主题推进", combined)
        self.assertIn("不要求设置从第一幕贯穿到最后一幕的人物、物件或视觉符号", combined)


if __name__ == "__main__":
    unittest.main()
