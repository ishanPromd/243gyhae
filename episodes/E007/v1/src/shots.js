const N=492,FL=1400;
const crowd=(o={})=>gray(0,95,1366,.9,{bob:o.a||0,r:o.r||0})+gray(1,205,1372,.88,{bob:o.b||0,r:o.r||0})+gray(2,40,1452,.98,{bob:o.c||0,r:o.r||0});
const bl=(q,l)=>l.some(b=>q>=b&&q<b+4)?{e:'shut'}:{};
// ---- looking out through the glass ----
function inside(f,q,o){const a=o.ang,px=Math.sin(a*PI/180)*2.6;let c=F('M0,0H1080V1920H0Z',PAPER);
 c+=ink('M-60,1500H1140',4,'#8b8b80')+`<g opacity=".55">${gray(0,120,1640,1.7)+gray(1,955,1660,1.7)}</g>`;
 const p=o.press||0;
 c+=G(540+(o.hx||0),1190+(o.hy||0),3.5,o.hr||0,()=>{LS=1.75;return shp('M-60,86Q0,70 60,86Q112,110 124,240H-124Q-112,110 -60,86Z',COL.hood,{w:6,sh:'M30,60H200V300H-150V200Q40,190 30,60Z',sc:'#2a158055'})+head({px:cl(px+(o.px||0),-1,1),py:o.py??-.75,a:33+p*2,b:41,pr:6,...o.h})},1);
 c+=F(el(560,1500,150,70),'#ffffff66'); // breath on the glass
 for(const s of[-1,1])c+=G(540+s*395,1390+(s>0?o.tap||0:0),2.6,s*16,()=>{LS=1.7;return tube('M0,40V150',34,COL.hood)+shp('M-24,36C-34,10 -30,-6 -24,-10C-26,-34 -10,-36 -9,-14C-8,-42 9,-42 9,-14C11,-36 27,-32 24,-6C34,0 32,24 24,36Z',PAPER,{w:5})},s);
 // shelf, coils, neighbours
 LS=1;c+=F('M0,0H1080V250H0Z','#c9dede')+F('M0,250H1080V292H0Z','#5d6a75')+ink('M-20,250H1100M-20,292H1100',6);
 const coil=x=>ink(`M${x-150},${322}c-10,-90 70,-90 60,0c-10,70 -50,60 -40,0c0,-90 80,-90 70,0c-10,70 -50,60 -40,0c0,-90 80,-90 70,0c-10,70 -50,60 -40,0c0,-90 80,-90 70,0`,11,'#4b5560',{flat:1});
 if(!o.empty)c+=snack(0,'#ff8a3d',110,560,4.2,-3)+snack(2,'#8e6bff',985,560,4.2,3);
 c+=[110,985].map(coil).join('')+G(545,330,1,a,()=>packet(0,215,1.75,0))+coil(545);
 c+=F('M0,-100V1920H46V-100ZM1034,-100V1920H1080V-100Z',COL.mach)+ink('M46,-20V1940M1034,-20V1940',7)+F('M120,1920L560,0H700L260,1920ZM770,1920L1000,900V1200L840,1920Z','#ffffff2e');
 return c}
const s1=(f,q)=>{const a=Math.sin(q*.33)*K(q,[[0,17],[47,9]]);return cam(540,960,1.02+f*.0008,inside(f,q,{ang:a,hy:Math.sin(q*.33)*3,h:{m:'wob',...bl(q,[30])}}))};
const boyFront={h:{px:.75,py:-.55,m:'sad'}};
function s2(f,q){const g=q-48,tk=[4,9,14].reduce((m,t)=>m+(g>=t&&g<t+3?1:0),0),bk=K(g,[[28,0],[33,-16],[36,20],[40,14],[56,14]]);
 const b=g<24?{L:[-60,10],R:[92+tk*10,-82],lean:3,h:{fx:.8,px:.8,py:-.6,m:'flat',...bl(g,[20])}}:{L:[-58,14],R:[62,18],lean:bk,hr:bk*.3,h:{fx:.9,px:.8,py:-.2,m:'sad',e:g>=35?'shut':'open'}};
 return cam(540,960,1+f*.0001,place()+crowd()+machine(700,FL,1,{pk:Math.sin(q*.33)*K(g,[[0,7],[24,3],[36,3],[37,12],[59,5]]),dx:g>=36?settle(g-36,4,.9,.7):0})+girl(232,1476,.95,{mouth:'sip',h:{px:.7,py:.1,...bl(g,[26])}})+boy(418,1480,1,b))}
