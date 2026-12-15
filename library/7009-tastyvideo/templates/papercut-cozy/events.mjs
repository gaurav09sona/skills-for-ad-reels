// Dump sound events + timing for sound.py. Usage: node events.mjs [events.json]
import fs from 'fs';import {openPage} from './pw.mjs';
const {b,p,errs}=await openPage('.');const info=await p.evaluate(()=>info());const ev=await p.evaluate(()=>collect());
fs.writeFileSync(process.argv[2]||'events.json',JSON.stringify({dur:info.TOT,events:ev}));console.log(JSON.stringify(info),'events',ev.length);
if(errs.length)console.log('PAGE ERRORS\n'+errs.join('\n'));await b.close();
