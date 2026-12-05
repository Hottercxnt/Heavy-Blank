// Renders the itch.io cover image and screenshots into itch/.  Run: node tools/itch_assets.js
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..'),out=path.join(root,'itch');fs.mkdirSync(out,{recursive:true});
const icon=fs.readFileSync(path.join(__dirname,'icon.svg'),'utf8');
(async()=>{
const b=await chromium.launch();
// cover 630x500
const p=await b.newPage({viewport:{width:630,height:500}});
await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@800&display=swap" rel="stylesheet">
<body style="margin:0;width:630px;height:500px;overflow:hidden;background:linear-gradient(#0e0624,#3a1488);font-family:'Baloo 2',sans-serif;position:relative">
<div style="position:absolute;right:-40px;top:20px;width:440px;height:440px">${icon.replace('<svg ','<svg width="440" height="440" ').replace(/<rect[^>]*\/>/,'')}</div>
<div style="position:absolute;left:-50px;bottom:-60px;width:170px;height:170px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff 0 4%,#6ff0c0 20%,#169a70)"></div>
<div style="position:absolute;left:40px;top:70px;color:#fff;font-size:108px;line-height:.88;letter-spacing:-3px;text-shadow:0 6px 0 rgba(0,0,0,.3)">Orbit<br><span style="color:#ffd24a">Hop</span></div>
<div style="position:absolute;left:44px;top:300px;color:#c9b8ff;font-size:26px;line-height:1.2;width:300px">Tap to fling.<br>Hop planet to planet.</div>
</body>`);
await p.waitForTimeout(1200);await p.screenshot({path:path.join(out,'cover.png')});
// screenshots from the game itself
const src=fs.readFileSync(path.join(root,'index.html'),'utf8');
const late=src.replace('made>8&&roll<.28','made>0&&roll<.45').replace('made>3&&roll<.44','made>0&&roll<.8');
fs.writeFileSync(path.join(out,'_tmp.html'),late);
const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2});const g=await c.newPage();
await g.goto('file://'+path.join(out,'_tmp.html'));
await g.evaluate(()=>localStorage.setItem('orbitHop2',JSON.stringify({bank:146,best:38,hops:812,owned:['classic','ice','ember'],skin:'ember',daily:{},boosts:{orbit:3,land:2,magnet:2,mult:1}})));
await g.reload();await g.waitForTimeout(1200);await g.screenshot({path:path.join(out,'shot-menu.png')});
await g.click('#bPlay',{force:true});await g.waitForTimeout(1300);await g.screenshot({path:path.join(out,'shot-play.png')});
await g.evaluate(()=>{document.getElementById('bBoosts2')});
await g.goto('file://'+path.join(out,'_tmp.html'));await g.waitForTimeout(800);await g.click('#bBoosts',{force:true});await g.waitForTimeout(400);await g.screenshot({path:path.join(out,'shot-boosts.png')});
fs.unlinkSync(path.join(out,'_tmp.html'));
await b.close();console.log('itch assets written');
})();
