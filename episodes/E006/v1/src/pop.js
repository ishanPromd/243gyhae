// Shared pop-cartoon helpers. Every function returns an SVG string.
const OL='#22093f';let S=1,ID=0;
const hx=c=>c.length==4?hx('#'+c[1]+c[1]+c[2]+c[2]+c[3]+c[3]):[1,3,5].map(i=>parseInt(c.substr(i,2),16));
const mix=(a,b,t)=>'#'+hx(a).map((v,i)=>Math.round(v+(hx(b)[i]-v)*t).toString(16).padStart(2,'0')).join('');
const dk=(c,t=.24)=>mix(c,'#3a0f7a',t), lt=(c,t=.4)=>mix(c,'#ffffff',t);
const SK={a:'#ffd2b0',b:'#f0b07f',c:'#c98252',d:'#a9683f',e:'#ffc09c'};
// group with scale tracking so outlines stay even
function G(x,y,s,r,fn,flip){const o=S;S*=s;const c=fn();S=o;return `<g transform="translate(${x} ${y}) rotate(${r||0}) scale(${flip?-s:s} ${s})">${c}</g>`}
const paint=(p,c,e=0)=>p.map(q=>Array.isArray(q)?`<path d="${q[0]}" fill="none" stroke="${c}" stroke-width="${q[1]+2*e}" stroke-linecap="${q[2]||'round'}" stroke-linejoin="round"/>`:`<path d="${q}" fill="${c}" ${e?`stroke="${c}" stroke-width="${2*e}" stroke-linejoin="round"`:''}/>`).join('');
// fused shape: parts are closed paths or [path,width] limbs; one outline, one shadow tone
function U(parts,fill,o={}){if(!Array.isArray(parts))parts=[parts];const w=(o.w??8)/S,id='m'+ID++,sh=o.sh===undefined?dk(fill):o.sh;const dx=(o.dx??-12)/S**.5,dy=(o.dy??-8)/S**.5;
 let r=paint(o.oc?parts.map(q=>[q[0],q[1],o.oc]):parts,o.ol||OL,w);
 if(!sh)return r+paint(parts,fill);
 return r+paint(parts,sh)+`<mask id="${id}" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="6000" height="6000">${paint(parts,'#fff')}</mask><g mask="url(#${id})"><g transform="translate(${dx} ${dy})">${paint(parts,fill)}</g>${o.in||''}</g>`}
const L=(d,w=7,c=OL)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w/S}" stroke-linecap="round" stroke-linejoin="round"/>`;
const F=(d,c)=>`<path d="${d}" fill="${c}"/>`;
const el=(x,y,a,b=a)=>`M${x-a},${y}a${a},${b} 0 1 0 ${2*a},0a${a},${b} 0 1 0 ${-2*a},0Z`;
const rr=(x,y,w,h,r)=>`M${x+r},${y}h${w-2*r}q${r},0 ${r},${r}v${h-2*r}q0,${r} ${-r},${r}h${-(w-2*r)}q${-r},0 ${-r},${-r}v${-(h-2*r)}q0,${-r} ${r},${-r}Z`;
// flat slanted stripes
function stripes(ang,pat,off=0){let x=-1800+off,s='',i=0;while(x<1800){const[w,c]=pat[i++%pat.length];s+=`<rect x="${x}" y="-1800" width="${w+1}" height="3600" fill="${c}"/>`;x+=w}
 return `<g transform="translate(540 960) rotate(${ang})">${s}</g>`}
const P={in:'#3b1284',pu:'#6a22c4',vi:'#8f3fe6',li:'#c9a2fb',pl:'#e6d5ff',wh:'#ffffff'};
// block letters
const GL={H:'M-51,-62H-14V-19H14V-62H51V62H14V19H-14V62H-51Z',A:'M-28,-62H28L56,62H19L15,37H-15L-19,62H-56ZM0,-36L-12,10H12Z'};
function letters(a,face='#fff',side='#ff5a5f',dx=16,dy=20){return a.map(l=>G(l.x,l.y,l.s,l.r||0,()=>{const g=GL[l.c],n=14,k=1;let o='',m='',t=-(l.r||0)*Math.PI/180,X=(dx*Math.cos(t)-dy*Math.sin(t))/S**.4,Y=(dx*Math.sin(t)+dy*Math.cos(t))/S**.4;
 const p=(c,w,i)=>`<path d="${g}" transform="translate(${X*i/n} ${Y*i/n})" fill="${c}" fill-rule="evenodd" stroke="${c}" stroke-width="${w}" stroke-linejoin="round"/>`;
 for(let i=0;i<=n;i++){o+=p(OL,10+16/S,i);m+=p(l.side||side,10,i)}
 return o+m+p(OL,10+12/S,0)+p(l.face||face,10,0)})).join('')}
