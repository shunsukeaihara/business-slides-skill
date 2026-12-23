/** Build the public gallery using a fixed allowlist, never a repository-wide copy. */
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const source=path.join(root,'skills','business-slides','assets');
const out=path.join(root,'_site');
await fs.rm(out,{recursive:true,force:true});
await fs.mkdir(out,{recursive:true});
const assets=path.join(out,'assets');
await fs.mkdir(assets);
for(const name of ['gallery-thumbs','layout-forms.html','layout-forms-wide.html','brand-coverLogo.png','brand-footerLogo.png','slide-layout.js']){
 await fs.cp(path.join(source,name),path.join(assets,name),{recursive:true});
}
let html=await fs.readFile(path.join(source,'gallery.html'),'utf8');
html=html
 .replaceAll('href="layout-forms','href="assets/layout-forms')
 .replaceAll('src="gallery-thumbs/','src="assets/gallery-thumbs/')
 .replaceAll("'layout-forms-wide.html'","'assets/layout-forms-wide.html'")
 .replaceAll("'layout-forms.html'","'assets/layout-forms.html'")
 .replaceAll("'gallery-thumbs/","'assets/gallery-thumbs/")
 .replaceAll('href="../references/','href="references/');
await fs.writeFile(path.join(out,'index.html'),html);
await fs.writeFile(path.join(out,'.nojekyll'),'');
console.log('Built public gallery in _site/');
