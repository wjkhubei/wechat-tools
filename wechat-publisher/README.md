# wechat-publisher

微信公众号草稿箱自动发布技能。将 AI 生成的公众号文章（含封面图、排版 HTML）自动保存到公众号草稿箱。

## 功能

- 自动生成封面图（900×383px，深蓝金色风格）
- HTML 排版（章节标题、引言框、首行缩进）
- 凭证自动读取（config.ini / 环境变量）
- 中文 UTF-8 编码修复（解决公众号 API 中文乱码问题）

## 快速开始

### 1. 配置凭证

编辑 `scripts/config.ini`：

```ini
[wechat]
appid = wx1234567890abcdef
appsecret = your_secret_here
```

或设置环境变量：`WECHAT_APPID`、`WECHAT_APPSECRET`

### 2. 安装依赖

```bash
pip install requests Pillow
```

### 3. 发布文章

```bash
python scripts/publish_draft.py "文章标题" "作者名" "摘要" "<h1>HTML正文</h1>"
```

## 字段限制

| 字段 | 最大长度 |
|------|---------|
| 标题 | 32 字 |
| 作者 | 8 字 |
| 摘要 | 54 字 |

## 踩坑记录

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 中文乱码 | `requests.post(json=)` 编码 bug | 用 `json.dumps(ensure_ascii=False).encode('utf-8')` |
| 标题 45003 | 某些中文词组合触发 API 过滤 | 避免"一切都是最好的安排" + 后续文字 |
| 摘要超长 | >54字触发 45004 | 限制在54字以内 |
| 封面失效 | 重复使用旧 media_id | 每次发布重新上传新封面 |

## License

MIT
