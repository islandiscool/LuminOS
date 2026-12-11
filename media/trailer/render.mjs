import { chromium } from 'playwright'; import fs from 'fs';
const [s,e]=process.argv.slice(2).map(Number);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const cdp=await p.context().newCDPSession(p);
await p.goto('file:///home/claude/trailer/trailer3.html?capture');
await p.waitForFunction('window.__ready()',{timeout:20000});await p.waitForTimeout(300);
fs.mkdirSync('/home/claude/trailer/f3',{recursive:true});
for(let i=s;i<e;i++){await p.evaluate(x=>window.__frame(x),i/30);
  const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:94});
  fs.writeFileSync('/home/claude/trailer/f3/f'+String(i).padStart(4,'0')+'.jpg',Buffer.from(data,'base64'));}
console.log('done',s,e);await b.close();