function s3(f,q){const g=q-108,sh=g>=4&&g<30,v=Math.sin(f*2.4),d=sh?v*13:settle(g-30,8,.5,.75);
 return cam(560+(sh?Math.sin(f*1.7)*5:0),1000,1.12,place()+crowd()+girl(255,1468,.95,{mouth:'sip',h:{px:.7,py:0}})+machine(700,FL,1,{dx:d,tilt:sh?v*1.5:0,pk:sh?Math.sin(f*2.4+1)*26:Math.sin(q*.4)*18})
  +boy(420+d*.8,1486,1,{L:[70+d*.4,-90],R:[118+d*.4,-40],lean:9+v*(sh?4:0),hx:sh?-v*9:0,hr:sh?-v*7:0,feet:[[-40,0],[30,0]],h:{fx:.9,px:.8,py:-.3,e:sh?'squeeze':'open',m:sh?'grit':'o'}})+(sh?[0,1,2].map(i=>ink(`M${458-i*16},${700+i*170}q-14,30 0,60M${942+i*12},${700+i*170}q14,30 0,60`,6)).join(''):''))}
function s4(f,q){const a=Math.sin(q*.55)*K(q,[[138,16],[155,0]]);return cam(540,820,1.32,inside(f,q,{ang:a,hy:30,h:{m:q<150?'o':'flat',...bl(q,[151])}}))}
// ---- HAHAHA ----
const GL={H:'M-51,-62H-14V-19H14V-62H51V62H14V19H-14V62H-51Z',A:'M-28,-62H28L56,62H19L15,37H-15L-19,62H-56ZM0,-36L-12,10H12Z'};
const word=(x,y,s,r,t,col)=>G(x,y,s,r,()=>'HAHAHA'.split('').map((l,i)=>{const u=cl((t-i)/3);return u<=0?'':`<path d="${GL[l]}" transform="translate(${(i-2.5)*108} ${Math.sin(t*.8+i)*7}) skewX(-8) scale(${u})" fill="${col}" fill-rule="evenodd"/>`}).join(''));
function s5(f,q){const g=f-156;let c=F('M0,0H1080V1920H0Z','#fff');const st=[[0,120,'#7a3ff0'],[150,24,'#3a1a8c'],[200,210,'#8f5bf5'],[440,16,'#3a1a8c'],[480,70,'#c7adff'],[590,190,'#7a3ff0'],[800,26,'#3a1a8c'],[850,110,'#a47bfa'],[1000,40,'#3a1a8c'],[1070,140,'#7a3ff0'],[1240,30,'#3a1a8c'],[1290,110,'#c7adff']];
 c+=st.map(([x,w,k])=>[-1,0].map(n=>{const X=((x+g*7)%1440)+n*1440;return F(`M${X},0h${w}l170,1920h${-w}Z`,k)}).join('')).join('');
 const hh=[0,1,2].map(i=>Math.abs(Math.sin((q+i*2.3)*.6)));
 const lf=(x,y,s,r,i)=>G(x,y,s,r,()=>`<g transform="translate(0 6)">${eyes({e:i===1?'happy':'squeeze',gap:19})}${G(0,-16,.8,0,()=>mouth('grin'))}</g>`);
 c+=gray(0,250,1560-hh[0]*26,2.05)+lf(250,1560-hh[0]*26-388*2.05,2.05,-4,0)+gray(1,840,1570-hh[1]*26,2.1)+lf(840,1570-hh[1]*26-338*2.1,2.0,4,1)+gray(2,545,1660-hh[2]*30,2.2)+lf(545,1660-hh[2]*30-336*2.2,2.15,0,2);
 c+=[[120,700,-20],[400,700,18],[690,880,20],[990,790,24]].map((d,i)=>G(d[0],d[1]-hh[i%3]*20,2,d[2],()=>shp('M0,-16C6,-6 10,0 10,6A10,10 0 1 1 -10,6C-10,0 -6,-6 0,-16Z','#7fd4ff',{w:4}))).join('');
 c+=F('M-20,1500Q540,1440 1100,1500V1940H-20Z',PAPER)+ink('M-20,1500Q540,1440 1100,1500',6);
 c+=boy(500,1730,.98,{L:[-40,22],R:[40,22],hy:18,hx:0,h:{m:'wob',blush:1,px:Math.sin(q*.5)>0?.7:-.7,py:.3,a:28,b:34}})+girl(760,1722,.95,{mouth:'sip',h:{px:-.6,py:0,...bl(g,[18])}});
 return c+word(300,420,.6,-9,g+4,INK)+word(690,215,.68,-9,g,INK)+word(700,470,.56,-9,g-4,INK)}
