import {build} from 'esbuild';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const read = p=>fs.readFileSync(p,'utf8').replaceAll('\r\n','\n');
const out = await build({entryPoints:['src/app.js'],bundle:true,write:false,format:'iife',platform:'browser',target:'es2022',minify:true,legalComments:'none',metafile:true});
const js=out.outputFiles[0].text,css=read('src/style.css');
const pin=t=>"'sha256-"+createHash('sha256').update(t).digest('base64')+"'";
if (/<\/script/i.test(js)) throw Error('Script needs HTML escaping');
const policy="default-src 'none'; base-uri 'none'; object-src 'none'; form-action 'none'; frame-src 'none'; worker-src 'none'; connect-src https://ethereum-rpc.publicnode.com https://ethereum-sepolia-rpc.publicnode.com; style-src "+pin(css)+"; script-src "+pin(js);
const packages=[...new Set(Object.keys(out.metafile.inputs).filter(k=>k.startsWith('node_modules/')).map(k=>k.split('/').slice(1,k.startsWith('node_modules/@')?3:2).join('/')))].sort();
// The Mozilla Public License asks for a place to get the source code. Exact versions from the lock file.
const locked=JSON.parse(read('package-lock.json')).packages;
const sources='SOURCE CODE OF THE INCLUDED LIBRARIES\n'+packages.map(n=>n+': '+locked['node_modules/'+n].resolved).join('\n')+'\nThe files are included without changes, combined and minified.\n\n\n';
const notices=sources+packages.map(n=>{
  const path='node_modules/'+n, p=JSON.parse(read(path+'/package.json'));
  return n+' '+p.version+'\n'+read(path+'/LICENSE');
}).join('\n\n');
const escape=text=>text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const html=read('src/index.html').replaceAll('<svg class="ico">','<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">')
  .replace('__POLICY__',()=>policy).replace('__CSS__',()=>css).replace('__ART__',()=>read('src/ether.svg'))
  .replace('__LICENSES__',()=>escape(notices)).replace('__APP__',()=>js);
fs.mkdirSync('dist',{recursive:true});
fs.writeFileSync('dist/Seed-Shifter-Broadcast.html',html);
fs.writeFileSync('dist/NOTICES.txt',notices);
console.log('Bytes',Buffer.byteLength(html),'packages',packages.length,'SHA-256',createHash('sha256').update(html).digest('hex'));
