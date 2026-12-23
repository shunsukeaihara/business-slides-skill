# Business Slides

骨子やメモと一緒に、読み手、伝えたいこと、希望の成果物を指定してください。

> 添付の企画メモをもとに、経営会議で判断してほしい点を整理し、3枚の構成案を作ってください。

見せ方に希望があれば、[レイアウト見本](assets/gallery.html)の番号と、参考にしたい部分を伝えられます。見本にない構成も依頼できます。

## 画像や図を入れる

Codexでアイコンや線画を作る場合は、SVGでの作成と元ファイルの保存を依頼できます。画像生成機能が使える環境では、利用場面などのイラストも作成できます。どちらも専用の追加スキルは不要です。PowerPointで修正する文字や矢印は、画像と分けて配置するように指定してください。

## PowerPointを作る

HTMLの自動検査とPowerPointへの変換には追加ツールを使います。Node.js 22.20以上の環境で、`package.json` があるプロジェクトのフォルダから実行します。新しい作業フォルダでは先に `npm init -y` を実行してください。

```sh
npm install puppeteer@25 dom-to-pptx@2.1.3
npx puppeteer browsers install chrome
npx skills add ./node_modules/dom-to-pptx --skill dom-to-pptx-skill
```

図形・箇条書きの補正にはPython 3と `lxml` が必要です。Pythonの仮想環境で `python -m pip install lxml` を実行します。変換後はPowerPointやLibreOfficeで表示を確認できます。

[OS別の導入手順と動作確認](https://github.com/shunsukeaihara/business-slides-skill#追加ツールの導入) · [変換と検証の手順](references/production.md)
