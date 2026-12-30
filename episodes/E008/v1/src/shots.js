const N=532,NX=326;
const drv=(o={},x=42,y=-150)=>()=>G(x,y,.82,0,()=>shp('M-34,40Q-40,4 -18,0H18Q40,4 34,40Z',C.shirt,{w:W})+mhead(o));
const walkman=f=>-60+f*1.15;
const back=(f,o={})=>place({f,walk:walkman(f)})+(o.l===0?'':carF(540-NX+(o.lx||0),1240+(o.ly||0),o.ls||1,C.gray,{gray:1,fold:1,lit:o.ll}))+(o.r===0?'':carF(540+NX+(o.rx||0),1240+(o.ry||0),o.rs||1,C.gray,{gray:1,fold:1,lit:o.rl}));
const kids=(f,o={})=>kid(0,790,1640,.92,{back:1,cone:1,R:[30,-72+(o.lick?-10:0)],hr:o.lick?8:0,...o.a})+kid(1,880,1648,.86,{back:1,cone:o.drop?0:1,...o.b});
const wave=(q,k)=>{const u=(q>>2)%2;return k?{L:[-58,u?-250:-214],R:[58,u?-214:-250],wh:u,hx:u?2:-2}:{L:[-46,-232],R:[46,-232],wh:0}};
// 1 wide, locked: the car backs up, stops, backs up
function s1(f,q){const p=K(q,[[0,0],[34,.45],[60,.45],[88,.8]]),mv=q<34||q>=60&&q<88,j=settle(q-34,5,.5,.7)+settle(q-88,5,.5,.7);
 return cam(540,1130,.86,back(f)+carF(lerp(606,540,p)+(mv?Math.sin(q*.5)*2:0),lerp(1440,1240,p),lerp(1.42,1,p),C.car,{dip:j+(mv?(q>>1)%2:0),r:lerp(-1.6,0,p),fold:p>.5?0:0,inside:mv?drv({back:1},38):drv({m:q<60?'bite':'smirk',e:q%60>50?'shut':'open',px:-1,b:1,sweat:q>40&&q<60})})+guide(120,1500,.84,wave(q,mv))+kids(f,{lick:q>40&&q<52}))}
// 2 straight down, tilted
const capT=(x,y,s,c,v)=>G(x,y,s,0,()=>F(el(6,6,40,30),'#00000022')+(v?shp(el(0,0,44,24),v,{w:W}):'')+shp(el(0,0,24,25),c,{w:W}));
function s2(f,q){const g=q-108,p=K(g,[[0,0],[16,.55],[22,.55],[34,1]]),x=lerp(500,540,p),y=lerp(1560,905,p);let c=F('M-600,-600H1700V2600H-600Z',PAPER);
 for(const X of[-246,16,278,802,1064,1326].map(v=>v))c+=F(`M${X-131+0},560h9V1180h-9Z`,'#fff')+lin(`M${X-131},560V1180M${X-122},560V1180`,2.4,C.g2);
 c+=F('M671,560h9V1180h-9ZM400,560h9V1180h-9Z','#fff')+lin('M-600,556H1700',3,C.g)+lin('M-600,520H1700',2.4,C.g2);
 c+=carT(278,900,1.6,0,C.gray,{gray:1,fold:1})+carT(802,905,1.6,0,C.gray,{gray:1,fold:1});
 c+=`<g opacity=".5">${lin(`M${x-95},${y+260}Q470,1700 380,2100M${x+95},${y+260}Q660,1700 570,2100`,7,C.g2)}</g>`+carT(x,y,1.6,lerp(-13,0,p),C.car,{st:g<30?K(g,[[0,24],[16,-20],[30,0]]):0,stop:g>=34||g>=16&&g<22});
 const u=(q>>2)%2;c+=G(270,1390,1.2,-14,()=>tube(`M-30,0L${u?-80:-60},${u?-34:-64}`,16,C.gray,W)+tube(`M30,0L${u?60:80},${u?-64:-34}`,16,C.gray,W)+capT(0,0,1,'#fff',C.vest))+capT(820,1600,1,C.kidA,PAPER)+capT(915,1580,.95,C.hair,C.kidB)+shp(el(858,1560,10,10),'#ff9fb8',{w:3})+shp(el(952,1540,10,10),'#a8e3c4',{w:3});
 return cam(540,1080,1.0,c,-14)}
