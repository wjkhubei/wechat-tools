# -*- coding: utf-8 -*-
"""
EPUB 电子书全文提取脚本
用法: python extract_book.py "书籍路径.epub" [输出路径]

输出: book_full.txt（纯文本，每节以 ===== 节名 ===== 分隔）

依赖: pip install ebooklib beautifulsoup4 lxml
关键: EPUB 多为 GBK/GB2312 编码，需自动检测！
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import os

def extract_epub(epub_path, output_path=None):
    try:
        from ebooklib import epub
        from bs4 import BeautifulSoup
    except ImportError as e:
        print(f"缺少依赖: {e}")
        print("请安装: pip install ebooklib beautifulsoup4 lxml")
        sys.exit(1)

    if not os.path.exists(epub_path):
        print(f"文件不存在: {epub_path}")
        sys.exit(1)

    print(f"正在读取: {epub_path}")

    # 尝试多种编码
    def try_decode(raw):
        for enc in ['gbk', 'gb2312', 'utf-8', 'latin-1']:
            try:
                return raw.decode(enc), enc
            except:
                pass
        return raw.decode('utf-8', errors='ignore'), 'utf-8-ignore'

    book = epub.read_epub(epub_path)
    chapters = []

    for item in book.get_items():
        if item.get_type() != 9:  # 非 HTML 内容跳过
            continue

        raw = item.get_content()
        content, enc_used = try_decode(raw)

        soup = BeautifulSoup(content, 'html.parser')
        text = soup.get_text(separator='\n', strip=True)

        # 过滤：太短（很可能是导航页）、含 nav/toc 关键词的跳过
        if len(text) < 300:
            continue
        first_50 = text[:50].lower()
        if any(k in first_50 for k in ['nav', 'toc', 'contents', '目录', '版权']):
            # 目录页保留（因为有章节列表）
            if len(text) < 500:
                continue

        chapters.append(text)

    print(f"提取到 {len(chapters)} 节内容")

    # 输出
    if output_path is None:
        base = os.path.splitext(os.path.basename(epub_path))[0]
        output_path = os.path.join(os.path.dirname(epub_path), f"{base}_full.txt")

    with open(output_path, 'w', encoding='utf-8') as f:
        for i, chapter in enumerate(chapters):
            f.write(f"\n===== 第{i+1}节 =====\n")
            f.write(chapter)
            f.write('\n')

    total_chars = sum(len(c) for c in chapters)
    print(f"总字数: {total_chars:,} 字")
    print(f"已保存: {output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python extract_book.py \"书籍路径.epub\" [输出路径]")
        sys.exit(1)

    epub_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    extract_epub(epub_path, output_path)
