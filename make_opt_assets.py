#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成单文件版专用的压缩图片资源 → assets/opt/

背景：
    index.html 里的品牌 LOGO 是 SVG（85KB 纯路径数据），品牌横幅是 2400×600 PNG（71KB）。
    单文件版要把它们 base64 内联，原样内联要多占 ~205KB。
    但两者在页面上的实际显示尺寸很小：
        页头 LOGO  → 172×35 CSS px
        文末横幅  → 1000×250 CSS px
    所以完全不需要原分辨率的矢量/位图。

做法：
    LOGO  → 用 Chromium 把 SVG 按 3 倍显示尺寸栅格化成透明 PNG，量化到 64 色
    横幅  → 缩到 2 倍显示宽度，量化到 128 色 PNG
    栅格化统一在 2x 屏下依然锐利，肉眼与原图无差别。

用法：
    python make_opt_assets.py
"""
import functools
import http.server
import io
import pathlib
import socketserver
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OPT = ASSETS / "opt"

# 页头 LOGO 的显示尺寸（来自 index.html 的 CSS：height:34.8px，SVG 780×157.5）
LOGO_CSS_H = 34.8
SVG_W, SVG_H = 780.0, 157.5
LOGO_SCALE = 3                      # 3 倍显示尺寸，覆盖 2x 屏还留余量
LOGO_COLORS = 64

# 文末横幅的显示宽度（.wrap max-width 1040 - padding 20*2）
BANNER_CSS_W = 1000
BANNER_SCALE = 2                    # 2 倍显示宽度
BANNER_COLORS = 128


def serve(root: pathlib.Path, port: int):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    handler.log_message = lambda *a, **k: None
    srv = socketserver.TCPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def rasterize_logo(svg: pathlib.Path, out: pathlib.Path) -> None:
    """SVG → 透明 PNG（按显示尺寸的 N 倍渲染，再裁掉四周透明边）"""
    w = round(LOGO_CSS_H * SVG_W / SVG_H * LOGO_SCALE)
    h = round(w * SVG_H / SVG_W)
    srv = serve(svg.parent, 8907)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": w + 20, "height": h + 20})
            page.set_content(
                '<body style="margin:0;background:transparent">'
                f'<img id="l" src="http://127.0.0.1:8907/{svg.name}" '
                f'style="display:block;width:{w}px;height:{h}px"></body>'
            )
            page.wait_for_selector("#l")
            page.wait_for_timeout(500)
            tmp = out.with_suffix(".raw.png")
            page.query_selector("#l").screenshot(path=str(tmp), omit_background=True)
            browser.close()
    finally:
        srv.shutdown()

    im = Image.open(tmp).convert("RGBA")
    bbox = im.getchannel("A").getbbox()
    if bbox:
        im = im.crop(bbox)
    tmp.unlink()

    # 带 alpha 的 PNG：先对 RGB 部分做调色板量化，再把原始 alpha 贴回去
    alpha = im.getchannel("A")
    rgb = im.convert("RGB").quantize(colors=LOGO_COLORS, method=Image.MEDIANCUT).convert("RGBA")
    rgb.putalpha(alpha)
    rgb.save(out, "PNG", optimize=True)


def shrink_banner(src: pathlib.Path, out: pathlib.Path) -> None:
    """大图 → 按显示宽度缩放 + 调色板量化"""
    im = Image.open(src).convert("RGB")
    w = BANNER_CSS_W * BANNER_SCALE
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    im.quantize(colors=BANNER_COLORS, method=Image.MEDIANCUT).save(out, "PNG", optimize=True)


def main():
    OPT.mkdir(exist_ok=True)

    logo_src = ASSETS / "logo-full-dark.svg"
    banner_src = ASSETS / "brand-banner.png"

    logo_out = OPT / "logo-full-dark.png"
    banner_out = OPT / "brand-banner.png"

    rasterize_logo(logo_src, logo_out)
    print(f"LOGO  {logo_src.name} {logo_src.stat().st_size // 1024}KB → {logo_out.name} "
          f"{logo_out.stat().st_size // 1024}KB")

    shrink_banner(banner_src, banner_out)
    print(f"横幅  {banner_src.name} {banner_src.stat().st_size // 1024}KB → {banner_out.name} "
          f"{banner_out.stat().st_size // 1024}KB")


if __name__ == "__main__":
    main()
