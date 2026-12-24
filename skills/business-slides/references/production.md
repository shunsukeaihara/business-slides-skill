# HTML制作・PPTX編集構造・検証

## 必要な環境

以下の例では `SKILL_DIR` をスキルの場所、`WORK_DIR` を案件ごとの新しい作業先に置き換える。パスに空白があれば引用符で囲む。[追加ツールの導入手順](../README.md)に沿ってインストールした場合は、`node_modules` のあるプロジェクトでコマンドを実行する。`python3` は `lxml` を導入した仮想環境のPythonに読み替える（macOS・Linuxでは `.venv/bin/python`、Windowsでは `.\.venv\Scripts\python.exe`）。

- HTMLは作業先に直接記述する。自動検査ではNode.js、Puppeteerとブラウザを使う。HTMLだけの依頼は表示確認までで完了する。
- PPTXが必要な場合は `dom-to-pptx-skill` を読み、変換CLIとブラウザ、最終PPTXの描画環境を確認する。構造補正にはPython 3とlxmlを使う。変換側の一般的なデザイン推奨より、指定のマスターと資料の書式を優先する。
- 必要なツールが利用できなければ、利用可能な形式で進め、不足している機能を説明する。追加導入は許可された範囲で行う。

## 本文と共通書式を分ける

作業先の `source.html` に、合意した骨子の順に `section.slide` を書く。表紙がある場合だけそのページに `data-cover` を付ける。1ページの図解など、本文から始めてもよい。

各ページ直下の `p[data-master="title"]` に題名を、必要なときだけ `p[data-master="punch"]` に表紙の副題または本文のパンチラインを書く。どちらもプレーンテキストにする。共通部分のスタイルや罫線、ロゴ、ページ番号は生成処理に任せる。本文は骨子ごとにHTML・CSSを直接設計する。

```html
<!doctype html>
<html lang="ja">
<meta charset="utf-8">
<style>
  * { box-sizing: border-box }
  body, p { margin: 0 }
  .slide { margin: 0 auto 12px }
  .process { position: absolute; left: 60px; top: 200px; width: 900px }
</style>
<body>
  <section class="slide" data-cover>
    <p data-master="title">新拠点の開設計画</p>
  </section>
  <section class="slide">
    <p data-master="title">研修の開始条件</p>
    <p data-master="punch">設備の搬入が遅れた場合は、既存拠点で研修を始めます。</p>
    <div class="process"><p>通常は設備の搬入と採用の両方が完了した時点で開始します。</p></div>
  </section>
</body>
</html>
```

- 本文の外枠は [マスター](masters.md) の左右余白の内側に置く。上端は `layout.bodyY`、パンチラインがある場合は `layout.bodyPunchY`、下端は `layout.bodyBottom`。汎用版では上端122pxまたは158px、下端666px。直下の本文要素はこの範囲に置き、内部ではGrid、Flexbox、絶対配置などを自由に使える。
- 本文にはマスターの英日書体・本文色が継承される。図の大きさや位置は資料の数値・関係から決める。画像は作業先からの相対パスで指定する。計算やMermaid等の描画は先に済ませ、スクリプトを含まない静的HTMLを用意する。
- 説明順や指定枚数を保つ。図解のための新しい数値や結論を足さない。

## PowerPointでの編集単位

- `.slide` は13:9なら1040×720px、16:9なら1280×720px。座標・寸法を明示する。
- 通常の文字箱は `.box` と `data-slide-native="box"`。文字を直接の子`p`として持つ。
- 箇条書きは `data-slide-native="list"` の領域内に1つの`ul`と複数の`li`を置く。
- リストを箱に入れる場合は、箱とリストを入れ子の別マーカーにせず、外側の箱だけをマークする。
- 異なるサイズ・揃えの独立要素を重ねる矢羽などは、この単純コンテナのマーカーを付けず個別配置する。
- 構造補正の対象は単純な`p`または1階層のリスト。画像・アイコン・ネストしたリスト・複雑なインライン書式を含めない。その場合は編集要件を保った個別実装と検証を行う。
- 日本語書体はマスターの `fonts.japanese` から設定する。代替が必要なら作業用マスターで使用可能なフォントに変更して再生成し、変更を報告する。

