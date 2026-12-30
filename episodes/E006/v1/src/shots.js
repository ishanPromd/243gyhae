// ---------- shots ----------
const nod=(q,o={})=>({h:bang(q),b:150*(bang(q)-bang(q-3)),a:Math.sin(q/7)*10,e:'fierce',m:'snarl',...o});
const yarnY=q=>Math.abs(Math.sin(Math.PI*((q%12)/12)));                      // one bounce per beat
const yarnAt=(q,on=1)=>{const j=yarnY(q)*on;return yarn(752,1398-j*60,.86,q*6*on,on?(j<.25?.9-j*3:0):0)};
const strand='M752,1370C770,1300 800,1210 828,1150';
const tss=(q,k=1)=>{const p=q%6/6;return k?[[-1,772,800],[1,936,800]].map(([s,x,y])=>[0,1].map(i=>L(`M${x+s*(6+i*20+p*14)},${y-14-i*6}l${s*9},9l${-s*9},9l${s*9},9`,6,'#fff')).join('')).join(''):''};
const wide=(q,f,s,o={})=>train(f,o.t)+gran(s.gran)+wom(s.wom)+guy(s.guy)+man(s.man)+(s.order?'':'')+bag(880,1390)+L(strand,9)+L(strand,4,C.red)+(s.yarn??yarnAt(q));
const shake=f=>Math.sin(f*1.9)*1.6;
const blinkAt=(q,l)=>l.some(b=>q>=b&&q<b+4);
const notes=(q,t0,x,y,n=4)=>Array.from({length:n},(_,i)=>{const a=(q-t0-i*8);if(a<0)return'';const t=(a%32)/32;return note(x+Math.sin(t*7+i)*34+i*18-20,y-t*330,(.5+t*.7)*(t>.85?(1-t)/.15:1),Math.sin(t*9+i)*16,i%2?'#ff7ab8':'#ffd166')}).join('');

function A(f,q){ // the monster on the bench
 const fear=ease((q-14)/16),l=q>=26&&q<44?-1:0;
 return cam(540+shake(f)*.6,900+shake(f+3),1.03-.03*ease(f/50),wide(q,f,{
  man:{head:nod(q)},
  guy:{lean:-3-fear*4,hx:-fear*12,head:{fx:q<26?26:l?-6:26,px:q>=26&&q<44?-9:10,py:0,brow:-1,m:q%24<12?'wob':'flat',e:blinkAt(q,[22,46])?'calm':'open',sweat:.5+(q%30)/30}},
  wom:{lean:4+fear*3,hx:fear*14,head:{fx:-26,px:-10,brow:-1,m:'wob',e:blinkAt(q,[34])?'calm':'open',sweat:.3+(q%36)/36}},
  gran:{k:q*.9,head:{e:'calm',m:'smile',h:.05*bang(q),r:Math.sin(q/12)*2}}}))}
function B(f,q){ // he stops and looks at you
 const g=q-60,st=g>=12,z=1.62+ease((g-10)/6)*.34,hd=st?{h:.12+settle(g-12,.1),b:settle(g-12,60),e:g<15?'fierce':'one',side:-1,px:g<20?0:-9,py:0,m:g<18?'snarl':'frown',brow:1.2,fx:-ease((g-14)/6)*16,r:-ease((g-14)/6)*5}:nod(q);
 return cam(392+shake(f)*(st?0:1),735,z+(st?settle(g-13,.03):0),wide(q,f,{man:{head:hd},guy:{x:90,lean:-9,head:{fx:22,px:9,brow:-1,m:'wob',sweat:.8}},wom:{lean:9,head:{fx:-22,px:-9,brow:-1,m:'wob'}},gran:{k:q*.9,head:{e:'calm',m:'smile'}}}))}