const word=(pts,w='HAHAHA')=>pts.map((p,i)=>({c:w[i%w.length],x:490+(p[0]-499)*.96,y:p[1],s:p[2]*.96,r:p[3]||0}));
// white sticker edge + solid drop shape around a group
const sticker=(c,o={})=>{const i='f'+ID++,b=o.b||7;return `<filter id="${i}" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1280" height="2120" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="${b}"/><feComponentTransfer result="e"><feFuncA type="linear" slope="40" intercept="-1.6"/></feComponentTransfer><feOffset in="e" dx="${o.dx??14}" dy="${o.dy??14}" result="d"/><feFlood flood-color="${o.c||P.in}"/><feComposite in2="d" operator="in" result="ds"/><feFlood flood-color="#fff"/><feComposite in2="e" operator="in" result="w"/><feMerge><feMergeNode in="ds"/><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge></filter><g filter="url(#${i})">${c}</g>`};
const HEAD='M0,-106C62,-106 103,-62 103,-2C103,60 58,105 0,105C-58,105 -103,60 -103,-2C-103,-62 -62,-106 0,-106Z';
function eye(x,y,a,b,px,py,lid,skin,pr=9){const i='c'+ID++;return `<clipPath id="${i}"><path d="${el(x,y,a,b)}"/></clipPath>`+F(el(x,y,a,b),'#fff')+`<g clip-path="url(#${i})">${F(el(x+px,y+py,pr),OL)}${F(el(x+px-3,y+py-3,pr*.3),'#fff')}${lid?F(`M${x-a-5},${y-b-5}h${2*a+10}V${y-b+2*b*lid}H${x-a-5}Z`,dk(skin,.16))+L(`M${x-a-5},${y-b+2*b*lid}h${2*a+10}`,6):''}</g>`+L(el(x,y,a,b),6)}
const drop=(x,y,s,r,c='#4fd0ff')=>G(x,y,s,r,()=>U('M0,-30C10,-12 20,0 20,14A20,20 0 1 1 -20,14C-20,0 -10,-12 0,-30Z',c,{w:6,dx:-6,dy:-4})+F(el(-7,14,4,7),'#fff'));
// hair: [back,front] builders
const HAIR={
 none:c=>['',''],
 short:c=>['',U('M-108,0C-124,-84 -72,-138 4,-136C82,-138 122,-80 108,0C104,-26 98,-42 88,-52C48,-38 -18,-42 -50,-72C-62,-48 -98,-36 -108,0Z',c)],
 quiff:c=>['',U('M-108,4C-116,-30 -112,-62 -96,-84C-104,-134 -40,-168 40,-160C92,-156 128,-122 112,-84C110,-60 112,-30 107,4C102,-22 98,-40 90,-52C40,-44 -30,-46 -76,-62C-92,-46 -102,-26 -108,4Z',c)+L('M-52,-104C-10,-128 40,-130 76,-108',7,lt(c,.3))],
 bob:c=>[U('M0,-134C96,-134 134,-66 130,20C130,70 134,96 116,118C70,130 -70,130 -116,118C-134,96 -130,70 -130,20C-134,-66 -96,-134 0,-134Z',c),U('M-106,14C-122,-76 -70,-130 0,-130C70,-130 122,-76 106,14C100,-20 92,-40 76,-54C30,-34 -40,-34 -84,-48C-96,-34 -102,-12 -106,14Z',c)+L('M-54,-92C-20,-108 20,-108 52,-94',7,lt(c,.3))],
 bun:c=>[U(el(0,-150,44,40),c),U('M-108,0C-122,-84 -70,-132 0,-132C70,-132 122,-84 108,0C96,-46 60,-66 0,-78C-60,-66 -96,-46 -108,0Z',c)],
 curly:c=>[U([[-92,-50,38],[-62,-96,42],[-12,-118,44],[42,-110,44],[84,-70,40],[106,-20,30],[-112,-8,30]].map(a=>el(...a)),c),U([[-88,-52,28],[-50,-78,32],[0,-88,32],[48,-80,32],[86,-52,28]].map(a=>el(...a)),c)],
 pony:c=>[U([['M60,-100C150,-150 176,-60 150,20',46]],c),U('M-106,0C-122,-84 -70,-132 0,-132C70,-132 122,-84 107,0C98,-34 84,-52 66,-62C20,-40 -40,-50 -70,-66C-88,-50 -100,-30 -106,0Z',c)],
 spike:c=>['',U('M-108,-4C-116,-44 -108,-74 -92,-90L-98,-132L-52,-114L-36,-160L0,-122L40,-162L54,-114L100,-130L94,-86C110,-66 114,-40 108,-4C100,-34 90,-48 74,-60L44,-44L18,-64L-12,-44L-40,-64L-72,-46C-90,-40 -102,-26 -108,-4Z',c)],
 cap:c=>['',U('M-106,-52C-104,-110 -60,-146 0,-146C60,-146 104,-110 106,-52C60,-68 -60,-68 -106,-52Z',c)+U('M-112,-50C-60,-80 60,-80 112,-50C118,-28 102,-30 92,-36C40,-54 -40,-54 -92,-36C-102,-30 -118,-28 -112,-50Z',dk(c,.15))+U(el(0,-148,14,10),c)],
 beanie:c=>['',U(el(0,-158,28),lt(c,.7))+U('M-102,-58C-102,-116 -60,-150 0,-150C60,-150 102,-116 102,-58Z',c)+U(rr(-112,-90,224,42,20),lt(c,.45))]
};
function party(c,c2){return U('M-58,-100L4,-262L66,-100Q4,-72 -58,-100Z',c,{in:`<path d="M-70,-128L80,-172M-40,-190L60,-226" stroke="${c2}" stroke-width="20"/>`})+U([el(4,-266,22),el(-12,-256,14),el(20,-256,14)],'#fff')}
const teethMouth=(d,o={})=>{const i='c'+ID++;return `<clipPath id="${i}"><path d="${d}"/></clipPath>`+F(d,'#6b1140')+`<g clip-path="url(#${i})">${F(o.t||'M-90,-20H90V32Q0,42 -90,32Z','#fff')}${F(o.g||el(4,96,34,26),'#ff6f7d')}</g>`+L(d,7)};
// expressive head. t = turn (-1 left .. 1 right)
function head(o){const{x,y,s=1,r=0,skin=SK.b,hair='short',hc='#4a2150',ex='laugh',t=0,flip}=o;return G(x,y,s,r,()=>{
 const[hb,hf]=HAIR[hair](hc);const f=t*30,sk2=mix(skin,'#c2402c',.32);let c=hb;
 if(t<.7)c+=U(el(-104+t*8,8,21,25),skin,{w:8});if(t>-.7)c+=U(el(104+t*8,8,21,25),skin,{w:8});
 c+=U(HEAD,skin);
 const ck=mix(skin,'#ff4f6e',.38);
 if(ex==='laugh'){c+=F(el(-62+f,30,20,15),ck)+F(el(62+f,30,20,15),ck);
  c+=L(`M${-62+f},-10Q${-40+f},-40 ${-18+f},-10`,11)+L(`M${18+f},-10Q${40+f},-40 ${62+f},-10`,11);
  c+=L(`M${-66+f},-52Q${-46+f},-68 ${-24+f},-56`,9)+L(`M${66+f},-52Q${46+f},-68 ${24+f},-56`,9);
  c+=`<g transform="translate(${f} 0)">${teethMouth('M-50,22Q0,32 50,22Q54,88 0,92Q-54,88 -50,22Z',{t:'M-60,10H60V40Q0,50 -60,40Z',g:el(4,92,30,22)})}</g>`;}
 if(ex==='squeeze'){c+=F(el(-64+f,28,20,15),ck)+F(el(64+f,28,20,15),ck);
  c+=L(`M${-60+f},-32L${-24+f},-16L${-60+f},0`,11)+L(`M${60+f},-32L${24+f},-16L${60+f},0`,11);
  c+=`<g transform="translate(${f} 0)">${teethMouth('M-54,16Q0,28 54,16Q62,94 0,94Q-62,94 -54,16Z',{t:'M-70,6H70V36Q0,46 -70,36Z',g:el(0,96,34,26)})}</g>`;}
 if(ex==='shock'){c+=eye(-38+f,-12,25,29,o.px||0,o.py||0,0,skin,8)+eye(38+f,-12,25,29,o.px||0,o.py||0,0,skin,8);
  c+=L(`M${-64+f},-60Q${-40+f},-74 ${-18+f},-62`,9)+L(`M${64+f},-60Q${40+f},-74 ${18+f},-62`,9)+L(`M${-22+f},62Q${-8+f},52 ${2+f},60T${26+f},58`,9)}
 if(ex==='proud'){c+=eye(-38+f,-12,23,25,o.px||0,o.py??4,.42,skin)+eye(38+f,-12,23,25,o.px||0,o.py??4,.42,skin);
  c+=L(`M${-66+f},-50L${-18+f},-46`,12)+L(`M${66+f},-60Q${40+f},-70 ${18+f},-52`,12)}
 if(ex==='calm'){c+=L(`M${-60+f},-14Q${-40+f},6 ${-20+f},-14`,9)+L(`M${60+f},-14Q${40+f},6 ${20+f},-14`,9)+L(`M${-60+f},-12l-10,-6M${60+f},-12l10,-6`,7);
  c+=L(`M${-60+f},-46Q${-40+f},-58 ${-20+f},-48`,8)+L(`M${60+f},-46Q${40+f},-58 ${20+f},-48`,8)+F(el(-60+f,24,16,11),ck)+F(el(60+f,24,16,11),ck)+L(`M${-18+f},52Q${2+f},64 ${22+f},48`,9)}
 if(ex==='whistle'){c+=eye(-38+f,-12,20,23,o.px||0,o.py||0,.22,skin,8)+eye(38+f,-12,20,23,o.px||0,o.py||0,.22,skin,8);
  c+=L(`M${-62+f},-54Q${-42+f},-72 ${-20+f},-62`,9)+L(`M${62+f},-54Q${42+f},-72 ${20+f},-62`,9)+U(el(6+f,58,14,15),'#6b1140',{sh:null,w:6})}
 if(ex==='strain'){c+=F(el(-62+f,24,22,16),ck)+F(el(62+f,24,22,16),ck)+L(`M${-62+f},-26L${-22+f},-10L${-62+f},4`,11)+L(`M${62+f},-26L${22+f},-10L${62+f},4`,11)+L(`M${-72+f},-58L${-14+f},-38M${72+f},-58L${14+f},-38`,14);
  c+=`<g transform="translate(${f} 0)">${F(rr(-46,38,92,42,18),'#fff')}${L('M-46,59H46M-20,40V78M4,40V78M27,42V76',5)}${L(rr(-46,38,92,42,18),7)}</g>`}
 if(ex==='bored'){c+=eye(-36+f,-8,22,25,o.px||0,o.py??3,.45,skin)+eye(36+f,-8,22,25,o.px||0,o.py??3,.45,skin)+L(`M${-58+f},-48H${-18+f}M${58+f},-48H${18+f}`,9)+L(`M${-16+f},56H${20+f}`,9)}
 c+=F(el(f*1.35,ex==='laugh'||ex==='squeeze'?4:18,15,11),sk2);
 c+=(o.mid||'')+hf+(o.top||'');return c},flip)}
