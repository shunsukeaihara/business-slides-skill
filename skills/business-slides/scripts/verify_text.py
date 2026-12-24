"""Check per-page character counts in native slide text and a rendered PDF."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import unicodedata
from zipfile import ZipFile
from lxml import etree as ET


def characters(text):
    # Reading order varies between the DOM, overlapping shapes and PDF text blocks.
    return Counter(re.sub(r'[\s\u200b\u00ad]', '', unicodedata.normalize('NFKC', text)))


def compare(layout, pages, source):
    expected = layout['slideTexts']
    if len(expected) != len(pages):
        raise ValueError(f'{source}: expected {len(expected)} pages, found {len(pages)}')
    errors = []
    for i, (texts, page) in enumerate(zip(expected, pages), 1):
        want, got = characters(''.join(texts)), characters(page)
        # A native list marker can be extracted as text by the PDF renderer.
        if source == 'PDF':
            bullets = sum(p['bullet'] for b in layout['boxes'] if b['slide'] == i for p in b['paragraphs'])
            got['•'] -= min(bullets, max(0, got['•'] - want['•']))
        if want != +got:
            errors.append(f'{source} slide {i}: missing {dict(want-got)}, extra {dict(got-want)}')
    if errors:
        raise ValueError('\n'.join(errors))


def verify_pptx(layout, parts):
    pages = []
    shared = ''
    if 'frames' in layout:
        master = ET.fromstring(parts['ppt/slideMasters/slideMaster1.xml'])
        shared = ''.join(t.text or '' for t in master.findall('.//{*}spTree//{*}t'))
    for i in range(1, layout['slideCount'] + 1):
        root = ET.fromstring(parts[f'ppt/slides/slide{i}.xml'])
        text = ''.join(t.text or '' for t in root.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}t'))
        pages.append(text + shared)
    compare(layout, pages, 'PPTX')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--layout', type=Path, required=True)
    parser.add_argument('--pptx', type=Path)
    parser.add_argument('--pdf', type=Path)
    args = parser.parse_args()
    if not (args.pdf or args.pptx):
        parser.error('Specify --pptx or --pdf or both.')
    layout = json.loads(args.layout.read_text(encoding='utf-8'))
    if args.pptx:
        with ZipFile(args.pptx) as archive:
            verify_pptx(layout, {n:archive.read(n) for n in archive.namelist()
                                 if n == 'ppt/slideMasters/slideMaster1.xml' or
                                 (n.startswith('ppt/slides/slide') and n.endswith('.xml'))})
    if args.pdf:
        result = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(args.pdf.resolve()), '-'],
                                stdout=subprocess.PIPE, check=True)
        pages = result.stdout.decode('utf-8').split('\f')
        if not pages[-1].strip():
            pages.pop()
        compare(layout, pages, 'PDF')
    print(f'Text checked on {layout["slideCount"]} slides.')
