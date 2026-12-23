"""Render the public gallery's annotated diagrams from the example geometry."""
import base64
import json
import re
from pathlib import Path
from lxml import html, etree

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'skills' / 'business-slides' / 'assets'
CATALOG = json.loads((ROOT / 'scripts/gallery-catalog.json').read_text())


def repeat(keys, labels):
    return [label.replace('@', key) for key in keys for label in labels.split()]


# Reading order within each diagram. Keep chart marks, never copy narrative text.
ABC = 'ABC'
rows = repeat(ABC, '項目@ 観点1の説明 観点2の説明 観点3の説明')
labels = {
    1: [],
    2: repeat('AB', '対象@ 特徴の要約 比較の観点① 比較の観点② 補足・注意点'),
    3: ['事実','解釈','判断'] + repeat(ABC,'項目@ 根拠となる情報 根拠からの読み取り 対応する判断'),
    4: ['項目A','項目B','項目C','項目Bの詳細'] + repeat('123','小見出し@ 見出しに対応する説明'),
    5: ['全体値','要因A','要因Aの定義と補足','要因B','要因Bの定義と補足','×','全体値 ＝ 要因A × 要因B'],
    6: ['対象数','条件','除外理由'] + repeat('123','段階@ 残数 条件① 条件② 除外した理由'),
    7: ['前提条件','指標の推移'] + repeat(ABC,'条件@ 条件の説明') + ['各図の尺度を統一'],
    8: ['重要度','対象A','対象B','根拠'] + ['観点1','高','根拠1','観点2','中','根拠2','観点3','高','未確認','根拠3'] + ['数値は共通の評価尺度'],
    9: repeat('1234','段階@') + repeat('1234','つながり@'),
    10: ['列A','列B','列C',
         '行1','該当','該当','一部',
         '行2','該当','未確認','対象外',
         '行3','一部','該当','該当'],
    11: repeat('ABCD','対象@') + ['線は範囲、点は代表値'],
    12: repeat('ABCD','対象@') + ['中央の基準線から左右に増減を表示'],
    13: ['領域A','区分1','区分2','領域B','区分1','区分2','領域C','区分1','区分2','横幅は総量、高さは領域内の比率'],
    14: ['観点1','観点2'] + repeat('123','工程@ 要点① 要点② 対応項目'),
    15: repeat('1234','時点@ 節目@ 要点① 要点②'),
    16: ['対象A','期間①','期間②','対象B','期間③','対象C','期間④','対象D','期間⑤'],
    17: repeat('1234','段階@') + repeat(ABC,'区分@ 項目① 項目②'),
    18: ['変更前','変更後'] + repeat('123','観点@ 変更前の状態 変更後の状態'),
    19: ['主題'] + repeat(ABC,'分岐@ 詳細@-1 詳細@-2'),
    20: ['上位項目'] + repeat(ABC,'中位項目@ 下位項目@-1 下位項目@-2'),
    21: ['中心要素'] + repeat('ABCD','要素@ 関係の説明'),
    22: repeat('1234','第@層 この層の役割と他の層との関係'),
    23: ['判定条件'] + repeat('AB','条件@ 結果@ 要点① 要点②'),
    24: repeat('ABCD','領域@ この領域の特徴') + ['縦軸','低','横軸 →','高'],
    25: repeat('ABCDE','対象@') + ['棒の長さは共通の基準からの量'],
    26: repeat('ABCD','対象@') + ['区分1','区分2','区分3','各行の合計は100%'],
    27: ['系列A','系列B','横軸は時点、縦軸は共通の尺度'],
    28: ['横軸','縦軸','各点は二つの値の組み合わせ'],
    29: ['時点A','時点B','対象A','対象B','対象C','両端で同じ尺度を使用'],
    30: ['開始','要因A','要因B','要因C','終了','開始値と増減の合計が終了値に一致'],
    31: repeat('ABCDE','項目@') + ['数量','累積比率','棒は数量、折れ線は累積比率'],
    32: repeat('1234','観点@') + repeat('ABCD','対象@') + ['色の濃さは値の大きさに対応'],
    33: ['起点','中間','結果'] + repeat(ABC,'起点@ 対応する項目@ 結果@'),
    34: ['要素A','要素B','要素C','AからBへ','BからAへ','BからCへ','CからBへ'],
    35: ['列A','列B','列C'] + repeat('123','行@ 説明A 説明B 説明C') + ['共通項目','三列に共通する情報'],
    36: ['状態','条件','位置づけ'] + repeat('123','段階@ 状態の要約 条件① 条件② 位置@'),
    37: repeat('123','第@層 見出し@ 各層に対応する説明'),
    38: ['縦軸 ↑','横軸 →','円の面積が第三の量を表す'],
    39: ['縦軸 ↑','横軸 →','終点A','終点B','終点C','始点と終点を線で結ぶ'],
    40: ['縦軸 ↑','横軸 →'] + repeat(ABC,'点@ 対応する説明'),
    41: repeat('1234','工程@') + [
        '区分A','該当','重点','該当','対象外',
        '区分B','対象外','該当','重点','該当',
        '区分C','該当','該当','該当','重点',
        '背景色で重点を置く工程を示す',
    ],
    42: ['全体','区分Bの内訳','区分A 40%','区分B 60%','内訳1 45%','内訳2 35%','内訳3 20%','右図の分母は左図の区分B'],
    43: ['対象A','対象B','指標1','指標2','行ごとに縦軸を統一'],
    44: ['条件A','条件B','条件C','指標1','指標2','同じ行の図は共通の尺度'],
    45: repeat('123','注目点@ 対応する補足') + ['番号で時点と解説を対応付ける'],
    46: ['条件1','条件2','A群','B群','C群','区分1','区分2','区分3','同じ行で二つの構成比を比較'],
    47: ['比率','コメント'] + repeat(ABC,'項目@ 項目@に関する補足説明') + ['左右で二つの区分を表示'],
    48: repeat('1234','観点@') + ['系列A','系列B','各項目を共通尺度で比較'],
    49: repeat('1234','項目@') + ['系列A','系列B','右端は二点の差'],
    50: ['対象A','対象B','対象C'] + repeat('1234','属性@ 説明A 説明B 説明C'),
    51: ['観点1','観点2','観点3'] + repeat(ABC,'項目@ 要点① 要点② 説明 補足'),
    52: ['段階1','段階2','段階3'] + repeat(ABC,'領域@ 項目@1 項目@2 項目@3'),
    53: ['分類','項目','説明','対応','分類A','分類B'] + repeat('1234','項目@ 説明@') + ['共通の対応','対応3','対応4'],
    54: ['観点','親見出しA','親見出しB','子列A1','子列A2','子列B1','子列B2'] + repeat('1234','項目@ 高 中 高 低'),
    55: ['工程','観点1','観点2'] + repeat('123','工程@ 要点① 要点② 対応項目'),
    56: ['全体','分類','判定','詳細','全体','分類A','分類B'] + repeat('123','区分@ 対応する説明'),
    57: repeat('12','見出し@ 根拠となる情報 追加の説明'),
    58: ['主要項目','補足'] + repeat('123','見出し@ 要点① 要点②') + ['補足1','補足2','補足3','共通条件','条件①','条件②'],
    59: ['構成比','区分別の説明','時点A','時点B'] + repeat('123','区分@ 変化の理由') + ['各時点の合計は100%'],
    60: repeat('1234','工程@') + ['観点1'] + ['要点①','要点②']*4 + ['観点2'] + repeat('1234','項目@') + ['強調行'] + repeat('1234','条件@'),
    61: ['観点1','観点2'] + repeat(ABC,'対象@ 要約 要点① 要点②'),
    62: repeat(ABC,'概念@ 見出し@ 説明① 説明②'),
    63: repeat('AB','親項目@ 子項目@1 説明① 説明② 子項目@2 説明① 説明②'),
    64: repeat(ABC,'対象@ 観点1 説明① 観点2 説明② 観点3 説明③'),
    65: ['項目','観点1','観点2','観点3']+rows,
    66: ['項目','観点1','観点2','観点3']+rows,
    67: ['観点1','観点2','観点3']+rows,
    68: ['全体','全体についての要約','親見出し','共通の説明'] + repeat('123','子項目@ 要点① 要点②'),
    69: ['全体','分類','小分類','説明','指標','対象','分類A','項目A1','説明①','8','項目A2','説明②','4','分類B','説明③','3'],
    70: repeat('1234','工程@ この段階の目的と、次の段階に移るための条件'),
    75: repeat('123456','要素@') + ['横長の図に関連する説明を下に配置'],
    76: ['図の見出し','図全体の要点','各要素の意味','補足事項'],
    77: repeat('123456','要素@') + ['詳細の見出し','注目範囲の要点','個別の補足説明'],
}
for i in (71,72):
    labels[i] = ['略称','見出し','説明'] + repeat('ABC','段階@ 見出し@ 要点① 要点②')
