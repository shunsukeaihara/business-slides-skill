import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {parseArgs} from 'node:util';
import {loadMaster,frameSlides} from './master.mjs';

const options = Object.fromEntries(['html','out','modules-dir','browser','master','aspect','write-html']
  .map(name=>[name,{type:'string'}]));
options['sample-logo'] = {type:'boolean'};
const {values:args} = parseArgs({options});
if (!args.html || !args.out) throw Error('Usage: node inspect_html.mjs --html source.html --out qa [--write-html deck.html --aspect 16:9] [--master master.json] [--sample-logo] [--modules-dir node_modules] [--browser chrome]');
const output = args['write-html'];
if (output && path.dirname(path.resolve(output))!==path.dirname(path.resolve(args.html)))
  throw Error('Keep generated HTML next to source HTML to preserve relative asset paths.');
const require = createRequire(args['modules-dir'] ? path.join(path.resolve(args['modules-dir']),'_slide_loader.cjs') : import.meta.url);
const browser = await require('puppeteer').launch({headless:true,...(args.browser && {executablePath:args.browser})});
try {
  const page = await browser.newPage();
  async function open(file) {
    await page.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'networkidle0'});
    await page.evaluate(()=>document.fonts.ready);
  }
  await page.setViewport({width:1340,height:800,deviceScaleFactor:1});
  await open(args.html);
  const managed = output || args.master || args.aspect || args['sample-logo'] ||
    await page.evaluate(()=>!!document.querySelector('[data-master],body[data-slide-aspect]'));
  const config = managed ? await loadMaster(args) : null;
  if (output) {
    if (await page.$('script')) throw Error('Use static HTML for --write-html. Render dynamic content before applying the master.');
    const {issues} = await page.evaluate(frameSlides,config);
    if (issues.length) throw Error(JSON.stringify(issues));
    await fs.writeFile(output,await page.content(),{flag:'wx'});
    await open(output);
  }
  const width = await page.evaluate(()=>Math.ceil(document.querySelector('.slide')?.getBoundingClientRect().width||1040));
  await page.setViewport({width:width+60,height:800,deviceScaleFactor:1});
  await page.evaluate(()=>document.fonts.ready);
  await page.addScriptTag({path:fileURLToPath(new URL('../assets/slide-layout.js',import.meta.url))});
  const manifest = await page.evaluate(()=>window.slideCollect());
  if (managed) {
    const {frames,issues,review} = await page.evaluate(frameSlides,{...config,apply:false});
    manifest.master = config.master;
    manifest.frames = frames;
    manifest.review = review;
    manifest.issues.push(...issues);
  }
  await fs.mkdir(args.out,{recursive:true});
  await fs.writeFile(path.join(args.out,'layout.json'),JSON.stringify(manifest,null,2));
  for (const [i,slide] of (await page.$$('.slide')).entries())
    await slide.screenshot({path:path.join(args.out,'slide-'+(i+1)+'.png')});
  console.log(JSON.stringify({slides:manifest.slideCount,master:manifest.master?.name,
    containers:manifest.boxes.length,textColors:manifest.textColors.map(entry=>entry.color),review:manifest.review,issues:manifest.issues}));
  if (manifest.issues.length) process.exitCode=1;
} finally { await browser.close(); }