function Cc(f,q){ // the neighbour gulps, then whistles
 const g=q-96,gl=hump(g,5,9,14),w=g>=14;
 return cam(150,745,2.15,wide(q,f,{man:{x:440,head:{h:.12,e:'one',side:-1,px:-9,m:'frown',brow:1.2,fx:-16,r:-5}},wom:{lean:9,head:{fx:-20,px:-9,brow:-1}},gran:{},
  guy:{x:150,lean:-4,hy:gl*10,head:w?{fx:-20*ease((g-14)/3),px:-9,py:-9,brow:-.6,by:-8,m:'o',mo:11+Math.sin(g)*2,sweat:1.6,lid:.1}:{fx:20,px:9,brow:-1.2,by:-6*(1-gl),m:gl>.2?'flat':'wob',ew:26,eh:30,pr:7,sweat:.4+g*.05}}}))+(w?note(560+(g-14)*8,560-(g-14)*9,.9,-8+g,'#fff'):'')}
function D(f,q){ // the train brakes
 const g=q-120,le=K(g,[[0,0],[3,-3],[9,13],[13,13]]),t=g>13?settle(g-14,-9,.3,.78):le,sp=K(g,[[0,1],[13,.12]]),off=120*62+K(g,[[0,0],[14,560],[24,600]]);
 return cam(540+t*2.4,900+Math.sin(g*2.6)*(g<14?6:2),1.04,wide(q,f,{
  man:{lean:t*.8,head:{h:.1,e:g<4?'fierce':'open',ew:20,eh:22,m:g<4?'snarl':'o',brow:g<4?1:-.4,a:t*5,b:Math.abs(t)*4}},
  guy:{lean:t*1.2,head:{fx:t*1.5,e:'squeeze',m:'wob',brow:-1}},wom:{lean:t*1.1,head:{fx:t*1.5,e:'open',brow:-1,m:'o',mo:18}},
  gran:{k:q*.9,lean:t*.35,head:{e:'calm',m:'smile'}},yarn:yarn(752+t*3,1398,.86,t*12)},{t:{speed:sp,off,swing:t*2.6}}),t*-.18)}
function E(f,q){ // the plug
 const g=q-144,out=g>=16,pull=K(g,[[0,0],[5,0],[14,1]]),i=g-16,sw=out?Math.sin(i*.42)*150*Math.pow(.93,i):0,up=out?K(i,[[0,-75],[4,-215],[9,-150],[14,-168],[20,-160]]):-pull*16;
 const jx=540+(out?sw:0),jy=652+up,tr=pull&&!out?Math.sin(g*3)*pull*5:0;
 let c=stripes(0,[[1200,'#b79cf0']])+F('M0,1100H1080V1920H0Z','#8d68dd')+F('M0,1100H1080V1118H0Z','#6a45c0')+G(180,300,3.2,0,()=>U(rr(-60,-60,120,120,26),'#24104f',{sh:null}))+G(930,300,3.2,0,()=>U(rr(-60,-60,120,120,26),'#24104f',{sh:null}));
 const cab=out?`M${jx+sw*.6+360},-40C${jx+300},260 ${jx+40-sw*.5},${jy-330} ${jx},${jy-70}`:`M${900-pull*250},-40C${860-pull*260},${200} ${540+140*(1-pull)},${330} ${540+tr*.3},${jy-70}`;
 c+=arm('M1130,1900C1000,1720 900,1560 760,1470',C.jk,260);
 c+=G(540+tr,1080,1,K(g,[[0,-1],[14,2],[17,-3],[24,0]]),()=>U(rr(-230,-360,460,860,70),'#3b2a6b')+U(rr(-150,-320,130,130,40),'#2c1846',{w:7})+F(el(-85,-255,38,38),'#0f0724')+F(el(-97,-268,11,11),'#fff')
   +G(10,90,4.2,0,()=>F(el(0,0,32,30)+rr(-17,20,34,20,6),'#fff')+F(el(-12,2,9,10)+el(12,2,9,10),'#3b2a6b')+L('M-6,28v12M6,28v12',4,'#3b2a6b'))+U(rr(-34,-372,68,20,8),'#c9bfee',{w:6,sh:null}));
 c+=L(cab,40)+L(cab,22,C.red);
 c+=G(jx,jy,2.5,out?sw*-.16:tr*.4,()=>(out?U([['M0,20V52',15,'butt']],'#dfe4ff',{sh:null,w:8})+L('M-7,34H7M-7,43H7',4):'')+U(rr(-17,-34,34,58,11),C.red,{w:8})+L('M-8,-20V6',5,lt(C.red,.5)));
 c+=U([[`M770,1420C700,1330 700,1300 762,1240`,110],[`M700,1500C600,1470 480,1480 330,1440`,96],[`M720,1600C600,1580 500,1590 345,1560`,92]],C.man);
 if(out&&i<9)c+=[-150,-100,-55,-20].concat([-125]).map((a,k)=>{const r=a*Math.PI/180,p=70+i*20,l=K(i,[[0,60],[9,0]]);return L(`M${540+Math.cos(r)*p},${690+Math.sin(r)*p}l${Math.cos(r)*l},${Math.sin(r)*l}`,20,'#fff')}).join('');
 return cam(540,900,1+pull*.05-(out?.05*ease(i/3):0),c)}