for i in (73,74):
    labels[i] = ['工程','説明'] + repeat('123','工程@ 要点① 要点②')


def diagram(number):
    if number == 75:
        # A horizontal illustration with no industry-specific objects.
        marks = ''.join(
            f'<circle cx="{80+160*i}" cy="160" r="58" fill="#eef1f7"/>'
            f'<text x="{80+160*i}" y="177" text-anchor="middle" font-size="52" fill="#111111">{letter}</text>'
            for i, letter in enumerate('ABCDEF')
        )
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 320" width="960" height="320"><path d="M80 160H880" stroke="#7e8daf" stroke-width="3"/>{marks}</svg>'.encode()
    else:
        file, names = {
            76: ('process', repeat('123456','要素@') + ['図全体に共通する情報']),
            77: ('detail', repeat('456','要素@') + repeat('456','詳細@')),
        }[number]
        root = etree.parse(ASSETS / f'logistics-{file}.svg')
        for node, name in zip(root.findall('.//{*}text'), names, strict=True):
            node.text = name
        svg = etree.tostring(root)
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg).decode()


def set_label(node, value):
    for child in list(node):
        node.remove(child)
    node.text = value


def annotate(slide, number):
    entry = CATALOG[f'G{number:02d}']
    slide.attrib.pop('data-pattern', None)
    nodes = [e for e in slide.xpath('.//p|.//li') if e.text_content().strip() and e.get('class') != 'footer']
    set_label(nodes.pop(0), entry['layoutName'])
    if number >= 75:
        slide.find('img').set('src', diagram(number))
        nodes = nodes[:-2]  # footer and page number
    if number == 1 or slide.get('data-punch') == 'yes':
        set_label(nodes.pop(0), entry['useCase'])
    # Keep only numeric ticks, bar labels and single-letter point identifiers.
    fields = [e for e in nodes if not re.fullmatch(r'[+-]?\d+(?:%|期)?|Q\d|[A-F]', e.text_content())]
    if len(fields) != len(labels[number]):
        raise ValueError(f'G{number}: expected {len(labels[number])} labels, got {len(fields)}')
    for field, label in zip(fields, labels[number]):
        set_label(field, label)


def build(suffix):
    # Attach the three independently authored illustrations to the reference deck.
    source = ASSETS / f'layout-gallery{suffix}.html'
    compositions = json.loads((ROOT / 'scripts/gallery-compositions.json').read_text())
    extra = compositions['wide' if suffix else 'standard']
    start, end = '<!-- gallery-compositions:start -->', '<!-- gallery-compositions:end -->'
    base = re.sub(f'{start}.*?{end}', '', source.read_text(), flags=re.S)
    illustrations = f"{start}<style>{extra['css']}</style>{extra['html']}{end}"
    source.write_text(base.replace('</body>', illustrations + '</body>'))
    doc = html.parse(source)
    doc.find('.//title').text = 'Business Slides — レイアウトの構造'
    for number, slide in zip(range(1, len(CATALOG)+1), doc.xpath('//section'), strict=True):
        assert slide.get('id') == f'slide-{number}'
        annotate(slide, number)
    doc.write(ASSETS / f'layout-forms{suffix}.html', method='html', encoding='utf-8')


if __name__ == '__main__':
    for suffix in ('', '-wide'):
        build(suffix)
