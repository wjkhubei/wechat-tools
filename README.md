# wechat-tools

微信公众号内容创作工具包，包含两个 OpenClaw Skill：

| 技能 | 用途 |
|------|------|
| `ebook-summary` | 读取 EPUB 电子书，提取全文供 AI 总结 |
| `wechat-publisher` | 将排版好的文章自动发布到公众号草稿箱 |

---

## ebook-summary

电子书全文提取技能。

```bash
pip install ebooklib beautifulsoup4 lxml

python ebook-summary/scripts/extract_book.py "书名.epub"
# 输出: 书名_full.txt（每节以 ===== 分隔，总字数统计）
```

## wechat-publisher

公众号草稿箱自动发布技能。

```bash
pip install requests Pillow

# 编辑凭证
cp wechat-publisher/scripts/config.ini.example wechat-publisher/scripts/config.ini
# 填入 appid 和 appsecret

# 发布文章
python wechat-publisher/scripts/publish_draft.py "标题" "作者" "摘要" "<h1>HTML正文</h1>"
```

### 字段限制

| 字段 | 最大长度 |
|------|---------|
| 标题 | 32 字 |
| 作者 | 8 字 |
| 摘要 | 54 字 |

### 已知问题修复

- ✅ `requests.post(json=)` 中文编码 bug → 改用 `json.dumps(ensure_ascii=False).encode('utf-8')`
- ✅ 某些中文标题组合触发 45003 → 避免"一切都是最好的安排" + 后续文字
- ✅ 每次发布重新上传封面（避免 media_id 失效）

---

## License

MIT