// 3 the painted close-up: two mirrors, one leaf
function bris(d,n,len,w,c,seed,out=1){const P=pts(d),m=P.length-1;let s='',cx=0,cy=0;P.forEach(p=>{cx+=p[0]/P.length;cy+=p[1]/P.length});for(let i=0;i<n;i++){const k=rnd(i+seed)*m|0,[x,y]=P[k],a=Math.atan2(y-cy,x-cx)+(rnd(i*3+seed)-.5)*.7,l=len*(.35+rnd(i*7+seed)),b=w*(.5+rnd(i+seed*2)),ca=Math.cos(a),sa=Math.sin(a);s+=`M${(x-ca*l*.4-sa*b).toFixed(0)},${(y-sa*l*.4+ca*b).toFixed(0)}L${(x+ca*l*out).toFixed(0)},${(y+sa*l*out).toFixed(0)}L${(x-ca*l*.4+sa*b).toFixed(0)},${(y-sa*l*.4-ca*b).toFixed(0)}Z`}return F(s,c)}
function s3(f,q){const g=q-148,gap=K(g,[[0,150],[36,20],[43,17]]),sd=(f>>1)%3,j=Math.sin(f*2.9)*2;
 let c=`<defs><radialGradient id="bg" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#b3263e"/><stop offset=".4" stop-color="#541025"/><stop offset="1" stop-color="#14040b"/></radialGradient><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7ff0b8"/><stop offset=".35" stop-color="#14a06c"/><stop offset="1" stop-color="#033a2a"/></linearGradient><linearGradient id="mk" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2efe9"/><stop offset=".4" stop-color="#96939a"/><stop offset="1" stop-color="#2c2932"/></linearGradient><filter id="bl"><feGaussianBlur stdDeviation="26"/></filter></defs>`+F('M-100,-100H1180V2020H-100Z','url(#bg)');
 for(let i=0;i<26;i++){const y=rnd(i)*1920,x=rnd(i+40)*1080,l=120+rnd(i+9)*420;c+=F(`M${x-l},${y}Q${x},${y-10} ${x+l},${y-4}Q${x},${y+8} ${x-l},${y}Z`,i%3?'#ff8a7a18':'#ffd9c022')}
 const M='M0,-330C-180,-400 -470,-360 -560,-200C-620,-60 -600,190 -500,300C-380,400 -130,380 -10,310C40,180 40,-200 0,-330Z',MI='M-40,-270C-190,-320 -420,-290 -490,-170C-540,-50 -520,150 -440,240C-340,310 -150,300 -50,250C-14,130 -14,-160 -40,-270Z';
 const mir=(x,k,fill,refl)=>`<g transform="translate(${x} 960) scale(${k} 1)">`+(LS=1,F(M,'#000','filter="url(#bl)" opacity=".75" transform="translate(-20 50)"')+F('M-520,60C-700,90 -800,220 -900,260V470C-760,430 -620,330 -480,290Z',fill)+ink('M-520,60C-700,90 -800,220 -900,260M-900,470C-760,430 -620,330 -480,290',12)+bris(M,240,70,6,'#14040b',sd)+F(M,fill)+bris(M,150,56,4,'#ffffffaa',sd+7,.35)+bris(M,100,60,4,'#ff9a7a99',sd+4,.5)+ink(M,14)+F(MI,'#1b1a26')+`<clipPath id="r${ID}"><path d="${MI}"/></clipPath><g clip-path="url(#r${ID++})">${refl}${F('M-420,-400L-300,-400L-470,400L-590,400Z','#ffffff22')}</g>`+ink(MI,8))+'</g>';
 c+=mir(540-gap/2+j,1,'url(#mk)',F('M-700,-400H100V60H-700Z','#8c8a99')+F('M-700,60H100V400H-700Z','#4d4a58')+F('M-420,60V-80H-330V-150H-250V60Z','#5f5c6c'));
 c+=mir(540+gap/2-j,-1,'url(#mg)',F('M-700,-400H100V400H-700Z','#f3d9c2')+`<g transform="translate(-270 210) scale(-6.2 6.2)">${(LS=5,mhead({e:g>20?'squint':'wide',px:.9,b:1.4,m:'bite',sweat:1}))}</g>`);LS=1;
 c+=F(`M${540-gap/2-6},560L${540},520L${540+gap/2+6},560L${540+gap/2},1330L540,1380L${540-gap/2},1330Z`,'#fff3d8',`opacity="${.15+.5*(1-gap/150)}" filter="url(#bl)"`);
 const ly=K(g,[[4,260],[20,700],[40,1500]]),lr=K(g,[[4,-50],[18,40],[24,88],[43,92]]);c+=G(540+Math.sin(g*.3)*K(g,[[0,90],[20,8],[43,2]]),ly,2.6,lr,()=>shp('M-34,0C-20,-20 14,-22 36,0C14,20 -20,20 -34,0Z','#ffb02e',{w:4})+ink('M-44,0L30,0M-8,0L6,-10M2,0L16,9',3));
 return cam(540,960,1+g*.0022,c)}
