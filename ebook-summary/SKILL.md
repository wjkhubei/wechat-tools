---
name: ebook-summary
description: |
  电子书（EPUB）全文提取与总结技能。将用户上传的 EPUB 文件自动读取、提取全文，
  并整理成结构化的纯文本供 AI 总结。适用于「帮我总结这本书」「上传了电子书请阅读」。
  支持自动编码检测（GBK/UTF-8）、章节分割、内容过滤。
---

# ebook-summary

电子书全文提取技能。

## 使用流程

1. 用户上传 EPUB 文件
2. 执行 `scripts/extract_book.py` 提取全文
3. 将提取结果交给 AI 进行深度总结

## 依赖安装

```bash
pip install ebooklib beautifulsoup4 lxml
```

## 脚本用法

```bash
python scripts/extract_book.py "书籍路径.epub" [输出路径]
```

- 自动检测编码（GBK / GB2312 / UTF-8）
- 自动过滤导航页和目录页
- 输出 `书籍名_full.txt`，每节以 `===== 节名 =====` 分隔
- 统计总字数和章节数

## 编码问题说明

国产 EPUB 文件常用 GBK/GB2312 编码，直接用 UTF-8 读取会乱码。

脚本会自动尝试 `['gbk', 'gb2312', 'utf-8', 'latin-1']` 四种编码，
优先使用能成功解码且中文比例最高的编码。
