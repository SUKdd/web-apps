# -*- coding: utf-8 -*-
"""生成 build_master_book.py（复用模板 + render_block 扩展）"""
import os, ast

desk = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop'
d = os.path.join(desk, [x for x in os.listdir(desk) if '20026' in x][0])
tmpl = open(os.path.join(d, '_review_build', 'build_review_book.py'), encoding='utf-8').read()
camp = tmpl.replace('from content import META, CHAPTERS, MVP_LIST, HIGH_LOST, DAILY',
                    'from content_master import META, CHAPTERS', 1)
camp = camp.replace("FINAL_PDF = ROOT / '王者荣耀对局复盘与技术提升手册.pdf'",
                    "FINAL_PDF = ROOT / '王者荣耀全鉴（融合典藏版）.pdf'", 1)
camp = camp.replace("HTML_PATH = BUILD / 'book_review.html'", "HTML_PATH = BUILD / 'book_master.html'", 1)
camp = camp.replace("PDF_RAW = Path(tempfile.gettempdir()) / 'book_review_raw.pdf'",
                    "PDF_RAW = Path(tempfile.gettempdir()) / 'book_master_raw.pdf'", 1)
camp = camp.replace("PAGES_JSON = BUILD / 'pages_review.json'", "PAGES_JSON = BUILD / 'pages_master.json'", 1)

HERO_DIR = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop' + chr(92) + '20026学习‘' + chr(92) + '_wzry_build' + chr(92) + 'images' + chr(92) + 'final'

extra_lines = [
    '',
    '',
    '# ---- 融合版扩展：h3x / img2 / fbintro ----',
    'HERO_IMG_DIR = ' + repr(HERO_DIR),
    '_orig_render_block = render_block',
    'def render_block(block):  # noqa: F811',
    '    if isinstance(block, tuple) and len(block) >= 1:',
    '        kind = block[0]',
    '        if kind == "h3x":',
    '            return f"<h3>{md(block[1])}</h3>"',
    '        if kind == "img2" and len(block) == 3:',
    '            from pathlib import Path as _P',
    '            import base64 as _b64',
    '            p = _P(HERO_IMG_DIR) / block[2]',
    '            if p.exists():',
    '                data = _b64.b64encode(p.read_bytes()).decode()',
    "                return f\"<h4>{md(block[1])}</h4><img src='data:image/jpeg;base64,{data}' style='width:42%;border-radius:10px;'/>\"",
    '            return ""',
    '        if kind == "fbintro":',
    '            return "".join(f"<p>{md(x)}</p>" for x in block[1] if isinstance(x, str))',
    '    return _orig_render_block(block)',
    '',
    "if __name__ == '__main__':",
    "    base_run = sys.argv[1] if len(sys.argv) > 1 else 'pass1'",
    '    pass1() if base_run == "pass1" else pass2()',
]
src2 = camp + '\n'.join(extra_lines) + '\n'
out = os.path.join(d, '_review_build', 'build_master_book.py')
open(out, 'w', encoding='utf-8').write(src2)
ast.parse(src2)
print('build_master_book.py 生成 OK,', len(src2), 'bytes')