// cartoon hands: wrist at 0,0 pointing up
function hand(x,y,r,type,s,skin,flip,cuff='#fff'){return G(x,y,s,r,()=>{
 const cu=cuff?U(rr(-31,-12,62,26,10),cuff,{dx:-8,dy:-4}):'';
 if(type==='point')return U([el(2,-32,33,30),['M-16,-44V-112',25],['M24,-30L30,-18',22]],skin)+L('M-4,-46V-30M12,-48V-32M-26,-22Q-4,-8 8,-22',6)+cu;
 if(type==='open')return U([el(0,-36,34,32),['M-20,-50L-36,-98',24],['M0,-54V-112',24],['M20,-50L36,-98',24],['M28,-24L60,-44',24]],skin)+cu;
 if(type==='fist')return U([rr(-38,-68,76,66,28)],skin)+L('M-16,-64V-38M4,-66V-38M22,-64V-38M-34,-30Q-6,-14 20,-30',6)+cu;
},flip)}
// sleeve/arm: open at the shoulder so it grows out of the body
const arm=(d,c,w=62,nc)=>{const n=d.match(/-?[\d.]+/g).map(Number),[x,y]=n,a=Math.atan2(n[3]-y,n[2]-x),k=8/S,h=w/2+k/2,X=Math.sin(a)*h,Y=-Math.cos(a)*h;
 return U([[d,w]],c,{oc:'butt'})+F(el(x,y,w/2),c)+(nc?'':F(el(x+X,y+Y,k/2)+el(x-X,y-Y,k/2),OL))};
const torso=(x,y,w,h,c,o)=>U(`M${x-34},${y}C${x-90},${y+8} ${x-w},${y+14} ${x-w},${y+110}L${x-w*.94},${y+h}H${x+w*.94}L${x+w},${y+110}C${x+w},${y+14} ${x+90},${y+8} ${x+34},${y}Z`,c,o);
const neck=(x,y,h,sk,w=62)=>U([[`M${x},${y}V${y+h}`,w,'butt']],dk(sk,.12),{sh:null});
const show=c=>{document.body.style.margin=0;document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${c}</svg>`};