const parked=(f,o={})=>carF(540,1240,1,C.car,{fold:1,...o});
// 4 same wide: perfect. nobody breathes. plop
function s4(f,q){const g=q-192,p=ease((g-20)/6),t=Math.max(0,g-22);
 return cam(540,1130,.86,back(f)+parked(f,{dip:settle(g,7,.5,.75),inside:drv({m:'smile',px:0,e:g>32&&g<36?'shut':'open'})})+guide(120,1500,.84,g<34?{L:[-34,-120],R:[34,-120],wh:0,hx:4}:{L:[-40+((q>>1)%2)*14,-168],R:[40-((q>>1)%2)*14,-168],wh:0})+kids(f,{drop:g>=20,b:{cr:g>=16?ease((g-16)/6)*70:0}})+(g>=20?shp(g<28?el(915,1575+t*t*1.9>1652?1652:1575+t*t*1.9,10,10):'M886,1654Q890,1642 906,1645Q914,1634 924,1645Q942,1642 942,1654Q914,1662 886,1654Z','#a8e3c4',{w:3}):''))}
// 5 closer, through the windscreen: tk. tk.
function s5(f,q){const g=q-236,hit=(a)=>g>=a&&g<a+4?1:0,r=hit(8)+hit(15),l=hit(29)+hit(36),x=K(g,[[18,42],[26,-42],[42,-42],[48,0]]);
 const o=g<18?{fx:.7,px:1,m:'flat',b:.2}:g<42?{fx:-.7,px:-1,m:g<29?'flat':'bite',b:-.5}:{m:'flat',px:0,e:g>=52&&g<55?'shut':'open',b:g>56?-1:undefined};
 return cam(540,1122,2.05,back(f)+parked(f,{r:(r-l)*.5,dr:r*21,dl:l*21,inside:drv({...o,hr:0},x+(r-l)*5,-150)})+[[r,1],[l,-1]].map(([v,k])=>v?lin(`M${540+k*163},1066l${k*12},-20M${540+k*170},1080l${k*22},-8M${540+k*170},1098l${k*20},8`,4):'').join(''))}
// 6 between the two cars
function s6(f,q){const g=q-300,n=[4,13,22,31].reduce((a,t)=>a+ease((g-t)/3),0),sh=[4,13,22,31].some(t=>g>=t&&g<t+4)?Math.sin(f*2.4)*5:0,z=2.5+n*.42,w=.6;
 let c=F('M0,0H1080V1920H0Z',PAPER)+lin('M300,700H800',3,C.g)+lin('M470,700V640M620,700V640',2.6,C.g2)+F('M360,1920L480,700H600L720,1920Z','#e2e2cb');
 const y=1010+n*110;
 c+=`<g transform="translate(${540+sh} ${y}) scale(${w} 1.16)">`+G(0,0,z,0,()=>shp('M-34,520Q-44,20 -26,4H26Q44,20 34,520Z',C.shirt,{w:W,sh:'M8,0H60V540H-40V480Q20,200 8,0Z',sc:'#a51f2055'})+(g<33?[60,95,130].map(v=>shp(el(0,v,4.5,2.6),'#fff',{w:2})).join(''):[95,130].map(v=>shp(el(0,v,4.5,2.6),'#fff',{w:2})).join(''))+tube('M30,20Q46,-20 40,-70',11,PAPER,W)+shp(el(40,-74,9,8),PAPER,{w:W})+`<g transform="translate(0 0) rotate(${sh*.6})">`+mhead({e:g<4?'wide':sh?'squeeze':'wide',px:0,py:.6,m:sh?'bite':'wob',b:-1.2,red:1,sweat:1,q:10})+'</g>')+'</g>';
 // car sides, huge, cut by the frame
 const L=470-n*34-(sh?6:0),R=610+n*34+(sh?6:0);
 c+=shp(`M-60,560L${L-10},700C${L+40},900 ${L-20},1300 ${L-200},1960H-60Z`,C.car,{w:9,sh:`M-60,1300Q${L-160},1240 ${L},1000L${L-60},1960H-60Z`,sc:'#00000030'})+shp(`M-60,300L${L-70},560L${L-10},700L-60,860Z`,C.glass,{w:8})+lin(`M-60,1010Q${L-120},990 ${L+6},880`,6)+shp(rr(L-190,1050,96,26,12),C.car2,{w:6});
 c+=shp(`M1140,560L${R+10},700C${R-40},900 ${R+20},1300 ${R+200},1960H1140Z`,C.gray,{w:9,sh:`M1140,1300Q${R+160},1240 ${R},1000L${R+60},1960H1140Z`,sc:'#00000030'})+shp(`M1140,300L${R+70},560L${R+10},700L1140,860Z`,'#dcdcd2',{w:8})+lin(`M1140,1010Q${R+120},990 ${R-6},880`,6)+shp(rr(R+100,1050,96,26,12),C.gray2,{w:6});
 if(g>=33){const t=g-33;c+=G(540+t*26,1330-t*62+t*t*3.4,3,t*50,()=>shp(el(0,0,9,8),'#fff',{w:3.4})+F(el(-2.5,0,1.4,1.4)+el(2.5,0,1.4,1.4),INK))}
 return c}
