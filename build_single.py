#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建「真·单文件」版本 —— 把 assets/ 里的图片以 base64 内联进 HTML。

为什么需要它：
    仓库里的 index.html 用相对路径引图（assets/logo-full-dark.svg 等）。
    只要把这个 HTML 单独拷到别处、而 assets/ 没跟着走，图片就全部裂掉
    （浏览器 ERR_FILE_NOT_FOUND，页头和文末各出现一个裂图 + alt 文字）。
    所以对外分发的版本必须是图片内嵌、零外部依赖的单文件。

用法：
    python build_single.py                      # 输出到 dist/显卡跑分速查台.html
    python build_single.py 输出路径.html

内联规则：
    src="assets/xxx"  →  src="data:image/<type>;base64,..."
    仅处理图片；CSS/JS 里的其它引用保持原样。
"""
import base64
import mimetypes
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "index.html"
DEFAULT_OUT = HERE / "dist" / "显卡跑分速查台.html"

# 仓库里随附但正文未引用（只在 README 里展示）的文件，不参与内联
IMG_RE = re.compile(r'src="assets/([^"]+)"')


def data_uri(path: pathlib.Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build(src: pathlib.Path, out: pathlib.Path) -> None:
    html = src.read_text(encoding="utf-8")

    missing = []
    for name in sorted(set(IMG_RE.findall(html))):
        img = src.parent / "assets" / name
        if not img.exists():
            missing.append(name)
            continue
        html = html.replace(f'src="assets/{name}"', f'src="{data_uri(img)}"')
        print(f"  内联 {name}  ({img.stat().st_size // 1024}KB → {len(data_uri(img)) // 1024}KB base64)")

    if missing:
        raise SystemExit(f"缺少资源文件：{missing}（assets/ 目录不完整）")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    kb = out.stat().st_size // 1024
    print(f"完成：{out}  ({kb}KB)")


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    print(f"源文件：{SRC}")
    build(SRC, target)
