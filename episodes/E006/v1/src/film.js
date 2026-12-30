// Loud Headphones: the whole film, one function per shot. 24 fps, 504 frames.
const N=504,ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)},lerp=(a,b,t)=>a+(b-a)*t;
const K=(f,k)=>{if(f<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(f<=k[i][0])return lerp(k[i-1][1],k[i][1],ease((f-k[i-1][0])/(k[i][0]-k[i-1][0])));return k[k.length-1][1]};
const settle=(i,a=1,w=.42,d=.8)=>i<0?0:i>26?0:a*Math.pow(d,i/2)*Math.cos(i*Math.PI*w/1);
const bang=f=>{const p=((f%12)+12)%12;return K(p,[[0,1],[2,.86],[6,0],[8,-.06],[12,1]])};
const hump=(f,a,b,c)=>K(f,[[a,0],[b,1],[c,0]]);
const C={man:SK.b,guy:SK.a,wom:SK.d,gr:SK.e,red:'#ff4d6d',mint:'#2fd3b4',teal:'#1fb6a6',org:'#ff8a3d',blue:'#3f7bff',jk:'#4a3a86',wall:'#cdb8f7',wall2:'#b79cf0',ink:'#2c1846',beard:'#a4532f',white:'#fff',gh:'#f3eeff'};

// ---------- faces ----------
function feat(o){const f=o.fx||0,g=o.fy||0,sk=o.skin,ck=mix(sk,'#ff4f6e',.38+(o.blush||0)*.4),px=o.px||0,py=o.py||0;let c='';
 if(o.blush||['laugh','held','smile'].includes(o.m))c+=F(el(-64,28,22,15),ck)+F(el(64,28,22,15),ck);
 const e=o.e||'open',ex=38;
 for(const s of[-1,1]){
  if(e==='open')c+=eye(s*ex,-12,o.ew||23,(o.eh||26),px,py,o.lid||0,sk,o.pr||9);
  if(e==='fierce')c+=L(`M${s*64},-22Q${s*42},-4 ${s*18},-6`,12);
  if(e==='one'){c+=s==(o.side||-1)?eye(s*ex,-10,24,24,px,py,.42,sk,8):L(`M${s*64},-22Q${s*42},-4 ${s*18},-6`,12)}
  if(e==='happy')c+=L(`M${s*62},-8Q${s*40},-40 ${s*18},-8`,11);
  if(e==='squeeze')c+=L(`M${s*62},-32L${s*24},-15L${s*62},2`,11);
  if(e==='calm')c+=L(`M${s*60},-14Q${s*40},6 ${s*20},-14`,9);
  const b=o.brow||0,by=(o.by||0)-50; // brow>0 angry, <0 worried
  c+=L(`M${s*66},${by-b*16}Q${s*42},${by-10-b*2} ${s*16},${by+b*14}`,o.bw||9)}
 const mx=o.mx||0,m=o.m||'flat';
 if(m==='flat')c+=L(`M${-22+mx},54H${22+mx}`,9);
 if(m==='frown')c+=L(`M${-26},60Q0,40 26,60`,10);
 if(m==='smile')c+=L('M-26,46Q0,70 26,46',9);
 if(m==='wob')c+=L('M-28,56Q-16,44 -4,54T18,54T30,50',9);
 if(m==='o')c+=U(el(mx,58,o.mo||13,(o.mo||13)*1.15),'#6b1140',{sh:null,w:6});
 if(m==='held'){const p=1+(o.puff||0)*.25;c+=F(el(-58,44,30*p,24*p),ck)+F(el(58,44,30*p,24*p),ck)+L(`M${-88},38Q${-92-6*p},64 -62,68M${88},38Q${92+6*p},64 62,68`,6)+L('M-20,50Q-10,44 0,51T20,49M-24,44v12M24,43v12',8)}
 if(m==='snarl'){c+=F('M-46,36Q0,52 46,34L42,66Q0,78 -42,68Z','#fff')+L('M-46,36Q0,52 46,34L42,66Q0,78 -42,68ZM-44,53Q0,66 44,51M-22,42V72M0,45V74M22,42V72',6)}
 if(m==='laugh')c+=teethMouth('M-52,20Q0,31 52,20Q58,94 0,96Q-58,94 -52,20Z',{t:'M-60,8H60V38Q0,48 -60,38Z',g:el(0,96,32,24)});
 if(m==='roar')c+=teethMouth('M-44,24Q0,12 44,24Q60,106 0,112Q-60,106 -44,24Z',{t:'M-60,8H60V36Q0,46 -60,36Z',g:el(0,110,30,26)});
 c+=F(el(0,16,16,12),mix(sk,'#c2402c',.32));
 if(o.glass)c+=F(el(-38,-10,36,36),'#ffffff22')+F(el(38,-10,36,36),'#ffffff22')+L(el(-38,-10,35,35)+el(38,-10,35,35)+'M-4,-14Q0,-20 4,-14',7,o.glass);
 return `<g transform="translate(${f} ${g})">${c}</g>`}
const ears=(o)=>U(el(-104-(o.fx||0)*.3,8,21,25),o.skin)+U(el(104-(o.fx||0)*.3,8,21,25),o.skin);
// long loose hair. b = how far the ends lag up, a = side sway
function longBack(c,a,b){b=Math.max(b,-28);const lock=k=>{const u=k*a,X=(x,y)=>`${k*x+a*y/200+k*b*y/330},${y-b*y/190}`; // k side, swings from the temple
 return `M${k*70},-70L${k*112},-10C${X(150,60)} ${X(168,140)} ${X(134,262)}L${X(108,214)}L${X(84,276)}L${X(66,196)}C${X(74,120)} ${k*76},60 ${k*70},-70Z`};
 return U(['M-112,0C-128,-90 -70,-140 0,-140C70,-140 128,-90 112,0Z',lock(-1),lock(1)],c)+[-1,1].map(k=>L(`M${k*112},40Q${k*122+a*.5+k*b*.35},${110-b*.5} ${k*108+a*.9+k*b*.5},${176-b*.9}`,5,lt(c,.22))).join('')}
function longFront(c,h){const d=h*34;return U(`M-112,${22+d}C-128,-90 -70,-138 0,-138C70,-138 128,-90 112,${22+d}C104,${0+d} 94,${-30+d} 70,${-50+d}C40,${-64+d*.8} 14,${-84+d*.6} 2,${-98+d*.5}C-14,${-84+d*.6} -40,${-64+d*.8} -70,${-50+d}C-94,${-30+d} -104,${0+d} -112,${22+d}Z`,c)+L(`M-62,${-88+d*.4}Q-34,-112 -8,-116M66,${-84+d*.4}Q44,-108 18,-116`,7,lt(c,.3))}
const BEARD='M-104,14C-96,44 -84,30 -66,26C-40,18 -20,24 0,34C20,24 40,18 66,26C84,30 96,44 104,14C108,80 70,150 0,152C-70,150 -108,80 -104,14Z';
const cups=(c,h=0)=>U(rr(-142,-34+h,46,88,20),c)+U(rr(96,-34+h,46,88,20),c)+L(`M-134,${-8+h}V${26+h}M134,${-8+h}V${26+h}`,7,lt(c,.5));
const band=c=>L('M-118,-24C-124,-130 -60,-160 0,-160C60,-160 124,-130 118,-24',30)+L('M-118,-24C-124,-130 -60,-160 0,-160C60,-160 124,-130 118,-24',15,c);
// man head: h nod 0..1, b hair lag
function manHead(x,y,s,o){const h=o.h||0;return G(x,y+h*46*s,s,o.r||0,()=>{const oo={bw:14,brow:1,...o,skin:C.man,fy:(o.fy||0)+h*34};
 let c=longBack(C.ink,o.a||0,o.b||0)+ears(oo)+U(HEAD,C.man);
 c+=`<g transform="translate(${(o.fx||0)*.8} ${h*24+(o.fy||0)*.5})">${U(BEARD,C.beard)}</g>`+feat(oo);
 return c+longFront(C.ink,h)+band(C.red)+cups(C.red,h*8)+(o.top||'')})}
function simpleHead(x,y,s,o,hair,hc,top){return G(x,y+(o.h||0)*40*s,s,o.r||0,()=>{const[hb,hf]=HAIR[hair](hc);return hb+ears(o)+U(HEAD,o.skin)+feat(o)+hf+(top||'')+(o.sweat?drop(-92,-60+o.sweat*20,.8,14)+drop(100,-30+o.sweat*26,.7,-14):'')})}
const guyHead=(x,y,s,o)=>simpleHead(x,y,s,{...o,skin:C.guy},'beanie',C.org);
const womHead=(x,y,s,o)=>simpleHead(x,y,s,{...o,skin:C.wom},'bob','#e2447a');
function granHead(x,y,s,o){const sk=C.gr;return G(x,y+(o.h||0)*46*s,s,o.r||0,()=>{const oo={skin:sk,glass:'#8f3fe6',...o,fy:(o.fy||0)+(o.h||0)*34};
 const wr=`<g transform="translate(${o.fx||0} ${oo.fy})">${L('M-84,40Q-76,52 -80,64M84,40Q76,52 80,64',5,mix(sk,'#7a3a2a',.5))}</g>`;
 if(o.loose)return longBack(C.gh,o.a||0,o.b||0)+ears(oo)+U(HEAD,sk)+wr+feat(oo)+longFront(C.gh,o.h||0)+(o.top||'');
 const[hb,hf]=HAIR.bun(C.gh);return hb+L('M-30,-178L34,-128',9,C.red)+ears(oo)+U(HEAD,sk)+wr+feat(oo)+hf+U(el(-108,14,11,13),'#fff',{sh:null,w:6})+(o.top||'')})}

// ---------- props ----------
const note=(x,y,s,r,c='#ff7ab8')=>G(x,y,s,r,()=>U([['M12,0V-58L46,-68V-10',11]],c,{sh:null})+U([el(0,2,15,12),el(34,-8,15,12)],c,{sh:null}));
const phone=(x,y,s,r,front)=>G(x,y,s,r,()=>U(rr(-46,-84,92,168,16),front?'#ff9ccb':'#3b2a6b')+(front?F(rr(-36,-72,72,144,8),'#ffe3f1')+bunny(0,14,.36,0):F(el(0,-10,20,20),'#fff')+F(el(-8,-11,5,6)+el(8,-11,5,6),OL)+F(rr(-10,6,20,9,2),'#fff')));
function bunny(x,y,s,r,hop=0,ar=0){return G(x,y-hop,s,r,()=>U([['M-26,-70L-44,-168',44],['M26,-70L48,-160',44]],'#fff')+L('M-30,-84L-42,-150M30,-84L45,-144',16,'#ffb3d1')
 +U([[`M-50,70L${-92},${40-ar}`,30],[`M50,70L${92},${40+ar}`,30]],'#fff')+U([el(-28,146,30,20),el(28,146,30,20)],'#fff')+U(el(0,86,62,62),'#fff')+F(el(0,94,36,36),'#ffd6e8')+U(el(0,-14,78,70),'#fff')
 +F(el(-28,-16,9,13)+el(28,-16,9,13),OL)+F(el(-50,10,15,10)+el(50,10,15,10),'#ffb3d1')+F(el(0,4,8,6),'#ff6fa5')+L('M-14,18Q-7,28 0,18Q7,28 14,18',6))}
const yarn=(x,y,s,r,sq=0)=>`<g transform="translate(${x} ${y}) scale(${1+sq*.16} ${1-sq*.2})">${G(0,-46*s,s,r,()=>U(el(0,0,46),C.red)+L('M-34,-20Q0,-44 34,-18M-42,4Q0,-26 42,2M-36,24Q0,0 38,20M-12,-42Q-30,0 -6,44M14,-42Q30,0 12,42',5,dk(C.red,.35)))}</g>`;
const bag=(x,y)=>F(el(x,y+76,104,18),'#4b2697')+G(x,y,1,0,()=>U([['M-40,-60C-40,-130 40,-130 40,-60',14]],'#8f3fe6',{sh:null})+U(`M-66,-66H66L78,66Q0,84 -78,66Z`,C.mint)+L('M-68,-30H68',7,dk(C.mint,.4))+U(rr(-14,-44,28,26,8),'#ffd166'));
const jack=(x,y,s,r,c=C.red)=>G(x,y,s,r,()=>U([['M0,22V44',16,'butt'],],'#dfe4ff',{sh:null,w:6})+L('M-7,32H7',4)+U(rr(-13,-26,26,50,9),c,{w:6})+L('M-6,-14V10',4,lt(c,.5)));

// ---------- train ----------
function train(f,o={}){const sp=o.speed??1,off=o.off??f*62,sw=o.swing||0;let c=F('M-300,-300H1400V2300H-300Z',C.wall);
 c+=F('M-300,-300H1400V150H-300Z','#a583ea')+F('M-300,150H1400V164H-300Z','#7d55cf');
 // ad panels
 c+=[[70,C.mint],[400,'#ff9ccb'],[730,C.blue]].map(([x,k],i)=>U(rr(x,184,280,96,12),k,{w:5})).join('')+F(el(130,232,24,24),'#fff')+F(rr(176,212,140,14,7)+rr(176,240,96,14,7),'#fff')+F(rr(430,214,120,14,7)+rr(430,240,80,14,7),'#fff')+F(el(624,232,28,28),'#fff')+F('M770,256L810,208L850,256Z','#fff')+F(rr(880,222,96,14,7),'#fff');
 // windows
 for(const[x,w,i]of[[-60,420,0],[400,300,1],[740,420,2]]){c+=U(rr(x,320,w,420,46),'#24104f',{sh:null,w:9})+`<clipPath id="w${i}${ID}"><path d="${rr(x+12,332,w-24,396,38)}"/></clipPath><g clip-path="url(#w${i}${ID})">`;ID++;const id=ID-1;
  for(let k=-1;k<5;k++){const p=((k*420-off)%2100+2100)%2100-500;c+=F(rr(p,430,150*(.3+sp*.9),20,10),'#c9a2fb')+F(rr(p+220,560,90*(.3+sp*.9),14,7),'#6a45c0')+F(rr(p+90,660,50*(.3+sp*.9),12,6),'#4a2b96')}
  c+=F(`M${x+40},740L${x+190},320H${x+240}L${x+90},740Z`,'#ffffff18')+'</g>'}
 // rail + straps
 c+=L('M-300,302H1400',22)+L('M-300,302H1400',10,'#e9e2ff');
 for(const x of[205,372,560,725,905])c+=G(x,302,1,sw+Math.sin(f/9+x)*1.5,()=>L('M0,0V92',16)+L('M0,0V92',5,C.org)+L('M0,92L-34,150H34Z',20)+L('M0,92L-34,150H34Z',9,'#fff'));
 // seat
 c+=F('M-300,1440H1400V2300H-300Z','#6a3fc0')+F('M-300,1440H1400V1462H-300Z','#4b2697')+F('M-300,1640H1400V1668H-300Z','#8f62e6')+[0,1,2,3].map(i=>L(`M${-200+i*420},1920L${120+i*280},1462`,5,'#5a31ad')).join('');
 c+=U(rr(-300,770,1700,330,40),C.teal,{dy:-10,dx:0})+[205,585,765].map(x=>L(`M${x},800V1060`,6,dk(C.teal,.35))).join('')+F(rr(-300,1220,1700,170,10),'#3f2389');
 c+=U(rr(-300,1075,1700,160,34),lt(C.teal,.18),{dy:-22,dx:0});
 return c}
const shin=(x,y,x2,y2,c,sh,w=66)=>U([[`M${x},${y}L${x2},${y2}`,w,'butt']],c)+U(`M${x2-44},${y2+42}Q${x2-46},${y2-8} ${x2-30},${y2-14}H${x2+30}Q${x2+46},${y2-8} ${x2+44},${y2+42}Z`,sh);
const legs=(x,y,sp,c,sh,w,len=250)=>F(el(x,y+len+44,sp*1.15+74,20),'#4b2697')+shin(x-sp,y+30,x-sp*1.15,y+len,c,sh,w)+shin(x+sp,y+30,x+sp*1.15,y+len,c,sh,w)+U([[`M${x-sp*.55},${y-26}L${x-sp},${y+34}`,w+22],[`M${x+sp*.55},${y-26}L${x+sp},${y+34}`,w+22]],c);
const at=(x,y,r,c)=>`<g transform="rotate(${r} ${x} ${y})">${c}</g>`;

// each person: base = hip point on the seat, r = lean
function man(o){const x=o.x??400,y=1120,r=o.lean||0,ph=o.ph||{x:x+92,y:1010,r:12,front:false};
 let b=torso(x,740,196,430,C.jk)+U(`M${x-52},742L${x},${820}L${x+52},742L${x+84},1150H${x-84}Z`,'#fff',{sh:P.pl});
 b+=G(x,985,1.25,0,()=>F(el(0,0,32,30)+rr(-17,20,34,20,6),OL)+F(el(-12,2,9,10)+el(12,2,9,10),'#fff')+L('M-6,30v8M6,30v8',4,'#fff'));
 b+=L(`M${x-56},748L${x-100},860L${x-66},900L${x-84},1140M${x+56},748L${x+100},860L${x+66},900L${x+84},1140`,8);
 for(const s of[-1,1])for(const k of[0,1,2])b+=U(`M${x+s*(112+k*30)-13},${768+k*12}l${13+s*9},-40l${13-s*9},40Z`,'#e6e9ff',{w:6,sh:null});
 const cab=o.plug?'':'';
 const lh=o.lh||{x:x-120,y:1080,r:200,t:'fist'};
 b+=arm(`M${x-168},850Q${x-215},980 ${lh.x},${lh.y-16}`,C.jk,78)+hand(lh.x,lh.y-10,lh.r,lh.t,1.25,C.man,false,'#2c1846');
 const hd=o.head||{};
 const H=manHead(x+(o.hx||0),590+(o.hy||0),1.42,hd);
 const cy=590+(o.hy||0)+(hd.h||0)*46*1.42+30,cx=x+(o.hx||0)+168;
 const cable=o.plug==='out'?`M${cx},${cy}C${cx+70},${cy+160} ${cx+10+(o.pw||0)},${cy+240} ${cx-20+(o.pw||0)*1.5},${cy+300}`:o.plug==='held'?`M${cx},${cy}C${cx+60},${cy+150} ${o.jk.x+60},${o.jk.y-130} ${o.jk.x},${o.jk.y-24}`:`M${cx},${cy}C${cx+80},${cy+150} ${ph.x+110},${ph.y-160} ${ph.x+18},${ph.y-104}`;
 const cabS=L(cable,16)+L(cable,7,C.red)+(o.plug==='out'?jack(cx-20+(o.pw||0)*1.5,cy+318,1,(o.pw||0)*-.5):o.plug==='held'?jack(o.jk.x,o.jk.y,1.1,0):'');
 const ra=arm(`M${x+168},850Q${x+225},1010 ${ph.x+34},${ph.y+62}`,C.jk,78);
 const Ph=phone(ph.x,ph.y,1.05,ph.r,ph.front)+hand(ph.x+16,ph.y+92,-24,'fist',1.15,C.man,false,'#2c1846');
 return legs(x,y,104,C.blue,'#2c1846',86,300)+at(x,1130,r,b+neck(x,690,70,C.man,110)+ra+H+cabS+Ph+(o.over||''))}
function guy(o){const x=o.x??112;return legs(x,1130,46,'#ffb35c','#fff',56,290)+at(x,1130,o.lean||0,torso(x,850,92,300,C.mint)+arm(`M${x-62},930Q${x-90},1040 ${x-20},1070`,C.mint,54)+hand(x-20,1070,60,'fist',.9,C.guy)+arm(`M${x+62},930Q${x+92},1040 ${x+16},1090`,C.mint,54)+hand(x+16,1090,-60,'fist',.9,C.guy)+neck(x,826,50,C.guy)+guyHead(x+(o.hx||0),745+(o.hy||0),.98,o.head||{}))}
function wom(o){const x=o.x??655;return legs(x,1130,34,'#8f3fe6','#ffd166',50,280)+at(x,1130,o.lean||0,torso(x,850,78,300,C.org)+neck(x,822,50,C.wom)+arm(`M${x-54},930Q${x-80},1040 ${x-14},1084`,C.org,50)+hand(x-14,1084,50,'fist',.85,C.wom)+arm(`M${x+54},930Q${x+80},1040 ${x+14},1096`,C.org,50)+hand(x+14,1096,-50,'fist',.85,C.wom)+womHead(x+(o.hx||0),738+(o.hy||0),.96,o.head||{}))}
// granny: k = knitting phase, yb = yarn bounce height, ys = squash
function gran(o){const x=o.x??846,k=o.k||0,kn=Math.sin(k)*9;let c=U([[`M${x-26},1150L${x-28},1290`,40,'butt'],[`M${x+26},1150L${x+28},1290`,40,'butt']],'#ffe0ec')+U(el(x-34,1306,32,20),C.red)+U(el(x+34,1306,32,20),C.red);
 const hx=x+(o.hx||0),hy=838+(o.hy||0)+(o.head?.h||0)*38;
 let b=U(`M${x-66},1040H${x+66}Q${x+104},1160 ${x+92},1206Q${x},1226 ${x-92},1206Q${x-104},1160 ${x-66},1040Z`,'#8f3fe6')+torso(x,930,76,170,'#ff9ccb')+L(`M${x},960V1090`,6,dk('#ff9ccb',.4));
 b+=granHead(hx,hy,.82,o.head||{});
 const cb=`M${hx-90},${hy+22}C${hx-120},${hy+130} ${x-110},1150 ${x-92},${1218}`;
 if(!o.nocord)b+=L(cb,13)+L(cb,6,C.mint);
 if(o.hands==='up'){const t=o.up||0;b+=[-1,1].map(s=>arm(`M${x+s*56},985Q${x+s*110},990 ${x+s*92},${900-t*50}`,'#ff9ccb',46)+needle(x+s*92,872-t*50,s*(20+t*10),.42,95)+hand(x+s*92,900-t*50,s*10,'fist',.8,C.gr,false,'#ff9ccb')).join('')}
 else if(o.hands==='plug'){const w=el=>el;b+=U(`M${x-56},1100Q${x},1088 ${x+56},1100L${x+58},1172Q${x},1190 ${x-58},1172Z`,C.red)+L(`M${x-50},1124Q${x},1114 ${x+50},1124M${x-50},1148Q${x},1138 ${x+50},1148`,5,dk(C.red,.35))+L(`M${x-70},1112L${x+66},1088`,15)+L(`M${x-70},1112L${x+66},1088`,6,'#dfe4ff')+(o.mid||'');const[A,B]=[o.A,o.B];b+=arm(`M${x+58},985Q${x+112},1060 ${B[0]},${B[1]}`,'#ff9ccb',46)+(o.pB||'')+hand(B[0],B[1],-8,'fist',.8,C.gr,false,'#ff9ccb')+arm(`M${x-58},985Q${x-112},1060 ${A[0]},${A[1]}`,'#ff9ccb',46,1)+hand(A[0],A[1],52,'fist',.76,C.gr,false,'#ff9ccb')+(o.pA||'')}
 else{b+=U(`M${x-46},1062Q${x},1050 ${x+46},1062L${x+50},1150Q${x},1168 ${x-50},1150Z`,C.red)+L(`M${x-40},1086Q${x},1076 ${x+40},1086M${x-42},1110Q${x},1100 ${x+42},1110M${x-42},1134Q${x},1124 ${x+42},1134`,5,dk(C.red,.35));
  b+=[-1,1].map(s=>L(`M${x+s*40},${1070+s*kn}L${x-s*46},${984+s*kn}`,15)+L(`M${x+s*40},${1070+s*kn}L${x-s*46},${984+s*kn}`,6,'#dfe4ff')).join('')+[-1,1].map(s=>arm(`M${x+s*58},985Q${x+s*98},1060 ${x+s*48},${1080+s*kn}`,'#ff9ccb',46)+hand(x+s*50,1084+s*kn,-s*50,'fist',.78,C.gr,false,'#ff9ccb')).join('')}
 return c+at(x,1130,o.lean||0,b)}
// long knitting needle held through a fist: knob at the bottom, point at the top
const needle=(x,y,r,s,low=190)=>G(x,y,s,r,()=>U([[`M0,${low}V-330`,26]],C.mint,{dx:-5,dy:0})+U('M-13,-330L0,-392L13,-330Z',C.mint,{sh:null})+U(el(0,low+10,36,36),'#ffd166'));
const cam=(x,y,z,c,r=0)=>`<g transform="translate(540 900) rotate(${r}) scale(${z}) translate(${-x} ${-y})">${c}</g>`;