// ---- walks away, stops, decides ----
const walk=(p,s=1)=>{const a=p*PI*2;return{feet:[[Math.sin(a)*30*s,Math.min(0,-Math.cos(a)*16*s)],[-Math.sin(a)*30*s,Math.min(0,Math.cos(a)*16*s)]],L:[-52-Math.sin(a)*20,14],R:[52-Math.sin(a)*20,14],bob:Math.abs(Math.sin(a))*-5}};
function s6(f,q){const g=q-198,w=g<14,x=K(g,[[0,430],[14,250]]);const W=w?walk(g/8):{};
 const st=g>=20;return cam(lerp(520,300,ease((g-14)/5)),lerp(1000,1230,ease((g-14)/5)),lerp(1.05,2.5,ease((g-14)/5)),place()+crowd({r:-3})+machine(700,FL,1,{pk:Math.sin(q*.3)*4})+girl(610,1462,.95,{mouth:'sip',flip:1,h:{px:.5}})
  +boy(x,1500,1,{...W,L:st?[-78,-24]:W.L,R:st?[78,-24]:W.R,h:st?{fx:.6,px:.8,py:-.1,m:'flat',lid:.36,ang:2.2,brow:1.3}:{fx:-.8,px:-.5,py:.6,m:'sad',lid:.2}}))+(st&&g<27?G(690,760,K(g,[[20,.2],[22,1.3],[27,.2]]),g*8,()=>F('M0,-90Q8,-8 90,0Q8,8 0,90Q-8,8 -90,0Q-8,-8 0,-90Z','#fff')+ink('M0,-90Q8,-8 90,0Q8,8 0,90Q-8,8 -90,0Q-8,-8 0,-90Z',6)):'')}
function s7(f,q){const g=f-228,x=140+g*22;let sp='';for(let i=0;i<9;i++){const y=1180+rnd(i)*290;sp+=ink(`M${x-120-rnd(i+9)*240-g*8},${y}H${x-60-rnd(i+4)*40}`,7,i%3?'#6a4fd6':INK)}
 return cam(430+g*8,1200,1.7,place()+crowd({r:-9})+machine(700,FL,1,{pk:2})+sp+[0,1,2,3].map(i=>F(el(x-90-i*46-g*3,1490-i*4-rnd(i+g)*8,30-i*4,20-i*3),'#cfcfb8')).join('')+boy(x,1490,1,{...walk(g/5,1.7),lean:24,elb:-20,h:{fx:.9,px:.9,py:0,m:'yell',lid:.3,ang:2.4,brow:1.6}}))}