function Ff(f,q){ // what he is really listening to
 const g=q-180,b=yarnY(g),pop=K(g,[[0,.9],[3,1.05],[6,1]]);
 let c=F('M0,0H1080V1920H0Z','#b79cf0')+F('M0,1300H1080V1920H0Z','#8d68dd');
 c+=arm('M1130,1960C1040,1800 960,1700 820,1590',C.jk,260);
 const i='ps'+ID++;
 c+=G(500,860,pop,-3+Math.sin(g/4)*1.5,()=>U(rr(-360,-640,720,1290,90),'#ff9ccb')+`<clipPath id="${i}"><path d="${rr(-312,-560,624,1130,46)}"/></clipPath><g clip-path="url(#${i})">`+F('M-400,-600H400V600H-400Z','#d8f3ff')+F(el(-190,-400,90,90),'#ffe28a')+U(el(170,-380,70,40)+el(230,-350,60,36),'#fff',{sh:null,w:0})+F('M-400,250Q-150,140 60,230T400,210V600H-400Z','#7fe0b0')+F('M-400,390Q0,320 400,400V600H-400Z','#5fcf9b')
  +[[-220,430],[210,480],[-90,520],[120,360]].map(p=>[0,1,2,3,4].map(k=>F(el(p[0]+Math.cos(k*1.257)*17,p[1]+Math.sin(k*1.257)*17,12),'#fff')).join('')+F(el(p[0],p[1],10),'#ff7ab8')).join('')
  +F(el(0,322,130-b*40,22),'#3fae7d')+bunny(0,110,1.36,Math.sin(g/12*Math.PI)*9,b*80,Math.sin(g/12*Math.PI)*46)+'</g>'+L(rr(-312,-560,624,1130,46),8)+F(rr(-60,-612,120,18,9),OL));
 c+=note(200+Math.sin(g/6)*10,560-g*7,1.7,-12,'#ff7ab8')+(g>5?note(835,820-g*8,1.9,12,'#ffd166'):'')+(g>11?note(250,980-g*7,1.4,10,'#2fd3b4'):'');
 c+=U([[`M860,1540C850,1420 850,1330 838,1250`,118],[`M170,1080L118,1100`,84],[`M172,1210L112,1226`,84],[`M176,1340L126,1350`,80]],C.man);
 return cam(540,900,1.0+g*.0012,c)}