## マスターを反映し、HTMLを検査する

```sh
node SKILL_DIR/scripts/inspect_html.mjs --html WORK_DIR/source.html --write-html WORK_DIR/deck.html --aspect 16:9 --out WORK_DIR/qa --modules-dir node_modules
```

- `--aspect` は `16:9` または `13:9`。会社指定なら `--master PATH_TO_MASTER/master.json` を追加する。汎用マスターは既定でロゴなし。仮ロゴの指定があるときは `--sample-logo` を付ける。ロゴはHTMLに埋め込む。
- `--write-html` は原稿と同じディレクトリの新規ファイルを指定する。既存ファイルは上書きしない。修正時は原稿を直し、新しいファイル名で出力する。変換には必ずこの生成済みHTMLを使う。`--browser PATH_TO_CHROME` でブラウザを指定できる。
- 生成後のHTMLを再検査する場合は `--html WORK_DIR/deck.html` に切り替え、`--write-html` だけを外す。会社指定や仮ロゴのオプションは維持する。従来のマーカーのないHTMLも単独で検査できるが、共通書式の検査とPowerPointマスターの生成には上記の手順を使う。
- `qa/layout.json` の `issues` は解消する。`master-mismatch` は該当ページ・部位・属性と期待値を確認する。位置や書式を上書きするCSS、本文のはみ出し、ロゴの不足を直す。`review` は本文の色やサイズの要確認箇所。`textColors` と合わせて、ユーザー指定や濃い背景での白抜きなどの理由があるか確かめる。全ページのPNGで読み順、重なり、画像内の文字も確認する。

## PPTXの変換と構造補正

`dom-to-pptx-skill` の検証後にHTMLと同じ比率で出力する。16:9の例を示す。

```sh
npx dom-to-pptx export WORK_DIR/deck.html --output WORK_DIR/raw.pptx --width 13.333333333333 --height 7.5 --bw 1280 --bh 720 --no-pseudo
```

13:9では `--width 10.833333333333 --height 7.5 --bw 1040 --bh 720` を指定する。補正処理はHTMLの寸法とPPTXの実寸の一致を検査する。

本文に補正対象の箱がない場合も、次のコマンドで共通書式をPowerPointに反映する。`data-slide-shape="chevron"` の背景はPowerPointの矢羽図形に変換される。

```sh
python3 SKILL_DIR/scripts/normalize_pptx.py --input WORK_DIR/raw.pptx --layout WORK_DIR/qa/layout.json --output WORK_DIR/editable.pptx
```

フッター罫線・ロゴ・共通文言は親マスターに置く。表紙、本文、パンチラインの有無に応じて使用したレイアウトを作る。タイトルと副題・パンチラインはプレースホルダー、ページ番号は自動フィールドになる。本文は各スライドに保持し、HTMLとPPTXの文字を照合する。

通常の箱は1図形＋内部テキスト、リストは1テキスト要素＋箇条書き段落になる。余白・揃え・行間も設定する。マークされていない矢羽や画像は触らない。出力先が存在する場合は停止する。ユーザーが上書きを許可した対象だけ`--overwrite`を使う。

内容や幾何が曖昧な場合は誤ったオブジェクト削除を避けるため停止する。マーカーの範囲やHTMLを修正して再出力し、検査を無効化して通さない。補正後のPPTXが最終検証の対象となる。

## 最終PPTXの検証

最終PPTXからPDFを書き出せる場合は、Popplerの `pdftotext` を使って描画後の文字も照合する。次はLibreOfficeの例。