// ---- the serious painting ----
function bris(d,n,len,w,c,seed,out=1){const P=pts(d),m=P.length-1;let s='';let cx=0,cy=0;P.forEach(p=>{cx+=p[0]/P.length;cy+=p[1]/P.length});for(let i=0;i<n;i++){const k=rnd(i+seed)*m|0,[x,y]=P[k],a=Math.atan2(y-cy,x-cx)+(rnd(i*3+seed)-.5)*.7,l=len*(.35+rnd(i*7+seed)),b=w*(.5+rnd(i+seed*2)),ca=Math.cos(a),sa=Math.sin(a);s+=`M${(x-ca*l*.4-sa*b).toFixed(0)},${(y-sa*l*.4+ca*b).toFixed(0)}L${(x+ca*l*out).toFixed(0)},${(y+sa*l*out).toFixed(0)}L${(x-ca*l*.4+sa*b).toFixed(0)},${(y-sa*l*.4-ca*b).toFixed(0)}Z`}return F(s,c)}
const SOLE='M-250,-330C-240,-520 210,-540 250,-330C280,-170 200,-60 205,60C212,220 250,330 190,440C130,540 -130,540 -185,440C-240,330 -190,220 -196,60C-200,-60 -270,-170 -250,-330Z';
function s8(f,q){const g=f-240,z=K(g,[[0,.72],[4,.92],[34,1.12],[36,1.5]]),j=Math.sin(f*2.7)*3,sd=(f>>1)%4;
 let c=`<defs><radialGradient id="bg" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#5b2fc2"/><stop offset=".45" stop-color="#26105e"/><stop offset="1" stop-color="#090316"/></radialGradient><radialGradient id="so" cx=".4" cy=".25" r=".9"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#cfc3ee"/><stop offset="1" stop-color="#4b3595"/></radialGradient><linearGradient id="lg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#efe6d2"/><stop offset="1" stop-color="#8f7fb0"/></linearGradient><filter id="bl"><feGaussianBlur stdDeviation="22"/></filter></defs>`+F('M0,0H1080V1920H0Z','url(#bg)');
 for(let i=0;i<46;i++){const a=i*.1366*1+rnd(i)*.1,r0=430+rnd(i+60+(f>>1))*330,w=5+rnd(i+20)*16,x=540+Math.cos(a)*r0,y=900+Math.sin(a)*r0*1.2;c+=F(`M${x-Math.sin(a)*2},${y+Math.cos(a)*2}L${540+Math.cos(a)*1700-Math.sin(a)*w*3},${900+Math.sin(a)*1700+Math.cos(a)*w*3}L${540+Math.cos(a)*1700+Math.sin(a)*w*3},${900+Math.sin(a)*1700-Math.cos(a)*w*3}Z`,i%3?'#a98bff33':'#ffffff44')}
 // body far behind
 c+=G(800+j,560,1.5,14,()=>{LS=1.2;return tube('M-40,60Q-150,40 -190,-60',44,COL.hood)+tube('M50,60Q150,110 190,40',44,COL.hood)+shp(el(-196,-74,30,29),PAPER,{w:6})+shp(el(196,24,30,29),PAPER,{w:6})+shp('M-60,20Q0,0 60,20L86,210H-86Z',COL.hood,{w:6,sh:'M10,0H120V230H-60V160Q30,150 10,0Z',sc:'#2a158088'})+shp('M-86,200H86L70,300L-80,310Z',COL.short,{w:6})+`<g transform="translate(0 -90) scale(1.15)">${head({fx:-.7,px:-.6,py:.5,lid:.34,ang:3,brow:2,m:'yell'})}</g>`});
 c+=G(800,560,1.5,14,()=>bris('M-100,-190C-60,-240 80,-240 110,-160L100,20L190,40L90,210',90,34,3,'#ffb7ff99',sd));
 LS=1;c+=tube('M880,840Q1000,960 930,1090',70,'#b9a9d8',9)+shp('M860,1080Q900,1040 990,1080Q1010,1130 990,1150H870Z','#cfc3ee',{w:8});
 const LG='M716,800C640,840 520,860 330,930L560,1330C700,1220 820,1050 880,880Z';c+=bris(LG,120,70,5,'#0a0418',sd+3)+shp(LG,'url(#lg)',{w:12,sh:'M560,1330L900,860L860,820Q700,1060 480,1180Z',sc:'#3a207a66'})+shp('M690,770Q790,730 910,820L884,930Q770,900 668,880Z',COL.short,{w:9});
 c+=G(450+j,1130,z,-16,()=>{LS=1;return F(SOLE,'#000','filter="url(#bl)" opacity=".7" transform="translate(30 40)"')+bris(SOLE,300,95,6,'#0a0418',sd)+F(SOLE,'url(#so)')+bris(SOLE,170,60,4,'#ffffffcc',sd+9,.35)+bris(SOLE,120,70,4,'#ff8ad8aa',sd+5,.6)+ink(SOLE,15)
  +[-400,-330,-260,-190,-120].map((y,i)=>ink(`M${-190+i*6},${y}Q-95,${y+44} 0,${y}T${190-i*6},${y}`,26,'#3a2a78')).join('')+ink('M-120,170H130M-140,240H150M-150,310H160M-130,380H140',26,'#3a2a78')+shp(el(5,30,64,60),'#6a4fd6',{w:9})+F('M-24,4L0,-30L10,18L34,18L4,70L-6,34H-30Z','#fff')});
 // the tiny innocent machine
 c+=G(165,1690,.36,-3,()=>{LS=.5;return `<g stroke="#fff" stroke-width="26" stroke-linejoin="round">${F(rr(-230,-800,460,800,26),'#fff')}</g>`+machine(0,0,1,{pk:Math.sin(q*.5)*6})});
 for(let i=0;i<14;i++){const t=(g*.02+rnd(i))%1;c+=F(`M${rnd(i+3)*1080},${1900-t*1900}l${8+rnd(i)*14},-10l6,18l-16,8Z`,i%2?'#ff9ae0':'#c7adff')}
 return cam(540+j,960,1+(g>32?.03*(g-32):0),c)}