const phS={x:505,y:1000,r:10,front:true};
function Gg(f,q){ // same bench, wrong song
 const g=q-204,look=ease((g-3)/4);
 return cam(540+shake(f)*.5,900+shake(f+3)*.8,1,wide(q,f,{
  man:{head:nod(q),plug:'out',pw:Math.sin(q/12*Math.PI*2)*22,ph:phS,over:notes(q,204,520,900)},
  guy:{lean:-3+look*5,hy:g>=14?Math.abs(Math.sin(g*1.1))*-5:0,head:g<14?{fx:26,px:10,py:look*9,ew:27,eh:31,pr:7,brow:-.8,by:-10*look,m:'o',mo:9}:{fx:22,px:10,py:6,e:g>=28?'squeeze':'open',m:'held',puff:.4+ease((g-14)/18),brow:-.6}},
  wom:{lean:4-look*5,hy:g>=20?Math.abs(Math.sin(g*1.2))*-5:0,head:g<20?{fx:-26,px:-10,py:look*9,ew:27,eh:31,pr:7,brow:-.8,by:-10*look,m:'o',mo:11}:{fx:-22,px:-10,py:6,e:g>=30?'squeeze':'open',m:'held',puff:.4+ease((g-20)/14),brow:-.6}},
  gran:{k:q*.9,head:{e:'calm',m:'smile',h:.05*bang(q),r:Math.sin(q/12)*2}}}))}

// ---------- HAHAHA world ----------
const haha=(a,g,side)=>sticker(letters(a.map((l,i)=>[l,i]).filter(([l,i])=>g+3-i>=0).map(([l,i])=>{const t=g+3-i,s=K(t,[[0,.2],[3,1.2],[5,.95],[7,1]]),j=Math.sin((g+i*4)*.75);return{...l,s:l.s*s,y:l.y+j*13,r:(l.r||0)+j*3}}),'#fff',side));
const lol=(g,k=0)=>Math.abs(Math.sin((g+k)*.62));
function H(f,q){const g=f-240,a=lol(g),b=lol(g,2.4);
 let c=stripes(28,[[70,P.li],[110,P.pu],[40,P.wh],[120,P.in],[80,P.vi],[60,P.pl],[100,P.pu]],g*9);
 const gy=torso(330,1040,250,1000,C.mint)+neck(330,1000,80,C.guy,120)+guyHead(330+a*8,800-a*26,1.95,{r:-9+a*8,e:'squeeze',m:'laugh'})+arm('M150,1230C90,1500 230,1560 330,1500',C.mint,130)+hand(330,1505-a*22,70,'open',2,C.guy);
 const wo=torso(760,1130,220,1000,C.org)+neck(760,1090,80,C.wom,120)+womHead(752-b*8,905-b*26,1.85,{r:9-b*8,e:'happy',m:'laugh'})+arm('M900,1330C1030,1330 1010,1210 945,1130',C.org,120)+hand(945,1142-b*14,-30,'open',1.6,C.wom);
 c+=haha(word([[150,380,1.35,-10],[290,330,1.35,4],[430,305,1.35,-5],[570,305,1.35,5],[710,330,1.35,-4],[845,380,1.35,9]]),g,'#ff5a5f');
 c+=sticker(gy)+sticker(wo)+drop(120,640-a*20,1.5,-20)+drop(930,720-b*20,1.5,24)+drop(560,690+b*20,1.1,10);
 return cam(540,900,1.08-.08*ease(g/5),c,K(g,[[0,-4],[5,0]]))}
