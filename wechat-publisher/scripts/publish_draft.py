# -*- coding: utf-8 -*-
"""
微信公众号草稿箱发布脚本
用法: python publish_draft.py "标题" "作者" "摘要" "<h1>HTML正文</h1>"
       [cover_text1] [cover_text2] [cover_tag]

依赖: pip install requests Pillow
关键: 必须用 json.dumps(ensure_ascii=False).encode('utf-8') 发送请求!
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import os, json, base64, configparser
import requests
from PIL import Image, ImageDraw, ImageFont

# ===== 凭证读取优先级：config.ini > 环境变量 > 命令行参数 =====

def load_credentials():
    """从 config.ini 或环境变量读取凭证"""
    # 尝试 config.ini
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(script_dir, "config.ini")
    if os.path.exists(cfg_path):
        cfg = configparser.ConfigParser()
        cfg.read(cfg_path, encoding="utf-8")
        if cfg.has_section("wechat"):
            return cfg.get("wechat", "appid"), cfg.get("wechat", "appsecret")

    # 环境变量
    appid = os.environ.get("WECHAT_APPID")
    appsecret = os.environ.get("WECHAT_APPSECRET")
    if appid and appsecret:
        return appid, appsecret

    return None, None

# ===== 凭证校验 =====

APPID, APPSECRET = load_credentials()
if not APPID or not APPSECRET:
    print("ERROR: 未找到凭证。请设置以下任一方式：")
    print("  1. 创建 scripts/config.ini:")
    print("     [wechat]")
    print("     appid = wx1234567890abcdef")
    print("     appsecret = your_secret_here")
    print("  2. 设置环境变量: WECHAT_APPID, WECHAT_APPSECRET")
    sys.exit(1)

# ===== 命令行参数 =====

if len(sys.argv) < 5:
    print("用法: python publish_draft.py \"标题\" \"作者\" \"摘要\" \"<h1>HTML正文</h1>\"")
    print("      [cover_text1] [cover_text2] [cover_tag]")
    sys.exit(1)

title      = sys.argv[1]
author     = sys.argv[2]
digest     = sys.argv[3]
content    = sys.argv[4]
cover_text1 = sys.argv[5] if len(sys.argv) > 5 else title
cover_text2 = sys.argv[6] if len(sys.argv) > 6 else ""
cover_tag   = sys.argv[7] if len(sys.argv) > 7 else ""

# ===== 长度校验 =====

def validate(title, author, digest):
    errors = []
    if len(title) > 32:
        errors.append(f"标题超长: {len(title)}/32 字，请缩短标题")
    if len(author) > 8:
        errors.append(f"作者名超长: {len(author)}/8 字，请缩短作者名")
    if len(digest) > 54:
        errors.append(f"摘要超长: {len(digest)}/54 字，请缩短摘要")
    if errors:
        for e in errors:
            print(f"WARNING: {e}")
        print("按 Enter 继续，或 Ctrl+C 终止...")
        input()

validate(title, author, digest)

# ===== Step 1: 获取 Token =====

def get_access_token(appid, appsecret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={appsecret}"
    resp = requests.get(url, timeout=15)
    data = resp.json()
    if "access_token" not in data:
        print(f"Token失败: {data}")
        sys.exit(1)
    return data["access_token"]

token = get_access_token(APPID, APPSECRET)
print(f"[OK] Token获取成功")

# ===== Step 2: 生成封面图 =====

def make_cover(text1, text2="", tag="", out_path=None):
    """生成公众号封面图 (900x383px)"""
    w, h = 900, 383
    img = Image.new('RGB', (w, h), (18, 24, 36))
    draw = ImageDraw.Draw(img)

    # 渐变背景
    for y in range(h):
        ratio = y / h
        draw.line([(0, y), (w, y)], fill=(
            int(18 + 18 * ratio),
            int(24 + 24 * ratio),
            int(36 + 24 * ratio)
        ))

    # 装饰线
    draw.rectangle([0, 0, w, 5], fill=(212, 168, 57))
    draw.rectangle([0, h - 5, w, h], fill=(212, 168, 57))
    draw.rectangle([(w // 2 - 120, h // 2 - 2), (w // 2 + 120, h // 2 + 2)], fill=(212, 168, 57))

    # 字体
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",    # 黑体
        "C:/Windows/Fonts/simsun.ttc",    # 宋体
    ]
    font = None
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 50, 0)
                break
            except:
                continue
    if font is None:
        font = ImageFont.load_default()

    small_font_paths = font_paths.copy()
    small_font = None
    for fp in small_font_paths:
        if os.path.exists(fp):
            try:
                small_font = ImageFont.truetype(fp, 26, 0)
                break
            except:
                continue
    if small_font is None:
        small_font = font

    tag_font = None
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                tag_font = ImageFont.truetype(fp, 20, 0)
                break
            except:
                continue
    if tag_font is None:
        tag_font = small_font

    # 绘制文字
    items = [
        (text1, font, (212, 168, 57), 68),
    ]
    if text2:
        items.append((text2, small_font, (220, 220, 220), 148))
    if tag:
        items.append((tag, tag_font, (140, 140, 140), 215))

    for text, f, color, y in items:
        bb = draw.textbbox((0, 0), text, font=f)
        tw = bb[2] - bb[0]
        draw.text(((w - tw) // 2, y), text, font=f, fill=color)

    if out_path is None:
        out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover.png")
    img.save(out_path, "PNG")
    print(f"[OK] 封面生成: {out_path}")
    return out_path

script_dir = os.path.dirname(os.path.abspath(__file__))
cover_path = make_cover(cover_text1, cover_text2, cover_tag,
                         os.path.join(script_dir, "cover.png"))

# ===== Step 3: 上传封面 =====

def upload_cover(token, cover_path):
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    with open(cover_path, 'rb') as f:
        resp = requests.post(url, files={'media': ('cover.png', f, 'image/png')}, timeout=30)
    data = resp.json()
    media_id = data.get("media_id")
    if not media_id:
        print(f"封面上传失败: {data}")
        sys.exit(1)
    print(f"[OK] 封面 media_id: {media_id}")
    return media_id

thumb_id = upload_cover(token, cover_path)

# ===== Step 4: 保存草稿 =====

def save_draft(token, title, content, author, digest, thumb_media_id):
    """
    关键: 必须用 json.dumps(ensure_ascii=False).encode('utf-8')
    禁止用 requests.post(url, json=payload) — 对中文有编码bug!
    """
    payload = {
        "articles": [{
            "title": title,
            "content": content,
            "author": author,
            "digest": digest,
            "thumb_media_id": thumb_media_id,
            "show_cover_pic": 1,
            "need_open_comment": 1,
            "only_fans_can_comment": 0
        }]
    }
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    resp = requests.post(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"}, timeout=30)
    return resp.json()

print("[...] 保存草稿...")
result = save_draft(token, title, content, author, digest, thumb_id)

print()
if "media_id" in result:
    print(f"[SUCCESS] 草稿保存成功!")
    print(f"  media_id: {result['media_id']}")
    print(f"请到微信公众号后台【内容与互动 -> 草稿箱】查看并发布。")
else:
    print(f"[FAIL] 保存失败: {result}")
    errcode = result.get("errcode")
    if errcode == 45003:
        print("原因: 标题含敏感字符，请更换标题后重试")
    elif errcode == 45004:
        print("原因: 摘要超长，请缩短到54字以内")
    elif errcode == 45110:
        print("原因: 作者名超长，请缩短到8字以内")
    elif errcode == 40007:
        print("原因: 封面media_id无效，请重新上传封面")
    elif errcode == 40164:
        print("原因: 服务器IP不在白名单，请在公众号后台添加IP")
    sys.exit(1)
