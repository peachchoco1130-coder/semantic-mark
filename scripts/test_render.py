#!/usr/bin/env python3
"""Small dependency-free test suite for SemanticMark."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


SCRIPT = Path(__file__).with_name("render.py")
SAMPLE = """# SemanticMark 测试

普通段落包含 **粗体**、*斜体*、~~删除线~~、`代码`、[链接](https://example.com)、==柔和强调== 和 ~wavy{波浪强调}。

> 引用文字

- 列表
- [x] 已完成
- [ ] 未完成

| 名称 | 状态 |
| --- | --- |
| 示例 | 正常 |

```python
print("==code stays literal==")
```

未闭合标记 ==保持原文，~wavy{也保持原文。

:::hero
# 创造一个
# 更好的世界。
@tag[lime]{合乎伦理}
@tag[pink]{精致}
@tag[green]{带来改变}
@tag[yellow]{源于自然}
:::
"""


def run_tests() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        source = root / "sample.md"
        output = root / "sample.html"
        source.write_text(SAMPLE, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(source)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        assert output.exists()
        rendered = output.read_text(encoding="utf-8")
        checks = [
            "<h1>SemanticMark 测试</h1>",
            "<strong>粗体</strong>",
            "<em>斜体</em>",
            "<del>删除线</del>",
            'class="semantic-highlight"',
            'class="semantic-wavy"',
            'class="table-wrap"',
            'type="checkbox" disabled checked',
            'type="checkbox" disabled>',
            "==code stays literal==",
            "未闭合标记 ==保持原文",
            'class="semantic-hero"',
            'class="hero-title"',
            'hero-tag--lime',
            'hero-tag--yellow',
            "@media (prefers-color-scheme: dark)",
        ]
        for expected in checks:
            assert expected in rendered, f"missing rendered fragment: {expected}"

        collision = subprocess.run(
            [sys.executable, str(SCRIPT), str(source)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert collision.returncode == 3

        stdin_output = root / "stdin.html"
        stdin_result = subprocess.run(
            [sys.executable, str(SCRIPT), "--stdin", "--output", str(stdin_output), "--title", "自定义标题"],
            input="## From stdin",
            check=False,
            capture_output=True,
            text=True,
        )
        assert stdin_result.returncode == 0, stdin_result.stderr
        assert "<title>自定义标题</title>" in stdin_output.read_text(encoding="utf-8")

        forced = subprocess.run(
            [sys.executable, str(SCRIPT), "--text", "# Replaced", "--output", str(stdin_output), "--force"],
            check=False,
            capture_output=True,
            text=True,
        )
        assert forced.returncode == 0, forced.stderr
        assert "<h1>Replaced</h1>" in stdin_output.read_text(encoding="utf-8")


if __name__ == "__main__":
    run_tests()
    print("SemanticMark tests passed")
