# Business Slides

普段のチャットでAIと資料の内容や説明の順序を決めてから、Business Slidesを呼び出します。会話で合意した骨子をそのまま指定するか、文章や箇条書きで渡してください。

> $business-slides 先ほど決めた3枚の骨子を、順番と結論を保って16:9のPowerPointにしてください。2枚目は案ごとの費用と効果が対応するように図解してください。

見せ方に希望があれば、[レイアウト見本](assets/gallery.html)の番号と、参考にしたい部分を伝えられます。見本にない構成も依頼できます。

## 画像や図を入れる

Codexでアイコンや線画を作る場合は、SVGでの作成と元ファイルの保存を依頼できます。画像生成機能が使える環境では、利用場面などのイラストも作成できます。どちらも専用の追加スキルは不要です。PowerPointで修正する文字や矢印は、画像と分けて配置するように指定してください。

## Codex Cloudで使う

[環境の作成とセットアッププロンプト](https://github.com/shunsukeaihara/business-slides-skill/blob/main/docs/codex-cloud.md)を参照してください。保存済みの環境を使う場合は、新しいチャットでその環境を選び、合意した骨子を渡します。

## 手元でPowerPointを作る

HTMLの自動検査とPowerPointへの変換には追加ツールを使います。Node.js 22.20以上の環境で、`package.json` があるプロジェクトのフォルダから実行します。新しい作業フォルダでは先に `npm init -y` を実行してください。

```sh
npm install puppeteer@25 dom-to-pptx@2.1.3
npx puppeteer browsers install chrome
npx skills add ./node_modules/dom-to-pptx --skill dom-to-pptx-skill
```

スライドマスターの設定や図形・箇条書きの補正にはPython 3と `lxml` が必要です。Pythonの仮想環境で `python -m pip install lxml` を実行します。変換後はPowerPointやLibreOfficeで表示を確認できます。出力したPDFの文字を原稿と照合する場合は、Popplerの `pdftotext` を使います。

[OS別の導入手順と動作確認](https://github.com/shunsukeaihara/business-slides-skill#追加ツールの導入) · [変換と検証の手順](references/production.md)