// 7 the kids try not to laugh. they fail. (no letters, no stripes)
function s7(f,q){const g=q-344,b=g>=15,tr=b?0:Math.sin(f*2.7)*(1+g*.25),u=b?Math.abs(Math.sin(g*.75)):0,v=b?Math.abs(Math.sin(g*.75+1.1)):0;
 let c=F('M0,0H1080V1920H0Z',PAPER)+lin('M-20,900H1100',3.4,C.g)+lin('M-20,940H400M520,940H1100',2.6,C.g2);
 if(b){const r=K(g,[[15,100],[19,470],[31,500]]);c+=F(el(540,1010,r,r*.94),'#ffc9a8')+[0,1,2,3,4,5,6,7,8,9,10,11].map(i=>{const a=i*.5236+.2,l=(g%4)*16;return lin(`M${540+Math.cos(a)*(r+30+l)},${1010+Math.sin(a)*(r*.94+30+l)}q${Math.cos(a+1.3)*34},${Math.sin(a+1.3)*34} ${Math.cos(a)*62},${Math.sin(a)*62}`,8,i%2?C.kidA:C.kidB)}).join('')}
 c+=kid(0,390+tr*2,1330+u*10,3.3,{cone:1,cr:b?20:0,R:[34,-70],r:b?-9+u*5:0,hr:b?-10+u*8:tr,bob:b?u*7:0,tears:b,h:b?{e:'happy',m:'yell',red:1}:{e:g>5?'squeeze':'open',m:'puff',red:1,px:1}});
 c+=kid(1,725-tr*2,1330+v*10,3.2,{cone:0,R:[34,-60],L:b?[-6,-60]:[-26,-48],r:b?9-v*5:0,hr:b?10-v*8:-tr,bob:b?v*7:0,tears:b,h:b?{e:v>.5?'squeeze':'happy',m:'yell',red:1}:{e:g>8?'squeeze':'wide',m:'puff',red:1,px:-1}});return c}
// 8 the wide again: pop, pride, beep beep
function s8(f,q){const g=q-376,pop=cl((g-4)/7),ex=ease((g-50)/13),el2=ease((g-60)/13);let m='';
 const X=lerp(706,560,pop),Y=lerp(1230,1520,pop)-Math.sin(pop*PI)*170;
 if(g>=4&&g<11)m=man(X,Y,.8+.2*pop,{air:1,r:pop*330,L:[-60,-190],R:[60,-190],feet:[[-30,-10],[34,-6]],h:{e:'wide',m:'yell',b:-1}});
 else if(g>=11&&g<18)m=F(el(560,1524,120,11),'#00000024')+G(470,1500+settle(g-11,-5),1,90,()=>man(0,20,1,{air:1,L:[-44,-190],R:[44,-190],feet:[[-24,0],[24,0]],h:{e:'squeeze',m:'flat',q:-8}}));
 else if(g>=18){const up=g<24?0:K(g,[[24,0],[28,1.12],[31,1],[58,1],[72,0]]);m=man(560,1522,1.02,{lean:g<20?14:settle(g-28,3),L:[lerp(-42,-66,up),lerp(-92,-236,up)],R:[lerp(42,66,up),lerp(-92,-236,up)],hy:0,h:g<24?{e:'shut',m:'flat',q:-8}:g<50?{e:'happy',m:'yell',b:-.6}:{e:'open',px:g<60?1:-1,fx:g<60?.7:-.7,m:g<56?'smile':'flat',b:g>64?-1:undefined}})}
 const gx=120-ease((g-14)/26)*330,gw=Math.sin(g*.55)*14;
 return cam(540,1130,.86,back(f,{r:g<64?1:0,l:g<74?1:0,rl:g>=44&&g<47||g>=49,ll:g>=54&&g<57||g>=59,rx:ex*620,ry:ex*170,rs:1+ex*.35,lx:-el2*640,ly:el2*170,ls:1+el2*.35})+parked(f,{r:g>=4&&g<12?settle(g-4,1.4):0,dip:settle(g-4,5)})+(gx>-100?guide(gx,1500,.84,{L:[-34-gw,-112],R:[34-gw,-112],bob:Math.abs(gw)*-.3}):'')+m+kids(f,{drop:1,a:{hr:g>50&&g<62?9:g>=62?-9:0},b:{hr:g>50&&g<62?9:g>=62?-9:0}}))}
