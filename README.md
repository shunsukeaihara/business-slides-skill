# Business Slides

内容と構成が決まった骨子を、図表を使ったHTMLや編集可能なPowerPointに仕上げるAIスキルです。各ページで伝えたいことに合わせて、図解と文章の配置を設計します。

[Codex Cloudで使う](docs/codex-cloud.md) · [導入方法](#導入方法) · [画像とSVGの使い分け](#画像とsvgの使い分け) · [77の図表・レイアウト見本を見る](https://shunsukeaihara.github.io/business-slides-skill/) · [スキルのZIPをダウンロード](https://shunsukeaihara.github.io/business-slides-skill/business-slides.zip)

## 使い方

**まず、普段のチャットでAIと資料の中身を決めます。** 誰に何を伝えるか、どの根拠を使うか、どんな順番で説明するかを話し合います。議事録や集計表から始める場合も、この段階で結論や未確定の点を確認しておくと、スライドに残したい内容が明確になります。

**骨子が固まったら、Business Slidesを呼び出します。** 同じ会話で決めた内容をそのまま指定できます。別の会話から渡す場合は、文章や箇条書きで十分です。ページ数、比率、会社の書式に指定があれば添えてください。

### 会話で決めた内容をPowerPointにする

> $business-slides 先ほど決めた役員会向けの5枚を、順番と結論を保って16:9のPowerPointにしてください。3枚目は地域別の売上と前年実績を比較できる図にし、対象期間と単位を入れてください。

### 手元の骨子から、その資料に合う図を作る

> 新拠点の開設までに、設備の搬入と採用を並行して進めます。両方が完了したら研修を始めます。搬入だけが遅れた場合は既存拠点で研修できます。この例外も含めて、開始条件が一目で分かる1枚を作ってください。

骨子は文章や箇条書きのまま渡せます。この例なら、並行して進む二つの作業を研修の開始点で合流させ、搬入遅延時の別経路を添えます。項目の数、説明の長さ、重要な例外に応じて、ページごとに配置や図を組み立てます。

### 見本を参考にHTMLで確認する

> ギャラリーのG04を参考に、左に施策の全体像、右に優先施策の詳細を置いてください。まず1ページ分のHTMLとプレビュー画像を見たいです。

[ギャラリー](https://shunsukeaihara.github.io/business-slides-skill/)では用途で検索し、13:9と16:9の見え方を比較できます。カードの見出しには「複数の項目の大小と順位を比べる」といった用途と、それに合う「横棒グラフ」などのレイアウト名が並びます。各図の「対象A」「条件」などは配置を説明するラベルです。77例にない構成も依頼できます。

### 会社のテンプレートを次回も使う

> 添付のPOTXから、配色、書体、余白、ロゴ、表紙を取り込んでください。確認用のページを見ながら調整し、次回も使える設定と素材をまとめてください。

既存のPPTXやPOTXを参考に、スキルで再利用できる「会社マスター」を作ります。PowerPoint固有のテーマやアニメーションなどは完全には移植できません。次回は受け取ったマスター一式を指定してください。会社指定がない場合はロゴなしの汎用書式を使えます。

## 画像とSVGの使い分け

Codexには、**何を見せたいか、PowerPointでどこを直したいか**を伝えると、用途に合わせて素材を作れます。SVGはCodexがコードで直接作成できます。イラストや写真風の素材には、利用中のCodexに画像生成機能があればそれを使えます。どちらも専用の追加スキルは不要です。

| 見せたいもの | おすすめの作り方 |
|---|---|
| 手順や役割を表すアイコン、線画 | SVGで描き、線幅や大きさを揃える。あとから修正できるよう元の `.svg` も受け取る |
| サービスの利用場面、完成イメージ | 画像生成で文字のないイラストを作る。実物を正確に示す場合は手元の写真や図面を渡す |
| 数値グラフ、条件分岐、担当者名 | 提供データから図形と文字を配置する。PowerPointで変更する部分は個別に編集できるよう依頼する |

たとえば、研修の案内資料なら次のように依頼できます。

> 研修初日の受付、座学、実習を表すアイコンを、線幅を揃えたSVGで3点作ってください。工程名と時刻はPowerPointで変更できるようにし、元のSVGもください。

> 表紙の右半分に、新入社員が先輩から機器の操作を教わる場面のイラストを生成してください。文字やロゴは入れず、左半分にタイトルと開催日を置いてください。

画像生成機能が使えない場合は、手元の画像を添付するか、簡単な図ならSVGでの作成を依頼できます。SVGもPowerPointへの変換時に1枚の画像になることがあります。図中の文字や矢印を1つずつ直したい場合は、PowerPointのテキストと図形での作成を指定してください。

## 導入方法

### Codex Cloudで使う

[Codex Cloudの利用ガイド](docs/codex-cloud.md)に沿って制作用の環境を作り、[セットアッププロンプト](docs/codex-cloud-setup.txt)の全文をセットアップチャットに貼り付けます。日本語のサンプル3枚をPPTXとPDFで確認して環境を保存すると、次回からはその環境を選んで骨子を渡せます。手元のPCへのツールのインストールは不要です。

### 手元のCodex・Claude Codeで使う

[Node.js](https://nodejs.org/ja/download) 22.20以上（npm・npxを含む）と[Git](https://git-scm.com/downloads)を用意し、資料を作るプロジェクトのフォルダで実行します。

```sh
npx skills add shunsukeaihara/business-slides-skill
```

[skills CLI](https://github.com/vercel-labs/skills) の選択画面が出たら利用先を選びます。全プロジェクトで使う場合は `npx skills add` のコマンド末尾に `-g` を付けます。

導入後は新しい会話を開き、Codexでは `$business-slides`、Claude Codeでは `/business-slides` に続けて依頼を書きます。

### ZIPで登録する

[スキルのZIP](https://shunsukeaihara.github.io/business-slides-skill/business-slides.zip) をダウンロードします。ClaudeのWeb版では「Customize → Skills → ＋ → Create skill → Upload a skill」からZIPを登録します。

手動で導入する場合は、解凍した `business-slides` フォルダをCodexなら `~/.agents/skills/`、Claude Codeなら `~/.claude/skills/` に置きます。

## 追加ツールの導入

手動で環境を用意する場合は、HTMLの自動検査から順に進めます。スキルを `-g` で登録した場合も、以下のツールは資料を作るプロジェクトに導入します。

`package.json` があるフォルダで以下のコマンドを実行します。**新しい作業フォルダで始める場合**は、最初に `npm init -y` を実行して `package.json` を作ってください。

### 1. HTMLの自動検査

完成したHTMLを見るだけならブラウザで開けます。各ページの画像出力や、文字のはみ出し・配置の検査にはPuppeteerとChromeを使います。

```sh
npm install puppeteer@25
npx puppeteer browsers install chrome
```

### 2. PowerPointへの変換

[dom-to-pptx](https://github.com/atharva9167j/dom-to-pptx) は変換ツールです。2行目で、同じパッケージに付属する変換・検証用の `dom-to-pptx-skill` を登録します。Business Slidesと同じエージェントを選んでください。

```sh
npm install dom-to-pptx@2.1.3
npx skills add ./node_modules/dom-to-pptx --skill dom-to-pptx-skill
```

### 3. PowerPointのスライドマスターと編集用の図形の作成

[Python 3](https://www.python.org/downloads/) と `lxml` を使います。以下は専用の仮想環境を作る手順です。既存のPPTX・POTXから会社の書式を調べるだけなら、Python 3の標準ライブラリで実行できます。

**macOS・Linux**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install lxml
```

**Windows（PowerShell）**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install lxml
```

新しいターミナルで作業するときは、macOS・Linuxでは再度 `. .venv/bin/activate` を実行します。Windowsでは `.\.venv\Scripts\python.exe` をPythonの実行ファイルに指定します。

### 4. PowerPointの表示確認

PowerPointまたは[LibreOffice Impress](https://www.libreoffice.org/download/download-libreoffice/)で変換後のファイルを開きます。日本語の改行や文字幅を揃えるには、作成側と閲覧側に同じフォントを用意します。指定がなければ[Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP)を利用できます。

<details>
<summary>Linuxで全ページの確認画像を作る場合</summary>

Ubuntu・Debianでは、次のコマンドでLibreOffice、PDFを画像化するPoppler、日本語フォントを導入できます。仮想環境を作成できない場合は `python3-venv` も導入してください。

```sh
sudo apt install libreoffice-impress poppler-utils fonts-noto-cjk
soffice --headless --convert-to pdf slides.pptx
pdftoppm -png slides.pdf slide
```

Popplerに含まれる `pdftotext` は、変換後の文字の欠落を調べるときにも使います。`slides.pptx` は作成したファイル名に置き換えてください。出力した画像で文字切れや図の位置を確認できます。

</details>

### 動作確認

`npx skills list` で `business-slides` と `dom-to-pptx-skill` の登録を確認します。全プロジェクト向けに登録した場合は `npx skills list -g` を使います。`npx dom-to-pptx export --help` で変換コマンドの使い方が表示されたら、新しい会話で次の依頼を試してください。

> 受付・座学・実習の順に進む研修を、1枚のPowerPointにしてください。工程名は編集できる文字にし、変換後の表示を確認して、プレビュー画像も添えてください。

問題があれば、[変換と検証の手順](skills/business-slides/references/production.md)で各段階のコマンドを確認できます。

## 受け取った資料を編集するとき

- **共通書式** はPowerPointの「表示」→「スライド マスター」で変更できます。標準の出力ではフッターのロゴや罫線は親マスターに、タイトルやパンチラインの位置と書式は各レイアウトにまとまります。ページ番号はスライドの順序に連動します。
- **PowerPoint** の本文や箇条書きは編集できます。見本のチャートは図形で構成され、Excelのデータとは連動しません。画像として配置した図の内部を編集したい場合は、図形での作成や元のSVGなども依頼してください。
- **HTML** は画像などの付属ファイルと一緒に保存してください。
- **会社マスター** は設定とロゴなどをまとめて管理してください。指定書体が閲覧環境にない場合、改行や文字の収まりが変わることがあります。
