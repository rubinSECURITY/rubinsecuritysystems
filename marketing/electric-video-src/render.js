const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{
const [w,h,outdir,spec,a,b]=process.argv.slice(2);const W=+w,H=+h;const fps=30;
const sched=JSON.parse(fs.readFileSync('sched.json'));fs.mkdirSync(outdir,{recursive:true});
let jobs=[];if(spec==='range'){for(let i=+a;i<+b;i++)jobs.push([i,i/fps])}else spec.split(',').forEach((t,i)=>jobs.push([i,+t]));
const br=await chromium.launch({args:['--font-render-hinting=none']});const pg=await br.newPage({viewport:{width:W,height:H}});
pg.on('console',m=>console.log('CONSOLE',m.text()));pg.on('pageerror',e=>console.log('PAGEERR',e.message));
await pg.goto('file://'+path.resolve('anim.html')+`?w=${W}&h=${H}`);await pg.waitForFunction('window.READY===true',null,{timeout:30000});
await pg.evaluate(s=>setSched(s),sched);
for(const [i,t] of jobs){const d=await pg.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',0.93)},t);
 fs.writeFileSync(`${outdir}/${String(i).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
await br.close()})();