// 9 from very high: the whole car park. every place is free
function s9(f,q){const g=q-452;let c=F('M-900,-900H2000V2900H-900Z',PAPER);const s=.5,w=84,h=176,CX=540,CY=930;
 let d='',wh='';for(let r=-5;r<=5;r++){const y=CY+r*330;for(let i=-9;i<=9;i++){const x=CX+i*w-w/2;wh+=`M${x-3},${y-h/2}h6v${h}h-6Z`;d+=`M${x-3},${y-h/2}v${h}M${x+3},${y-h/2}v${h}`}wh+=`M${CX-9.5*w},${y-h/2-5}h${19*w}v6h${-19*w}Z`}
 c+=F(wh,'#fff')+`<path d="${d}" stroke="${C.g}" stroke-width="2.2" fill="none"/>`;
 c+=carT(CX,CY,s,0,C.car,{fold:1});
 const T=[[4,1250,1066,-90],[16,860,1066,-90],[24,700,1064,-90],[30,628,1030,-10],[38,CX+w-7,CY+2,0]];const k=i=>K(g,T.map(v=>[v[0],v[i]]));const rot=K(g,[[4,90],[24,90],[31,14],[38,0]]);
 c+=capT(CX-30,CY+128,.5,C.hair,C.shirt)+capT(CX+112,CY+222,.36,C.kidA,PAPER)+capT(CX+142,CY+220,.34,C.hair,C.kidB);
 if(g>=2)c+=carT(k(1),k(2)-0,s,rot,C.gray,{gray:1,fold:1,door:g>=48&&g<52?16:0,stop:g>=36});
 if(g>=40&&g<46)c+=lin(`M${CX+36},${CY-100}l-8,-18M${CX+42},${CY-104}v-20M${CX+48},${CY-100}l9,-17`,3.4);
 const bx=-100+g*22;c+=F(`M${bx},${520+g*4}q-24,${(q>>2)%2?-22:-8} -52,-6q30,2 40,16q-6,14 -2,22q10,-8 14,-20q22,-6 46,8q-18,-24 -46,-20Z`,'#0000001c');
 return cam(560,945,1.4+g*.0009,c,-11)}
// 10 his face
function s10(f,q){const g=q-510;let c=place({f,walk:undefined}).replace(/<path[^>]*#fff[^>]*>/g,'');c=F('M0,0H1080V1920H0Z',PAPER)+lin('M-20,800H1100',3.4,C.g)+carF(700,860,.62,C.car,{fold:1})+carF(890,860,.62,C.gray,{gray:1,fold:1});
 const tw=g>=7&&g<9||g>=11&&g<13;return c+G(420,1420,4.6,tw?-1:0,()=>{LS=3.6;return shp('M-54,140Q-60,30 -26,12H26Q60,30 54,140Z',C.shirt,{w:W*1.6})+`<g transform="translate(0 6)">${mhead({e:'open',px:0,m:g>=11?'wob':'flat',q:-6,b:g>=11?-.8:undefined})}${tw?F('M4,-38h20v18h-20Z',PAPER)+lin('M6,-27Q13,-24 21,-28',4):''}</g>`})}
const SH=[[0,s1],[108,s2],[148,s3],[192,s4],[236,s5],[300,s6],[344,s7],[376,s8],[452,s9],[510,s10]];
window.draw=f=>{ID=0;LS=1;let s=SH[0];for(const x of SH)if(f>=x[0])s=x;show(s[1](f,f-f%2))};
