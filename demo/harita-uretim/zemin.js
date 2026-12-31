// node demo/harita-uretim/zemin.js   harita.js'ten sayfa zemininde kullanılan sade sokak çizimini üretir
const fs=require('fs'),path=require('path'),K=path.join(__dirname,'..');global.window={};(0,eval)(fs.readFileSync(path.join(K,'harita.js'),'utf8'));
const R=1500,yol=[];
for(const [t,,s] of window.HARITA.yol){const n=s.split(' ').map(Number),p=[[n[0],n[1]]];for(let i=2;i<n.length;i+=2)p.push([p.at(-1)[0]+n[i],p.at(-1)[1]+n[i+1]]);
 let u=0;for(let i=1;i<p.length;i++)u+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);
 if(u<(t?40:110)||!p.some(([x,y])=>Math.abs(x)<R&&Math.abs(y)<R))continue;
 const q=[p[0]];for(let i=1;i<p.length-1;i++){const a=q.at(-1);if(Math.hypot(p[i][0]-a[0],p[i][1]-a[1])>22)q.push(p[i])}q.push(p.at(-1));
 yol.push([t,...q.flatMap(([x,y])=>[Math.round(x),Math.round(y)])])}
const c='/* Güngören sokakları, sayfa zemini. © OpenStreetMap katkıcıları, Overture Maps Foundation (ODbL) */\nwindow.ZEMIN="'+yol.map(y=>y.join(' ')).join(';')+'"\n';
fs.writeFileSync(path.join(K,'zemin.js'),c);console.log(yol.length,'yol',c.length,'bayt',yol.reduce((o,y)=>(o[y[0]]=(o[y[0]]||0)+1,o),{}));
