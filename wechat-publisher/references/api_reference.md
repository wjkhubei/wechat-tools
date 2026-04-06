# 微信公众号 API 参考

## 凭证获取

**接口**: `GET https://api.weixin.qq.com/cgi-bin/token`

| 参数 | 说明 |
|------|------|
| grant_type | 固定值 `client_credential` |
| appid | 应用 AppID |
| secret | 应用 AppSecret |

**响应**:
```json
{"access_token": "xxx", "expires_in": 7200}
```

> Token 有效期 2 小时，可缓存复用。

---

## 上传封面图（永久素材）

**接口**: `POST https://api.weixin.qq.com/cgi-bin/material/add_material`

**参数**:
| 参数 | 说明 |
|------|------|
| access_token | 上一步获取的 token |
| type | 固定值 `image` |
| media | 图片文件（PNG/JPG，< 2MB，推荐 900×383）|

**响应**:
```json
{"media_id": "xxx", "url": "..."}
```

> 封面图必须是**永久素材**，不能用临时素材接口。

---

## 保存草稿

**接口**: `POST https://api.weixin.qq.com/cgi-bin/draft/add`

### 请求头（必须）

```
Content-Type: application/json; charset=utf-8
```

### 请求体

```json
{
  "articles": [{
    "title": "文章标题（≤32字）",
    "author": "作者名（≤8字）",
    "digest": "摘要（≤54字）",
    "content": "<h1>HTML正文</h1>",
    "thumb_media_id": "封面临时素材ID",
    "show_cover_pic": 1,
    "need_open_comment": 1,
    "only_fans_can_comment": 0
  }]
}
```

### 响应

**成功**:
```json
{"media_id": "xxx", "item": []}
```

**失败**:
```json
{"errcode": 45003, "errmsg": "title size out of limit ..."}
```

---

## 错误码速查

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 40001 | access_token 无效 | 重新获取 token |
| 40007 | thumb_media_id 无效 | 重新上传封面获取新 ID |
| 40164 | IP 不在白名单 | 公众号后台添加服务器 IP |
| 44002 | POST 数据为空 | 检查 JSON 构造 |
| 45003 | **标题含敏感字符** | **更换标题** |
| 45004 | 摘要超长 | 缩短到 ≤54 字 |
| 45110 | 作者名超长 | 缩短到 ≤8 字 |

---

## 编码关键（必读）

### ❌ 错误做法

```python
requests.post(url, json=payload)
# requests 内部对中文的 UTF-8 编码有 bug，导致标题乱码
```

### ✅ 正确做法

```python
import json

body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
requests.post(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
```

### 标题敏感字符（经验值）

以下组合会触发 `45003`，避免在标题中使用：
- `"一切都是最好的安排"` 后面直接跟其他文字
- 某些特定中文词组合

建议：标题结构尽量简单，控制在 14 字以内风险最低。

---

## HTML 排版规范

公众号支持的 HTML 标签：

| 标签 | 用途 |
|------|------|
| `<h1>` | 大标题，居中加粗 |
| `<h2>` | 章节标题 |
| `<p>` | 正文段落，`text-indent:2em` 实现首行缩进 |
| `<blockquote>` | 引言，金色左边框 |
| `<strong>` | 加粗强调 |
| `<hr>` | 分隔线 |

### 推荐样式

```html
<h1 style="text-align:center;font-size:24px;font-weight:bold;margin:20px 0;color:#2C3E50;">标题</h1>
<h2 style="font-size:18px;font-weight:bold;margin:22px 0 12px;color:#2C3E50;border-left:5px solid #D4A017;padding-left:12px;">章节标题</h2>
<p style="font-size:16px;color:#333;line-height:2;margin:12px 0;text-indent:2em;">正文内容</p>
<blockquote style="background:#F9F5E7;border-left:5px solid #D4A017;padding:16px 20px;margin:20px 0;font-style:italic;color:#555;">引言</blockquote>
<hr style="border:none;border-top:1px dashed #ddd;margin:28px 0;">
```

---

## 封面图规格

- 推荐尺寸：**900 × 383 px**
- 格式：PNG / JPG
- 大小：< 2MB
- 设计建议：深色渐变背景 + 金色标题文字，高端典雅风格
