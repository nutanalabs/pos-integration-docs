from pathlib import Path
from bs4 import BeautifulSoup
import html2text

ROOT = Path('/Users/tvrj/pos-integration-docs')
OUT = ROOT / 'markdown-export'
OUT.mkdir(exist_ok=True)

converter = html2text.HTML2Text()
converter.ignore_links = False
converter.ignore_images = False
converter.body_width = 0
converter.unicode_snob = True


def convert_fragment(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    for tag in soup(['script', 'style', 'nav', 'button', 'svg']):
        tag.decompose()
    return converter.handle(str(soup)).strip()


def convert_html_file(path: Path) -> str:
    soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    for tag in soup(['script', 'style', 'nav', 'button', 'svg']):
        tag.decompose()
    article = soup.find('article') or soup.find('main') or soup.body
    if article is None:
        return ''
    title = soup.find('title')
    heading = title.get_text(' ', strip=True) if title else path.stem
    return f'# {heading}\n\n{converter.handle(str(article)).strip()}\n'

# Current documentation (v2): export every documentation section into one complete Markdown file.
v2_soup = BeautifulSoup((ROOT / 'index.html').read_text(encoding='utf-8'), 'html.parser')
sections = v2_soup.select('main section.view')
combined_v2 = ['# Ownly POS Integration Documentation', '', '> Exported from the latest documentation (v2).', '']
for section in sections:
    title = section.get('data-title') or section.find(['h1', 'h2']).get_text(' ', strip=True)
    combined_v2.append(f'## {title}')
    clone = BeautifulSoup(str(section), 'html.parser')
    h1 = clone.find('h1')
    if h1:
        h1.decompose()
    combined_v2.append(convert_fragment(str(clone)))
    combined_v2.append('')
(OUT / 'v2-complete.md').write_text('\n'.join(combined_v2).strip() + '\n', encoding='utf-8')

# Version 1: preserve each exported Notion page as a separate Markdown file.
v1_paths = [
    ROOT / 'v1' / 'index.html',
]
notion_dir = ROOT / 'Restaurant Menu & Order Management Integration 1fa2f48af06480c1abb7e6f5c820ba46'
for path in sorted(notion_dir.glob('*.html')):
    v1_paths.append(path)
for path in sorted(notion_dir.glob('*/*.html')):
    v1_paths.append(path)

v1_dir = OUT / 'v1'
v1_dir.mkdir(exist_ok=True)
combined_v1 = ['# Ownly POS Integration Documentation', '', '> Exported from v1 (the original exported Notion pages).', '']
seen = set()
for path in v1_paths:
    key = str(path)
    if key in seen:
        continue
    seen.add(key)
    md = convert_html_file(path)
    if not md:
        continue
    safe_name = path.stem.replace(' ', '-').replace('/', '-') + '.md'
    (v1_dir / safe_name).write_text(md, encoding='utf-8')
    combined_v1.append(md.rstrip())
    combined_v1.append('\n---\n')
(OUT / 'v1-complete.md').write_text('\n'.join(combined_v1).strip() + '\n', encoding='utf-8')

# Entire archive combined, including latest and legacy versions.
archive = ['# Ownly POS Integration Documentation Archive', '']
archive.append((OUT / 'v2-complete.md').read_text(encoding='utf-8').strip())
archive.append('\n\n---\n\n# Legacy Documentation (v1)\n')
archive.append((OUT / 'v1-complete.md').read_text(encoding='utf-8').strip())
(OUT / 'complete.md').write_text('\n'.join(archive).strip() + '\n', encoding='utf-8')

print(f'Exported Markdown files to {OUT}')
