---
name: wechat-publisher
description: |
  微信公众号文章自动发布技能。将 AI 生成的公众号文章（含封面图、排版 HTML）自动保存到公众号草稿箱。
  触发词：「发到公众号」「保存到草稿箱」「发布公众号文章」「微信公众号发布」。
  支持：自动生成封面图、HTML 排版、UTF-8 编码修复（解决中文乱码问题）、标题/作者/摘要字段长度校验。
---

# wechat-publisher

微信公众号草稿箱自动发布技能。

## 快速使用

用户说「发到公众号」后：

1. 读取用户凭证（AppID / AppSecret）
2. 执行 `scripts/publish_draft.py` 传入标题、作者、摘要、正文 HTML
3. 脚本自动完成：生成封面 → 上传 → 保存草稿

## 凭证配置

凭证可从以下任一方式获取：

- **优先读取** `scripts/config.ini`
- **环境变量** `WECHAT_APPID` / `WECHAT_APPSECRET`
- **参数传入**（在对话中询问用户）

```ini
[wechat]
appid = wx1234567890abcdef
appsecret = your_secret_here
```

## 必填参数

| 参数 | 最大长度 | 说明 |
|------|---------|------|
| title | 32字符 | 文章标题 |
| author | 8字符 | 作者名 |
| digest | 54字符 | 摘要 |
| content | HTML | 正文内容 |
| cover_text1 | - | 封面主标题 |
| cover_text2 | - | 封面副标题 |

## 标题安全规则

⚠️ 以下标题组合会触发 45003 错误，**禁止使用**：
- `《一切都是最好的安排》` + 任何后续文字
- `一切都是最好的安排` + 任何后续文字

**可用方案**：将书名拆开（如`加措活佛：心灵觉醒之书`），或完全改变标题结构。

## 核心脚本

### `scripts/publish_draft.py`

**必须使用** `json.dumps(ensure_ascii=False).encode('utf-8')` 发送请求：

```python
import json, requests

body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
r = requests.post(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
```

**禁止使用** `requests.post(url, json=payload)` — 对中文有编码 bug。

### `scripts/make_cover.py`

生成公众号封面图（900×383px），自动适配 Windows 字体。

## API 接口

| 接口 | 用途 |
|------|------|
| `GET /cgi-bin/token` | 获取 access_token |
| `POST /cgi-bin/material/add_material` | 上传封面永久素材 |
| `POST /cgi-bin/draft/add` | 保存草稿 |

详细参数见 `references/api_reference.md`。

## 错误处理

| 错误码 | 原因 | 解决 |
|--------|------|------|
| 45003 | 标题含敏感字符 | 更换标题 |
| 45004 | 摘要超长 | 缩短到54字以内 |
| 45110 | 作者名超长 | 缩短到8字以内 |
| 40007 | media_id无效 | 重新上传封面获取新ID |
| 40164 | IP不在白名单 | 在公众号后台添加服务器IP |

## 脚本参数格式

```bash
python publish_draft.py "标题" "作者" "摘要" "<h1>HTML正文</h1>"
```

封面文字通过脚本内的 `make_cover()` 函数配置。
