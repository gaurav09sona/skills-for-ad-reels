// Shared launcher: finds playwright-core and Chrome (override with the PW_CORE / CHROME env vars).
// playwright-core comes from the skill's scripts/node_modules (run `sh scripts/setup.sh core` once).
import fs from 'fs';import path from 'path';import {pathToFileURL,fileURLToPath} from 'url';
const HERE=path.dirname(fileURLToPath(import.meta.url));
const cores=[process.env.PW_CORE,path.resolve(HERE,'../../scripts/node_modules/playwright-core/index.mjs'),path.resolve('node_modules/playwright-core/index.mjs')].filter(Boolean);
const chromes=[process.env.CHROME,'C:/Program Files/Google/Chrome/Application/chrome.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome'].filter(Boolean);
export async function openPage(dir){const core=cores.find(p=>fs.existsSync(p));const exe=chromes.find(p=>fs.existsSync(p));
  if(!core)throw new Error('playwright-core not found: run `sh scripts/setup.sh core` or set PW_CORE');const {chromium}=await import(pathToFileURL(core).href);
  const b=await chromium.launch({executablePath:exe,args:['--no-sandbox','--force-device-scale-factor=1']});const p=await b.newPage({viewport:{width:1080,height:1080}});
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(pathToFileURL(path.resolve(dir,'page.html')).href);return {b,p,errs};}
export const png=d=>Buffer.from(d.split(',')[1],'base64');