// ---- impact ----
const stuck=(y,r,x=530,h={})=>G(x,y,1,r,()=>boy(0,170,1,{air:1,L:[-104,-150],R:[104,-150],feet:[[-58,-8],[58,-8]],h:{m:'wob',px:.4,py:.6,...h}}));
function s9(f,q){const g=f-276;if(g<4){let c=F('M0,0H1080V1920H0Z',g<2?'#0b0616':'#fff');const k=g<2?'#fff':'#0b0616';for(let i=0;i<40;i++){const a=i*.157+rnd(i)*.08;c+=F(`M${500+Math.cos(a)*300},${1000+Math.sin(a)*330}L${500+Math.cos(a-.02)*1800},${1000+Math.sin(a-.02)*1800}L${500+Math.cos(a+.02)*1800},${1000+Math.sin(a+.02)*1800}Z`,k)}
   return c+G(500,1000,1.5,-24,()=>ink('M-300,-60Q-200,-120 -120,-40L60,0V-70H110V80H50L-110,40Q-210,30 -300,60Z',14,k))+ink(rr(590,520,430,960,30),16,k)+ink(rr(620,600,220,560,12),12,k)}
 return after(f,q)}
function after(f,q){const g=f-276,sm=1-ease((g-6)/24),sl=K(g,[[22,0],[50,150]]),fell=g>=52;const x=500,y=1090;let c=place({birds:g});
 c+=crowd({r:g<20?-9:-4})+girl(125,1500,.95,{mouth:g<24?'flat':'sip',h:{px:.8,...bl(g,[40])}});
 c+=machine(700,FL,1,{tilt:settle(g-4,5,.32,.86),pk:Math.sin(q*.4)*K(g,[[4,30],[50,6]])});
 c+=fell?lying(g):stuck(1050+sl+(g>30&&g%6<2?-4:0),180+settle(g-4,4),560,{e:g<16?'squeeze':'open',px:-.3,py:.7});
 if(sm>0){let r='';for(let i=0;i<26;i++){const a=i*.2417+rnd(i)*.15,w=.05+rnd(i+5)*.09,l=700+rnd(i+8)*900;r+=F(`M${x},${y}L${x+Math.cos(a-w)*l},${y+Math.sin(a-w)*l}L${x+Math.cos(a+w)*l},${y+Math.sin(a+w)*l}Z`,i%3?'#4b4658':'#77727f',`opacity="${(.35+rnd(i)*.4)*sm}"`)}
  c+=`<filter id="b2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="16"/></filter><g filter="url(#b2)">${r}${F(el(x,y,330,300),'#5b5668',`opacity="${sm*.75}"`)}</g>`;}
 if(g<40)for(let i=0;i<12;i++){const a=rnd(i)*6.28,v=16+rnd(i+3)*22,X=x+Math.cos(a)*v*g,Y=y+Math.sin(a)*v*g+g*g*.5;if(Y<1760)c+=G(X,Y,1,g*20*(rnd(i)-.5),()=>shp('M-16,-10L6,-18L18,4L-4,16Z','#8d8a99',{w:4}))}
 return cam(540+settle(g-3,16,.9,.86),960+settle(g-3,10,.7,.86),1.03,c)}
