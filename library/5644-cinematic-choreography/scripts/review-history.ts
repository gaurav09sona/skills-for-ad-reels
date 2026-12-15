// Run with Bun from a checkout providing @adcut/video-style-contract.
// This sidecar is private evidence. It is not an authorization or a server receipt.
import {readFile,writeFile,rename,mkdir,rm} from 'node:fs/promises';
import {resolve,dirname,join} from 'node:path';
import {randomUUID} from 'node:crypto';
const [action,filmPath,file,input]=process.argv.slice(2);
if(!['get','record','import','export','extract'].includes(action)||!file)throw Error('Expected get|record|import|export|extract FILM.json HISTORY.json [INPUT]');
const contract=await import(Bun.resolveSync('@adcut/video-style-contract',process.cwd()));
const read=async(path:string)=>JSON.parse(await readFile(path,'utf8'));
const film=contract.filmSchema.parse(await read(filmPath));
const dest=resolve(file);
const lock=dest+'.lock';
await mkdir(dirname(dest),{recursive:true});
await mkdir(lock);
try{
 const rows=await read(dest).catch(err=>{if(err.code==='ENOENT')return [];throw err});
 const store={read:()=>structuredClone(rows),append:(entries:unknown[])=>rows.push(...entries)};
 const check=()=>contract.pictureHistory(film,rows,contract.digest);
 let status=await check();
 if(action==='record'){
   const {expectedSequence,event}=await read(input);
   status=await contract.reviewOperation(true,{film,expectedSequence,event},store,contract.digest);
 }else if(action==='import'||action==='extract'){
   let incoming;
   if(action==='import')incoming=await read(input);
   else{
     const {unpackProject}=await import(Bun.resolveSync(process.argv[6]??'@adcut/composition',process.cwd()));
     const archive=await unpackProject(new Blob([await readFile(input)]));
     const hash=archive.document.projectFiles?.plan?.sha256;
     const blob=archive.media?.get(hash);
     if(!blob)throw Error('Missing Choreography.json in project');
     incoming=JSON.parse(await blob.text()).pictureHistory;
   }
   if(!Array.isArray(incoming)||!incoming.length)throw Error('Missing history');
   if(incoming[0].sequence===1){
     await contract.pictureHistory(film,incoming,contract.digest);
     if(rows.some((row:any,i:number)=>row.digest!==incoming[i]?.digest))throw Error('Divergent history. Keep both files and reconcile.');
     incoming=incoming.slice(rows.length);
   }
   for(let i=0;i<incoming.length;i+=10)status=await contract.reviewOperation(true,{film,expectedSequence:rows.length,history:incoming.slice(i,i+10)},store,contract.digest);
 }else if(action==='export'){
   const after=Number(input??0);
   if(!Number.isInteger(after)||after<0||!rows[after])throw Error('Unknown history offset');
   console.log(JSON.stringify({film,expectedSequence:after,history:rows.slice(after,after+1)}));
 }
 if(['record','extract','import'].includes(action)){
   const temp=join(dirname(dest),randomUUID()+'.tmp');
   await writeFile(temp,JSON.stringify(rows,null,2),{mode:0o600,flag:'wx'});
   await rename(temp,dest);
 }
 if(action!=='export')console.log(JSON.stringify(status,null,2));
}finally{await rm(lock,{recursive:true});}
