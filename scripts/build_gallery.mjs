/** Build the public index only from the annotated diagrams and layout descriptions. */
import fs from 'node:fs/promises';
import path from 'node:path';
const args={};for(let i=2;i<process.argv.length;i+=2)args[process.argv[i].replace(/^--/,'')]=process.argv[i+1];
if(!args.out)throw Error('--out gallery.html');
const catalog=JSON.parse(await fs.readFile(new URL('./gallery-catalog.json',import.meta.url),'utf8'));
const examples=Object.entries(catalog);
const cats=[...new Set(Object.values(catalog).map(entry=>entry.category))];

async function readForms(suffix){
 const doc=await fs.readFile(new URL(`../skills/business-slides/assets/layout-forms${suffix}.html`,import.meta.url),'utf8');
 const sections=[...doc.matchAll(/<section\b[^>]*>/g)];
 if(sections.length!==examples.length)throw Error('Layout count differs from gallery catalog');
 return sections.map(([tag],i)=>{
  const [galleryId,entry]=examples[i];
  const attr=name=>tag.match(new RegExp(` ${name}="([^"]*)"`))?.[1];
  if(attr('id')!==`slide-${i+1}` || galleryId!==`G${String(i+1).padStart(2,'0')}` || !entry.useCase){
   throw Error(`Misaligned gallery entry for slide ${i+1}: ${galleryId}`);
  }
  const state=galleryId==='G01'?'cover':attr('data-punch');
  const width=attr('data-content-width')==='standard'?'標準幅':'ワイド';
  return {state,width,illustration:attr('class').split(/\s+/).includes('visual-composition')};
 });
}
const forms=await readForms('');
if(JSON.stringify(forms)!==JSON.stringify(await readForms('-wide')))throw Error('Gallery variants disagree');
const e=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const cards=examples.map(([galleryId,{layoutName,useCase,category,use}],i)=>{
 const n=i+1;
 const {state,width,illustration}=forms[i];
 const punchLabel={cover:'表紙',yes:'パンチラインあり',no:'パンチラインなし'}[state];
 if(!punchLabel)throw Error(`Missing punch state for ${galleryId}`);
 const keywords=[galleryId,useCase,layoutName,use,category];
 if(illustration)keywords.push('画像 SVG 図解');
 const prompt=`${galleryId}の「${layoutName}」を参考に、渡した骨子に合わせて図と文章の配置を設計してください。`;
 return `<article id="${e(galleryId)}" data-category="${e(category)}" data-punch="${state}" data-search="${e(keywords.join(' '))}">
  <div class="caption"><div class="meta">${e(galleryId)} · ${e(category)} · ${width} · ${punchLabel}</div>
  <h2>${e(useCase)}<span>${e(layoutName)}</span></h2></div>
  <a class="preview" href="layout-forms.html#slide-${n}" data-index="${n}" target="_blank"><img loading="lazy" src="gallery-thumbs/standard-${n}.webp" alt="${e(layoutName)}の見本" width="520" height="360"></a>
  <div class="description"><p>${e(use)}</p>
  <details><summary>依頼文の例</summary><pre>${e(prompt)}</pre><button class="copy" type="button">依頼文をコピー</button></details></div></article>`;
}).join('');
const html=`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Business Slides — Layout Gallery</title><style>
*{box-sizing:border-box}body{margin:0;background:#f1f2f4;color:#111;font-family:Arial,'Hiragino Kaku Gothic ProN','Yu Gothic',sans-serif}header{background:white;padding:32px 4vw 24px;border-bottom:1px solid #d3d6dc}h1{font-size:30px;margin:0 0 14px}header p{margin:8px 0;line-height:1.8;max-width:1000px}.controls{position:sticky;top:0;z-index:1;background:#fff;padding:16px 4vw;display:flex;gap:14px;flex-wrap:wrap;border-bottom:1px solid #d3d6dc;align-items:center}input,select,button{font:inherit;background:white;border:1px solid #b7bdc7;padding:10px 12px;border-radius:0}input{min-width:260px;flex:1}button{cursor:pointer}a{color:inherit}#count{font-size:14px;white-space:nowrap}.grid{max-width:1800px;margin:auto;padding:28px 4vw;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:26px}article{scroll-margin-top:100px;background:white;border:1px solid #d3d6dc;min-width:0}article[hidden]{display:none}.preview{display:block;border-top:1px solid #e4e7ed;border-bottom:1px solid #e4e7ed}.preview img{display:block;width:100%;height:auto}.caption{padding:18px 20px 0}.description{padding:0 20px 16px}.meta{font-size:12px;color:inherit}h2{font-size:19px;text-wrap:balance;line-height:1.5;margin:12px 0}h2 span{display:block;font-size:16px;font-weight:400;margin-top:6px}.description p{text-wrap:pretty}p{font-size:15px;line-height:1.8}summary{font-size:13px;cursor:pointer;text-decoration:underline}pre{max-height:300px;overflow:auto;font-size:12px;white-space:pre-wrap;word-break:break-word;background:#f1f2f4;padding:14px}.copy{font-size:12px}footer{padding:24px 4vw;font-size:13px;color:inherit}.empty{padding:30px;display:none}
@media(max-width:620px){header{padding:20px 4vw 10px}h1{font-size:22px}.controls{gap:8px;padding:10px 4vw;position:static}input{min-width:0;flex:1 0 100%}select{font-size:14px;padding:8px}h2{font-size:18px}}
</style><header><h1>Business Slides — レイアウト・チャート集</h1><p>${examples.length}例から、伝えたい内容に合う図表を探せます。用途やキーワードで絞り込み、画像をクリックして原寸で確認してください。</p><p>依頼例：「G04を参考に、左に一覧、右に選んだ項目の詳細を置いてください」。数値は図の読み方を示すための例です。</p><p><a href="https://shunsukeaihara.github.io/business-slides-skill/business-slides.zip" download>スキルZIPをダウンロード</a> · PPTX変換用のdom-to-pptxは別途必要です。</p></header><div class="controls"><input id="search" type="search" placeholder="番号・用途・形式を検索" aria-label="検索"><select id="category" aria-label="用途"><option value="">すべての用途</option>${cats.map(c=>`<option>${e(c)}</option>`).join('')}</select><select id="punch-filter" aria-label="パンチライン"><option value="">パンチライン：すべて</option><option value="yes">あり</option><option value="no">なし</option></select><select id="ratio" aria-label="画面比率"><option value="standard">13:9</option><option value="wide">16:9</option></select><span id="count"></span></div><main class="grid">${cards}</main><p class="empty" id="empty">該当する見本がありません。検索語や用途を変更してください。</p><footer>各見本は情報の関係や配置を示しています。項目数や幅は内容に合わせて調整できます。</footer><script>
const search=document.querySelector('#search'),category=document.querySelector('#category'),ratio=document.querySelector('#ratio'),punchFilter=document.querySelector('#punch-filter'),cards=[...document.querySelectorAll('article')];
function update(){let count=0;for(const card of cards){const visible=(!punchFilter.value||card.dataset.punch===punchFilter.value)&&(!category.value||card.dataset.category===category.value)&&card.dataset.search.toLowerCase().includes(search.value.trim().toLowerCase());card.hidden=!visible;if(visible)count++;const link=card.querySelector('.preview'),img=link.querySelector('img'),n=link.dataset.index;if(n){link.href=(ratio.value==='wide'?'layout-forms-wide.html':'layout-forms.html')+'#slide-'+n;img.src='gallery-thumbs/'+ratio.value+'-'+n+'.webp';img.width=ratio.value==='wide'?640:520;img.height=360;}}document.querySelector('#count').textContent=count+' / '+cards.length+'件';document.querySelector('#empty').style.display=count?'none':'block';}
punchFilter.addEventListener('change',update);search.addEventListener('input',update);category.addEventListener('change',update);ratio.addEventListener('change',update);update();
document.querySelectorAll('.copy').forEach(b=>b.onclick=async()=>{const value=b.previousElementSibling.textContent;try{await navigator.clipboard.writeText(value);b.textContent='コピーしました';}catch{const range=document.createRange();range.selectNodeContents(b.previousElementSibling);const selection=getSelection();selection.removeAllRanges();selection.addRange(range);b.textContent='選択しました。コピーしてください';}});
</script></html>`;
await fs.mkdir(path.dirname(path.resolve(args.out)),{recursive:true});await fs.writeFile(args.out,html);console.log(JSON.stringify({gallery:args.out,examples:examples.length}));