const lying=(g,h={})=>shadow(480,1494,190,26)+G(452,1424,1,-90,()=>boy(0,0+40,1,{air:1,L:[-70,-10],R:[74,-20],feet:[[-30,0],[24,4]],h:{e:'open',px:.2,py:-.2,m:'flat',...h}}));
// ---- the girl ----
function s10(f,q){const g=q-336,w=g<18,x=K(g,[[0,540],[18,745]]),W=w?walk(g/7,.6):{};const up=ease((g-26)/5),pk=g>=36&&g<40;
 return cam(620,1210,1.55+g*.0012,place({birds:60})+crowd()+machine(700,FL,1,{pk:Math.sin(q*.3)*3})+lying(0,{px:.5,py:-.6,...bl(g,[10,41])})
  +girl(x,1482,1.12,{feet:W.feet?W.feet.map((p,i)=>[p[0]*.6+(i?9:-9),p[1]*.7]):0||undefined,bob:W.bob||0,mouth:g>=19&&g<27?'sip':'flat',L:[-14,-104],point:up>.5,R:[lerp(40,56+(pk?16:0),up),lerp(-70,-112,up)],fx:.35,h:{px:.6,py:g>18&&g<44?-.5:0,...bl(g,[14,42])}})+(pk?ink(`M${x+98},1330l16,-16M${x+104},1348h22M${x+96},1368l16,14`,6):''))}