```sh
soffice --headless --convert-to pdf --outdir WORK_DIR WORK_DIR/editable.pptx
python3 SKILL_DIR/scripts/verify_text.py --layout WORK_DIR/qa/layout.json --pptx WORK_DIR/editable.pptx --pdf WORK_DIR/editable.pdf
pdftoppm -png WORK_DIR/editable.pdf WORK_DIR/qa/pptx
```

文字照合は空白や改行を除き、正規化した各文字の出現回数をページ単位で比較する。`missing` と `extra` があれば該当ページの文字・フォント・抽出結果を調べる。文字の並び替え、画像やSVG内の文字、隠れた文字の判定には目視確認が必要。PowerPointでは「表示」→「スライド マスター」で共通部分とレイアウトを確認する。

利用可能なPowerPoint描画環境、LibreOffice経由のPDF、またはプレゼンテーション描画ライブラリで全ページを画像化する。HTMLのスクリーンショットをPPTX検証の代わりにしない。SVGの矢羽・三角形・線が欠ける、折れ線が点からずれる等の差があれば、別の描画環境で原因を切り分ける。出力側の欠落ならネイティブ図形や線で置き換えて再検証する。描画器側の制約を含め、未解消の差がある出力を検証済みとして渡さない。

- 中央配置：依頼された比率ごとに、文字と図形の見える両端を基準に左右の余白を確認する。
- 見た目：切れ・重なり・短い最終行・改行・中央揃え・箱間余白・見出し線・フッターを確認。
- 編集構造：通常の箱は内部テキストと余白を持つ単一図形。記号だけのテキストはなく、箇条書きは`a:buChar`等の段落属性。画像化した本文や文字列に埋めた疑似記号ではない。
- 変換の保持：補正していない図・画像・矢羽・リンク等が失われていない。
- 内容：資料固有の情報が正確で、例示データが実績に見えない。出典や条件が必要なら対象図表の近くへ。
- 仕様：指定の比率、表紙と本文の書式、タイトル線と本文の幅、フッターを確認する。発表者ノートは既定では付けない。

修正したら影響ページを再確認する。構造補正を再実行する場合は、最新HTMLからの元出力と対応する最新`layout.json`を使う。異なる版の幾何情報を混ぜない。

## 塗りつぶしの鏃

`data-slide-shape="polygon"` と `data-points="[[0,0],[100,0],[50,100]]"` のような百分率座標を指定した塗り図形は、`slide-layout.js`で収集し、`normalize_pptx.py`で編集可能な自由形状へ補正できる。HTMLでは同じ座標の`clip-path:polygon(...)`を使い、変換後も線と同色で塗られた鏃が残ることを画像で確認する。

## SVG・Mermaid・生成画像を使う場合

アイコンや線画はSVGを直接記述できる。利用場面のイラストは、利用環境の画像生成機能で、配置先の縦横比に合わせて文字なしで生成する。商品の外観や画面を正確に示す場合は提供された写真やスクリーンショットを使う。素材は案件の作業先に保存し、HTMLから相対パスで参照する。

MermaidはHTMLにソース文字列を置くだけで済ませず、対応する描画環境で描画してから配置する。ブラウザでフォント・画像・図の描画が完了していることを確認してから変換する。

本文の説明文や箇条書きは、図の画像へ焼き込まず、HTMLのテキストとして配置し、PPTXでも編集できるようにする。SVGやMermaidの図全体が画像オブジェクトとして保持される場合、内部要素まで編集可能とは説明しない。図のソースを成果物と一緒に保存し、要素ごとの編集が必要な図はネイティブ図形・文字で制作する。高解像度の画像への変換は、描画互換性を確保するために必要な場合に限定する。

最終PPTXで図の欠落・線・鏃・日本語フォント・ラベル・縦横比を確認する。HTML上で正しく見えただけで完了としない。素材を外部参照する場合は、納品時にも参照が切れないよう素材を同梱する。