function I(f,q){const g=f-260,a=lol(g),b=lol(g,2);
 let c=stripes(-52,[[90,P.pu],[50,P.pl],[130,P.vi],[30,P.wh],[90,P.in],[70,P.li]],-g*9);
 const boss=torso(690,820,250,1300,'#3f7bff')+U('M600,828L690,1010L780,828L752,806H628Z','#fff',{sh:P.pl})+U('M668,850H712L728,1160L690,1210L652,1160Z',C.red)+neck(690,770,80,SK.b,120)
  +simpleHead(690+a*8,570-a*26,1.85,{skin:SK.b,r:10-a*9,e:'happy',m:'laugh'},'short','#7a7596')+arm('M500,1010C400,1130 470,1290 640,1300',"#3f7bff",130)+hand(640,1300-a*24,80,'open',1.9,SK.b);
 const kid=torso(300,1330,180,900,'#ffd166')+neck(300,1290,70,SK.c,100)+simpleHead(300-b*8,1120-b*30,1.75,{skin:SK.c,r:-10+b*9,e:'squeeze',m:'laugh'},'curly','#3a1f4a')+arm('M440,1480C540,1420 520,1330 500,1280','#ffd166',104)+hand(500,1290,14,'point',1.5,SK.c);
 const col=[[165,330,1.3,-8],[250,470,1.3,8],[160,615,1.3,-6],[250,755,1.3,8]];
 c+=haha(col.map((p,i)=>({c:'HA'[i%2],x:p[0]+20,y:p[1],s:p[2],r:p[3]})),g,'#ff8a3d')+sticker(boss)+sticker(kid)+drop(905,420-a*20,1.5,24)+drop(470,480+b*14,1.2,-16)+drop(120,1010-b*18,1.2,-24);
 return cam(540,900,1.08-.08*ease(g/5),c,K(g,[[0,4],[5,0]]))}
function J(f,q){const g=f-280,h=nod(q);
 let c=stripes(0,[[100,P.vi],[60,P.in],[100,P.pu],[40,P.wh],[110,P.li],[60,P.pl]],g*7);
 const m=torso(499,930,330,1300,C.jk)+U('M410,936L499,1080L588,936L640,2000H358Z','#fff',{sh:P.pl})+L('M405,940L330,1130L390,1200L350,1700M593,940L668,1130L608,1200L648,1700',12)+[-1,1].map(s=>[0,1,2].map(k=>U(`M${499+s*(190+k*50)-22},${965+k*18}l${22+s*14},-66l${22-s*14},66Z`,'#e6e9ff',{sh:null,w:8})).join('')).join('')+neck(499,850,120,C.man,180)+manHead(499,690,2.05,h);
 const bs=[[165,1290,1,0],[499,1370,1.05,6],[835,1290,1,3]].map((p,i)=>{const b=yarnY(q+p[3]);return sticker(bunny(p[0],p[1],p[2],Math.sin((q+i*8)/12*Math.PI)*14,b*70,Math.sin((q+i*5)/6*Math.PI)*40),{b:6})}).join('');
 c+=haha(word([[130,420,1,-14],[262,340,1.05,-6],[425,300,1.1,-3],[580,300,1.1,4],[735,340,1.05,7],[868,420,1,14]]),g,'#2fd3b4');
 c+=sticker(m)+bs+note(140,860-g*8,1.6,-14,'#ff7ab8')+note(850,820-g*8,1.7,14,'#ffd166');
 return cam(540,900,1.08-.08*ease(g/5),c)}

function Kk(f,q){ // he hears the laughing stop
 const g=q-300,dn=ease((g-8)/4),up=ease((g-22)/4),see=dn*(1-up),jy=1330-ease((g-13)/6)*285;
 const z=1.72+ease(g/30)*.08;
 return cam(410,770,z,wide(q,f,{
  man:{plug:'held',jk:{x:330,y:jy+settle(g-19,-10)},ph:{x:560,y:1060,r:12,front:true},lh:{x:330,y:jy+60,r:0,t:'fist'},
   head:{h:.05+see*.55,b:0,e:blinkAt(g,[6,28,31])?'calm':'open',ew:25,eh:28,pr:g<8?7:8,px:up?up*2:-see*7,py:see*10,brow:-.7,by:-6,bw:12,m:g<20?'flat':'wob',blush:ease((g-20)/10),fx:-see*8}},
  guy:{lean:2,head:{fx:24,px:9,e:'open',ew:26,eh:30,pr:7,brow:-1,m:'held',puff:1}},wom:{lean:-1,head:{fx:-24,px:-9,e:'open',ew:26,eh:30,pr:7,brow:-1,m:'held',puff:1}},gran:{k:q*.9}}))+(g>24?drop(745,520+(g-24)*9,1.3,6):'')}