// ---- avalanche: every item flies from the hatch to its own place in the heap ----
const HX=340,HP=x=>345*Math.exp(-Math.pow((x-HX)/200,2));
const IT=Array.from({length:190},(_,i)=>{const u=i/190,e=12+u*26,sp=325*(1-u*.72),x=HX+(rnd(i)*2-1)*sp,top=HP(x);return{e,T:9+rnd(i+7)*7,x,y:1510-top*Math.min(1,u*1.25)*(.75+.25*rnd(i+4))+rnd(i+9)*14,r:(rnd(i+2)-.5)*170,k:i*7%4,c:SC[i*5%7],h:90+rnd(i+5)*230,s:1.12+rnd(i+1)*.25}});
const heap=(g,a=0,b=190)=>IT.slice(a,b).map((p,i)=>{const t=(g-p.e)/p.T;if(t<0)return'';const u=Math.min(1,t);const X=lerp(585,p.x,u),Y=lerp(1262,p.y,u*u)-Math.sin(u*PI)*p.h*(u<1?1:0),bn=t>=1?settle((g-p.e-p.T),-6,.4,.6):0;return snack(p.k,p.c,X,Y+bn,p.s,p.r+(1-u)*300)}).join('');
const hp=t=>IT.filter(t).map(p=>snack(p.k,p.c,p.x,p.y,p.s,p.r)).join('');
function s11(f,q){const g=f-388,rum=g<12,sh=rum?g*.5:g<44?7*(1-g/60):0,d=Math.sin(f*2.6)*sh;
 return cam(540+(g>10&&g<42?Math.sin(f*2.1)*5:0),1000,1.1,place({birds:60})+crowd({r:g>12?-7:0})+machine(700,FL,1,{dx:d,tilt:d*.12,flap:g>=11,empty:g>=26,lamp:1,pk:Math.sin(f*.8)*(rum?8:24)*(g>44?.5:1)})+lying(0,{px:.8,py:-.6,e:g>=10&&g<14?'open':'open',m:g>=8?'yell':'flat',pr:4})+heap(g)+girl(905,1500,1.05,{mouth:'sip',h:{px:-.6,...bl(g,[20])}}))}
function s12(f,q){const g=q-432,p=K(g,[[7,0],[11,1.16],[14,1]]),j=g>=13&&g<27,sad=g>=27,ar=ease((g-9)/3)*(1-ease((g-29)/5)),bo=j?Math.abs(Math.sin(g*.6))*-16:0;
 const fly=g>=8?[0,1,2,3,4,5,6].map(i=>{const t=g-8,X=HX+(i<3.5?i-4:i-2.5)*52*(1+t*.12),Y=1210-t*(24+rnd(i)*12)+t*t*1.7;return Y<1560?snack(i%4,SC[i%7],X,Y,1.15,i*50+t*22):''}).join(''):'';
 return cam(450,1170,1.62,place({birds:60})+crowd()+machine(700,FL,1,{empty:1,flap:1,lamp:1,pk:Math.sin(q*.3)*6})+hp(p=>p.y<=1300)
  +(p>0?'<clipPath id="hc"><path d="M-200,0H1300V1420H-200Z"/></clipPath><g clip-path="url(#hc)">'+boy(HX,1385+(1-p)*300+bo,1.05,{air:1,L:[lerp(-60,-108,ar),lerp(20,-190,ar)],R:[lerp(60,108,ar),lerp(20,-190,ar)],h:j?{m:'grin',e:'happy'}:sad?{fx:ease((g-27)/4)*.8,px:.8*ease((g-26)/3),py:-.3,m:'flat'}:{m:'o',mo:9,px:0}})+'</g>':'')+hp(p=>p.y>1300)+fly+girl(K(g,[[4,850],[32,1090]]),1520,1.12,{mouth:'sip',...(()=>{const w=walk(g/7,.6);return{feet:w.feet.map((p,i)=>[p[0]*.6+(i?9:-9),p[1]*.7]),bob:w.bob}})(),h:{px:.5}}))}
function s13(f,q){const g=q-468,a=Math.sin(q*.33+.9)*K(g,[[0,15],[23,12]]);return cam(540,960,1.02,inside(f,q,{ang:a,empty:1,hy:8,h:{m:'wob',lid:.12,ang:-2,blush:0,...bl(g,[14])}})+(g>5?G(735,1290+(g-5)*13,3,0,()=>shp('M0,-16C6,-6 10,0 10,6A10,10 0 1 1 -10,6C-10,0 -6,-6 0,-16Z','#7fd4ff',{w:3})):''))}
const SH=[[0,s1],[48,s2],[108,s3],[138,s4],[156,s5],[198,s6],[228,s7],[240,s8],[276,s9],[336,s10],[388,s11],[432,s12],[468,s13]];
window.draw=f=>{ID=0;LS=1;let s=SH[0];for(const x of SH)if(f>=x[0])s=x;show(s[1](f,f-f%2))};
