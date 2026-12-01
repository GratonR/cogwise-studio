const {chromium}=require('playwright');const fs=require('fs');
const [,,html,out,only]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:+(process.env.W||1920),height:+(process.env.H||1080)}});
const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto('file://'+process.cwd()+'/'+html);await p.waitForTimeout(800);
if(errs.length){console.log(errs.join('\n'));process.exit(1)}
const TOTAL=await p.evaluate(()=>TOTAL);fs.mkdirSync(out,{recursive:true});
const FPS=30;const ts=only?only.split(',').map(Number):[...Array(Math.ceil(TOTAL*FPS)).keys()].map(i=>i/FPS);
let i=0;for(const t of ts){await p.evaluate(t=>draw(t),t);await p.screenshot({path:`${out}/${String(i++).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
console.log('frames',i,'total',TOTAL);await b.close();})();