function Ll(f,q){ // but the metal is still playing
 const g=q-336,off=g>=12,r1=ease((g-20)/3),r2=ease((g-23)/3),r3=ease((g-26)/3),pt=ease((g-7)/4),sq=hump(g,8,11,14);
 const ph={...phS,front:!off,y:phS.y+sq*8};
 return cam(540+ease((g-28)/16)*60,900+ease((g-28)/16)*40,1+ease((g-28)/16)*.1,wide(q,f,{
  man:{plug:'held',jk:{x:250,y:1000},lh:{x:250,y:1056,r:0,t:'fist'},ph,over:off?'':notes(q,320,540,900),
   head:{h:.05+(g<14?.35*pt:.35*(1-ease((g-14)/3))),e:blinkAt(g,[17,38])?'calm':'open',ew:24,eh:27,pr:8,px:r1*10+(g<14?6*pt:0),py:g<14?9*pt:r1*5,fx:r1*30,brow:-.8,by:-6-r1*8,bw:12,m:r1?'o':'wob',mo:11,blush:1-r1*.6}},
  guy:{lean:r2*3,hx:r2*8,head:{fx:24,px:10,py:r2*4,e:blinkAt(g,[14])?'calm':'open',ew:26,eh:30,pr:7,brow:-1,by:-r2*8,m:r2?'o':'held',mo:11}},
  wom:{lean:-1+r3*2,head:{fx:lerp(-24,30,r3),px:lerp(-9,10,r3),py:r3*6,e:blinkAt(g,[31])?'calm':'open',ew:26,eh:30,pr:7,brow:-1,by:-r3*8,m:r3?'o':'flat',mo:12}},
  gran:{k:q*.9,head:{e:'calm',m:'smile',h:.05*bang(q),r:Math.sin(q/12)*2}}})+(g>=14?tss(q):''))}
function M(f,q){ // the sweetest person on the train
 const g=q-384,stop=g>=10,o=ease((g-12)/3),rch=ease((g-18)/6),pull=ease((g-29)/3),x=846,hx=846,hy=838;
 const B=[lerp(x+46,x+62,rch),lerp(1084,1110,rch)],px=B[0]-4,py=B[1]-52,jx=px-8-pull*70,jy=py-74-pull*46,A=[lerp(x-46,jx-34,rch),lerp(1084,jy+22,rch)];
 const cord=(a,b)=>{const d=`M${hx-90},${hy+22}C${hx-170},${1000} ${a-90},${b-110} ${a},${b-24}`;return L(d,13)+L(d,6,C.mint)};
 let w=train(f,{});
 w+=wom({x:600,lean:3,head:{fx:30,px:10,py:4,ew:26,eh:30,pr:7,brow:-1,m:'o',mo:12,e:blinkAt(g,[22])?'calm':'open'}})
 +gran({nocord:rch>0,hands:rch>0?'plug':'knit',A,B,pB:rch>0?phone(px,py,.72,6,false):'',pA:cord(jx,jy)+jack(jx,jy,.8,-pull*24,C.mint),k:stop?9:q*.9,lean:pull*2,
  head:{e:g<12?'calm':g>=20?'happy':'open',ew:19,eh:21,pr:10,px:-3,m:'smile',fx:-12*o,h:stop?hump(g,28,31,35)*.12:.05*bang(q),r:-5*o,by:-4*o,brow:-.3}})
 +bag(880,1390)+L(strand,9)+L(strand,4,C.red)+yarnAt(stop?383:q,stop?0:1)+(stop?'':tss(q));
 if(pull>0&&g<36)w+=[-60,-90,-120].map(a=>{const r=a*Math.PI/180,p=34+(g-29)*5;return L(`M${px+Math.cos(r)*p},${py-70+Math.sin(r)*p}l${Math.cos(r)*16},${Math.sin(r)*16}`,8,'#fff')}).join('');
 const zi=ease((g-15)/9);return cam(lerp(790,862,zi),lerp(985,960,zi),lerp(2,2.75,zi)+g*.002,w)}
