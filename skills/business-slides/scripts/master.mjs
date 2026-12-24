import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const neutral = fileURLToPath(new URL('../masters/neutral/master.json', import.meta.url));

export async function loadMaster(args) {
  const filename = path.resolve(args.master || neutral);
  const master = JSON.parse(await fs.readFile(filename, 'utf8'));
  const logos = {};
  for (const role of ['coverLogo', 'footerLogo']) {
    const name = master.brand[role];
    if (!name || (master.id === 'neutral' && !args['sample-logo'])) continue;
    const mime = {'.png':'png', '.jpg':'jpeg', '.jpeg':'jpeg', '.svg':'svg+xml'}[path.extname(name).toLowerCase()];
    if (!mime) throw Error('Unsupported logo format: ' + name);
    const bytes = await fs.readFile(path.resolve(path.dirname(filename), name));
    logos[role] = 'data:image/' + mime + ';base64,' + bytes.toString('base64');
  }
  return {master, logos, aspect:args.aspect, apply:!!args['write-html']};
}

// Runs in Chromium. Only the page frame is generated. Body content stays in the author's DOM.
export function frameSlides({master, logos, aspect, apply}) {
  const {cover:c, layout:l, type:t, brand:b, fonts, colors} = master;
  const pages = [...document.querySelectorAll('.slide')];
  const issues = [], frames = [], review = [];
  const ratio = aspect || document.body.dataset.slideAspect || '16:9';
  const profile = master.profiles[ratio];
  if (!profile) throw Error('Missing master profile: ' + ratio);
  const {width:w, height:h} = profile;
  const x = profile.marginX ?? l.marginX, width = w - 2*x;
  const family = [fonts.latin,fonts.japanese,...fonts.fallback]
    .map(f => f === 'sans-serif' ? f : JSON.stringify(f)).join(', ');
  const base = {position:'relative', width:w+'px', height:h+'px', overflow:'hidden',
    boxSizing:'border-box', backgroundColor:colors.background, color:colors.text,
    fontFamily:family, fontSize:t.body+'px'};
  if (apply) {
    document.body.dataset.slideAspect = ratio;
    document.body.dataset.slideJapaneseFont = fonts.japanese;
  }
  // Let the browser canonicalize colors, font names and CSS shorthands.
  const probe = document.createElement('div');
  document.body.append(probe);
  pages.forEach((slide,index) => {
    const cover = slide.hasAttribute('data-cover');
    const hasPunch = !!slide.querySelector(':scope > [data-master="punch"]');
    const fields = [];
    const problem = (role,property,expected,actual) =>
      issues.push({slide:index+1,problem:'master-mismatch',role,property,expected,actual});
    if (apply) slide.dataset.slidePunch = hasPunch ? 'yes' : 'no';
    else if (slide.dataset.slidePunch !== (hasPunch ? 'yes' : 'no'))
      problem('punch','presence',slide.dataset.slidePunch,hasPunch);
    const field = (role,box,options) => fields.push({role,box,...options});
    const label = (role,box,size,text,align='left') =>
      field(role,box,{kind:'text',size,text,align,bold:cover && role==='title',
        color:cover && role==='title' ? colors.coverText : colors.text,
        lineHeight:size * (!cover && role==='title' ? 1.4 : 1.5)});
    const logo = (role,box) => { if (logos[role]) field(role,box,{kind:'image'}); };
    if (cover) {
      logo('coverLogo',[w-c.logoRight-c.logoWidth,c.logoY,c.logoWidth,c.logoHeight]);
      field('divider',[c.dividerLeft,c.dividerY,w-c.dividerLeft-c.dividerRight,1],{kind:'line',color:colors.line});
      const tw = w-c.titleLeft-c.titleRight;
      label('title',[c.titleLeft,c.titleY,tw,c.titleHeight],t.cover);
      if (hasPunch) label('punch',[c.titleLeft,c.subtitleY,tw,c.subtitleHeight],t.punch);
    } else {
      label('title',[x,l.titleY,width,l.titleHeight],t.title);
      field('rule',[x,l.ruleY,width,1],{kind:'line',color:colors.rule});
      if (hasPunch) label('punch',[x,l.punchY,width,l.bodyPunchY-l.punchY],t.punch);
    }
    field('footerLine',[x,l.footerY,width,1],{kind:'line',color:colors.footerLine});
    if (b.confidential) label('confidential',[x,l.footerTextY,width/3,18],t.footer,b.confidential);
    logo('footerLogo',[(w-b.footerLogoWidth)/2,b.footerLogoY,b.footerLogoWidth,b.footerLogoHeight]);
    if (b.showPageNumber) label('number',[w-x-40,l.footerTextY,40,18],t.footer,String(index+1),'right');

    function setOrCheck(el,role,styles) {
      if (apply) { Object.assign(el.style,styles); return; }
      probe.style.cssText = '';
      Object.assign(probe.style,styles);
      const actual = getComputedStyle(el), expected = getComputedStyle(probe);
      for (const key of Object.keys(styles)) {
        if (key==='left' || key==='top' || key==='width' || key==='height') continue;
        if (actual[key]!==expected[key]) problem(role,key,expected[key],actual[key]);
      }
      if (actual.visibility!=='visible' || +actual.opacity!==1 || !el.getClientRects().length)
        problem(role,'visibility','visible','hidden or translucent');
    }
    setOrCheck(slide,'slide',base);
    const sr = slide.getBoundingClientRect();
    if (!apply && (sr.width!==w || sr.height!==h)) problem('slide','size',[w,h],[sr.width,sr.height]);
    for (const node of slide.querySelectorAll('[data-master]')) {
      if (node.parentElement!==slide || !fields.some(f=>f.role===node.dataset.master))
        problem(node.dataset.master,'element','known direct child','unexpected');
    }
    for (const f of fields) {
      const {role,box,kind} = f;
      const elements = slide.querySelectorAll(':scope > [data-master="'+role+'"]');
      const source = role==='title' || role==='punch';
      const tag = {text:'p',image:'img',line:'div'}[kind];
      let el = elements[0];
      if (apply && !source && !el) {
        el = document.createElement(tag);
        el.dataset.master = role;
        slide.append(el);
      }
      if (!el || elements.length>1 || el.localName!==tag || el.childElementCount) {
        problem(role,'element','one plain '+tag,elements.length); continue;
      }
      const [left,top,bw,bh] = box;
      const styles = {position:'absolute',boxSizing:'border-box',margin:'0px',padding:'0px',
        borderWidth:'0px',transform:'none',left:left+'px',top:top+'px',width:bw+'px',height:bh+'px'};
      if (kind==='text') {
        if (source) f.text = el.textContent.trim();
        if (!f.text) problem(role,'text','nonempty','');
        if (apply) el.textContent = f.text;
        else if (el.textContent!==f.text) problem(role,'text',f.text,el.textContent);
        Object.assign(styles,{fontFamily:family,fontSize:f.size+'px',fontWeight:f.bold?'600':'400',
          fontStyle:'normal',lineHeight:f.lineHeight+'px',color:f.color,textAlign:f.align,
          whiteSpace:'normal',letterSpacing:'normal',backgroundColor:'transparent'});
      } else if (kind==='line') styles.backgroundColor = f.color;
      else {
        styles.objectFit = 'contain';
        if (apply) { el.src = logos[role]; el.alt = ''; }
        else if (el.currentSrc!==logos[role] || !el.naturalWidth) problem(role,'logo','master asset','different or missing');
      }
      setOrCheck(el,role,styles);
      if (!apply) {
        const r = el.getBoundingClientRect();
        const actual = [r.x-sr.x,r.y-sr.y,r.width,r.height];
        if (actual.some((v,i)=>Math.abs(v-box[i])>0.1)) problem(role,'bounds',box,actual);
      }
    }
    const bodyTop = hasPunch ? l.bodyPunchY : l.bodyY;
    if (!apply && !cover) {
      for (const node of slide.children) {
        if (node.hasAttribute('data-master') || !node.getClientRects().length) continue;
        const r = node.getBoundingClientRect();
        if (r.top<sr.top+bodyTop-1 || r.bottom>sr.top+l.bodyBottom+1 ||
            r.left<sr.left+x-1 || r.right>sr.right-x+1)
          problem('body','bounds',[x,bodyTop,width,l.bodyBottom-bodyTop],
            [r.left-sr.left,r.top-sr.top,r.width,r.height]);
      }
    }
    if (!apply) {
      // Body layouts are free. Flag unusual typography for review, including
      // allowed exceptions such as text reversed out on a dark fill.
      const walker = document.createTreeWalker(slide,NodeFilter.SHOW_TEXT);
      const bodySizes = [t.heading,t.body,t.dense,t.note,t.punch];
      const bodyColor = getComputedStyle(slide).color;
      const seen = new Set();
      while (walker.nextNode()) {
        const node = walker.currentNode, el = node.parentElement;
        if (!node.data.trim() || el.closest('[data-master],svg') || !el.getClientRects().length) continue;
        const style = getComputedStyle(el);
        const color = style.color, size = parseFloat(style.fontSize);
        const key = color + '/' + size;
        if (style.visibility !== 'visible' || seen.has(key)) continue;
        seen.add(key);
        if (color!==bodyColor || !bodySizes.includes(size))
          review.push({slide:index+1,problem:'body-typography',text:node.data.slice(0,40),color,size});
      }
    }
    frames.push({cover,hasPunch,fields});
  });
  probe.remove();
  if (!apply && document.body.dataset.slideJapaneseFont!==fonts.japanese)
    issues.push({problem:'master-mismatch',property:'data-slide-japanese-font',expected:fonts.japanese});
  return {frames,issues,review};
}
