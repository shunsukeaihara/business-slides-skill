"""Integration tests. Run with the dependencies documented in README.md.

SLIDE_MODULES may point to an existing node_modules directory. With LibreOffice
and Poppler installed the tests also inspect the actual rendered PDF.
"""
import json
import os
from pathlib import Path
import posixpath
import shutil
import subprocess
import tempfile
import sys
import unittest
from zipfile import ZipFile
from lxml import etree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/business-slides'
SCRIPTS = SKILL / 'scripts'
MODULES = Path(os.environ.get('SLIDE_MODULES', ROOT / 'node_modules')).resolve()
SOURCE = """<!doctype html><html lang="ja"><meta charset="utf-8">
<style>body,p{margin:0}.diagram{position:absolute;left:50px;top:200px;width:480px;height:120px}
.bar{width:240px;height:10px;background:#294285}</style><body>
<section class="slide" data-cover><p data-master="title">提案資料</p></section>
<section class="slide"><p data-master="title">前提</p>
<div class="diagram"><div class="bar"></div><p>予約枠は午前中に確定</p></div></section>
<section class="slide"><p data-master="title">費用</p><p data-master="punch">追加費を比較する</p>
<div class="diagram" data-slide-native="box" style="background:#f1f2f4"><p>見積額 120,000円</p></div></section>
<section class="slide"><p data-master="title">結論</p><p class="diagram">次回の確認事項</p></section>
</body></html>"""


class MasterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        (self.work/'source.html').write_text(SOURCE, encoding='utf-8')

    def call(self, *args, fail=False):
        result = subprocess.run(args, cwd=self.work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding='utf-8')
        self.assertEqual(result.returncode == 0, not fail, result.stdout)
        return result.stdout

    def inspect(self, *flags, source='source.html', fail=False):
        return self.call('node', SCRIPTS/'inspect_html.mjs', '--html',source,'--out','qa',
                         '--modules-dir',MODULES,*flags,fail=fail)

    def export(self, width):
        self.call(MODULES/'.bin/dom-to-pptx','export','deck.html','--output','raw.pptx',
                  '--width',str(width/96),'--height','7.5','--bw',str(width),'--bh','720',
                  '--lang','ja-JP','--no-pseudo')
        self.call(sys.executable,SCRIPTS/'normalize_pptx.py','--input','raw.pptx',
                  '--layout','qa/layout.json','--output','result.pptx')
        if shutil.which('soffice') and shutil.which('pdftotext'):
            self.call('soffice','-env:UserInstallation='+(self.work/'lo').as_uri(),
                      '--headless','--convert-to','pdf','result.pptx')
            self.call(sys.executable,SCRIPTS/'verify_text.py','--layout','qa/layout.json',
                      '--pptx','result.pptx','--pdf','result.pdf')

    def check_package(self, numbered, logo):
        with ZipFile(self.work/'result.pptx') as z:
            for name in z.namelist():
                if not name.endswith('.rels'):
                    continue
                for rel in ET.fromstring(z.read(name)):
                    if rel.get('TargetMode')!='External':
                        destination = posixpath.join(posixpath.dirname(posixpath.dirname(name)),rel.get('Target'))
                        self.assertIn(posixpath.normpath(destination),z.namelist())
            master = ET.fromstring(z.read('ppt/slideMasters/slideMaster1.xml'))
            self.assertEqual(len(master.findall('.//{*}sldLayoutId')),3)
            self.assertEqual(len(master.findall('.//{*}pic')),int(logo))
            for i, layout in enumerate([1,2,3,2],1):
                slide = ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
                self.assertIsNone(slide.find('.//{*}pic'))
                self.assertIsNotNone(slide.find('.//{*}ph[@idx="0"]'))
                self.assertEqual(len(slide.findall('.//{*}fld[@type="slidenum"]')),int(numbered))
                self.assertIn(f'slideLayout{layout}.xml'.encode(),z.read(f'ppt/slides/_rels/slide{i}.xml.rels'))
            self.assertNotIn('追加費を比較する',z.read('ppt/slideLayouts/slideLayout3.xml').decode())
            self.assertIn('予約枠は午前中に確定',z.read('ppt/slides/slide2.xml').decode())

    def test_neutral(self):
        self.inspect('--aspect','13:9','--write-html','deck.html')
        self.export(1040)
        self.check_package(True,False)
        deck = (self.work/'deck.html').read_text(encoding='utf-8')
        self.assertNotIn('data:image',deck)
        altered = deck.replace('</head>', '<style>[data-master="title"]{font-weight:800!important}'
                               '[data-master="punch"]{color:red!important}'
                               '[data-master="footerLine"]{top:680px!important}</style></head>')
        (self.work/'edited.html').write_text(altered,encoding='utf-8')
        errors = self.inspect(source='edited.html',fail=True)
        for key in ['fontWeight','color','bounds']:
            self.assertIn(key,errors)

    def test_company(self):
        master = json.loads((SKILL/'masters/neutral/master.json').read_text())
        master.update(id='example',name='Example')
        master['brand'].update(confidential='社内用',showPageNumber=False)
        master['fonts']['japanese']='Noto Sans CJK JP'
        master['profiles']['16:9']['marginX']=40
        master['type']['title']=32
        shutil.copytree(SKILL/'masters/neutral/assets',self.work/'assets')
        (self.work/'master.json').write_text(json.dumps(master))
        self.inspect('--aspect','16:9','--master','master.json','--write-html','deck.html')
        self.export(1280)
        self.check_package(False,True)
        layout = json.loads((self.work/'qa/layout.json').read_text())
        title = layout['frames'][1]['fields'][0]
        self.assertEqual(title['size'],32)
        self.assertEqual(title['box'][0],40)
        layout['slideTexts'][1].append('欠落')
        (self.work/'changed.json').write_text(json.dumps(layout))
        msg = self.call(sys.executable,SCRIPTS/'verify_text.py','--layout','changed.json',
                        '--pptx','result.pptx',fail=True)
        self.assertIn('slide 2: missing',msg)


if __name__ == '__main__':
    unittest.main()
