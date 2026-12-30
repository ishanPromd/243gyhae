// node r.js OUTDIR SCALE f f f ...  | node r.js OUTDIR SCALE all part parts
const{chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const[o,sc,...a]=process.argv.slice(2);require('fs').mkdirSync(o,{recursive:true});
let F=a.map(Number);if(a[0]==='all'){F=[];for(let i=+a[1];i<+(process.env.N||504);i+=+a[2])F.push(i)}
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080*sc|0,height:1920*sc|0}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`file://${__dirname}/film.html`);
for(const f of F){try{await p.evaluate(([f,s])=>{draw(f);if(s!=1){const v=document.querySelector('svg');v.setAttribute('width',1080*s);v.setAttribute('height',1920*s)}},[f,+sc]);await p.screenshot({path:`${o}/${String(f).padStart(4,'0')}.png`})}catch(e){console.log(f,e.message.split('\n')[0])}}
await b.close()})()
