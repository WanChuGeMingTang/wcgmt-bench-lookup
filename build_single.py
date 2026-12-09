#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建「真·单文件」版本 —— 把图片以 base64 内联进 HTML。

为什么需要它：
    仓库里的 index.html 用相对路径引图（assets/logo-full-dark.svg 等）。
    只要把这个 HTML 单独拷到别处、而 assets/ 没跟着走，图片就全部裂掉
    （浏览器 ERR_FILE_NOT_FOUND，页头和文末各出现一个裂图 + alt 文字）。
    所以对外分发的版本必须是图片内嵌、零外部依赖的单文件。

为什么还要压缩：
    原图直接内联要多占 ~205KB（SVG 85KB + 横幅 71KB）。
    但它们在页面上的显示尺寸很小（页头 LOGO 172×35、文末横幅 1000×250），
    原分辨率纯属浪费。make_opt_assets.py 已按显示尺寸生成 assets/opt/ 下的
    压缩版（LOGO 12KB + 横幅 33KB），本脚本优先用压缩版。

用法：
    python build_single.py                      # 输出到 dist/显卡跑分速查台.html
    python build_single.py 输出路径.html
    python build_single.py 输出路径.html 源文件.html   # 指定源文件（自用版用）

内联规则：
    src="assets/xxx"  →  src="data:image/<type>;base64,..."
    优先取 assets/opt/ 下的同名压缩版，没有则回退到 assets/ 原图。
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


def pick_asset(assets_dir: pathlib.Path, opt_dir: pathlib.Path, name: str):
    """压缩版优先，回退原图。返回 (路径, 是否压缩版)"""
    stem = pathlib.Path(name).stem
    suffix = pathlib.Path(name).suffix
    for cand in (opt_dir / (stem + ".png"), opt_dir / name):
        if cand.exists():
            return cand, True
    return assets_dir / name, False


def build(src: pathlib.Path, out: pathlib.Path) -> None:
    html = src.read_text(encoding="utf-8")
    assets_dir = src.parent / "assets"
    opt_dir = assets_dir / "opt"

    missing = []
    for name in sorted(set(IMG_RE.findall(html))):
        img, is_opt = pick_asset(assets_dir, opt_dir, name)
        if not img.exists():
            missing.append(name)
            continue
        uri = data_uri(img)
        html = html.replace(f'src="assets/{name}"', f'src="{uri}"')
        tag = "压缩版" if is_opt else "原图"
        print(f"  内联 {name:<24} {img.name:<24} {img.stat().st_size // 1024:>4}KB → "
              f"{len(uri) // 1024:>4}KB base64  [{tag}]")

    if missing:
        raise SystemExit(f"缺少资源文件：{missing}（assets/ 目录不完整）")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"完成：{out}  ({out.stat().st_size // 1024}KB)")


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    source = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else SRC
    print(f"源文件：{source}")
    build(source, target)