function Nn(f,q){ // the real metal head
 const g=f-420,h=bang(q),z=1+hump(f%12,0,1,8)*.045,by=h*40,loose=1;
 let c=stripes(-18+Math.floor(g/24)*36,[[60,P.wh],[110,P.pu],[90,P.in],[50,P.li],[120,P.vi],[40,'#ff4d6d'],[90,P.in]],g*16);
 const sp=(x,y,s,r)=>G(x,y,s,r,()=>U('M30,-150L-60,20H0L-34,150L70,-30H8Z','#ffd166',{w:9}));
 const j=Math.floor(q/4)%3*7;
 let b=torso(499,1030,235,1100,'#ff9ccb')+L('M499,1100V1900',12,dk('#ff9ccb',.4))+[1180,1330,1480].map(y=>U(el(499,y,16),'#8f3fe6',{w:6,sh:null})).join('')+neck(499,980,90,C.gr,120)
  +[-1,1].map((s,i)=>{const t=bang(q+6),x=499+s*330,y=930-t*150;return arm(`M${499+s*180},1190Q${499+s*370},1240 ${x},${y}`,'#ff9ccb',130)+needle(x,y-70,s*(24+t*16),1)+hand(x,y,s*8,'fist',2,C.gr,false,'#8f3fe6')}).join('')
  +granHead(499,740,2.05,{loose:1,h,b:170*(bang(q)-bang(q-3)),a:Math.sin(q/5)*26,e:h>.5?'squeeze':'fierce',m:'roar',brow:1.1,bw:13});
 c+=sp(120,420+j,1.1,-14)+sp(890,400-j,1.1,18)+sticker(b)+sp(110,1390-j,.9,12)+sp(900,1400+j,.9,-12);
 return cam(540+Math.sin(f*2.3)*7,900+Math.cos(f*2.9)*7,z*K(g,[[0,1.35],[4,.97],[7,1]]),c)}
function O(f,q){ // the first picture again, with one change
 const g=q-468,t=Math.sin(q*1.5)*3;
 const pi=ease((g-10)/22);return cam(540+shake(f)*.6+pi*46,900+shake(f+3)+pi*20,1+pi*.09,train(f)+guy({x:70,lean:-6,head:{fx:26,px:10,ew:26,eh:30,pr:7,brow:-1.2,m:'wob',sweat:.4+(q%30)/30}})
  +wom({x:560,lean:-9,head:{fx:22,px:10,ew:26,eh:30,pr:7,brow:-1.2,m:'wob',sweat:.7+(q%24)/30}})
  +man({x:318,lean:-5,hx:t,plug:'in',ph:{x:360,y:960,r:-14,front:true},lh:{x:270,y:985,r:62,t:'fist'},head:{h:.1,a:t*2,e:blinkAt(g,[16])?'calm':'open',ew:27,eh:31,pr:7,px:10,py:2,fx:26,brow:-1.2,by:-8,bw:12,m:'wob',blush:.5,top:drop(-120,-90+(q%30)*2,.8,14)+drop(112,-110+((q+12)%30)*2,.8,-14)}})
  +gran({hands:'up',up:bang(q+6),head:{loose:1,h:bang(q),b:170*(bang(q)-bang(q-3)),a:Math.sin(q/5)*14,e:'fierce',m:'roar',brow:1,bw:11}})+bag(880,1390)+yarnAt(q))}
const SH=[[0,A],[60,B],[96,Cc],[120,D],[144,E],[180,Ff],[204,Gg],[240,H],[260,I],[280,J],[300,Kk],[336,Ll],[384,M],[420,Nn],[468,O]];
function frame(f){ID=0;S=1;let s=SH[0];for(const x of SH)if(f>=x[0])s=x;return s[1](f,f-f%2)}
window.draw=f=>show(frame(f));
