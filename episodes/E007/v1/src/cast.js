const COL={hood:'#6a4fd6',hood2:'#4f38ad',short:'#2f2b45',mach:'#ee4f3b',mach2:'#c43a2c',pk:'#39b54a',pk2:'#26873a',dress:'#ff86b3',gray:'#9b9b97',gray2:'#7e7e7b',glass:'#d7ecec',dark:'#39354a'};
// eyes: two big touching ovals, tiny pupils
function eyes(o){const{px=0,py=0,lid=0,a=31,b=39,pr=5,e='open',gap=29}=o;let c='';for(const s of[-1,1]){const x=s*gap;
 if(e==='shut')c+=ink(`M${x-20},6Q${x},${18} ${x+20},4`,6);
 else if(e==='happy')c+=ink(`M${x-22},8Q${x},${-28} ${x+22},8`,7);
 else if(e==='squeeze')c+=ink(`M${x-s*-20},-14L${x-s*14},0L${x-s*-20},14`,7);
 else{const i='e'+ID++;c+=`<clipPath id="${i}"><path d="${el(x,0,a,b)}"/></clipPath>`+F(el(x,0,a,b),'#fff')+`<g clip-path="url(#${i})">${F(el(x+px*(a-pr-3),py*(b-pr-3),pr),INK)}${lid?F(`M${x-60},-90h120V${-b+2*b*lid+(o.ang||0)*s*-6}L${x-60},${-b+2*b*lid+(o.ang||0)*s*6}Z`,o.skin||PAPER)+ink(`M${x-a},${-b+2*b*lid+(o.ang||0)*s*5}L${x+a},${-b+2*b*lid-(o.ang||0)*s*5}`,6):''}</g>`+ink(el(x,0,a,b),4.5)}}
 return c}
function mouth(m,o={}){const y=62;if(m==='flat')return ink(`M-13,${y}Q0,${y-2} 14,${y}`,5);if(m==='sad')return ink(`M-15,${y+5}Q0,${y-9} 15,${y+5}`,5);if(m==='smile')return ink(`M-20,${y-6}Q0,${y+12} 20,${y-7}`,5);if(m==='o')return shp(el(0,y+2,o.mo||8,(o.mo||8)*1.3),'#5a2433',{w:4});
 if(m==='wob')return ink(`M-20,${y}Q-12,${y-9} -4,${y}T10,${y}T22,${y-3}`,5);
 if(m==='grin')return shp(`M-34,${y-16}Q0,${y-4} 34,${y-16}Q30,${y+30} 0,${y+31}Q-30,${y+30} -34,${y-16}Z`,'#5a2433',{w:5,in:F(`M-40,${y-20}H40V${y-4}Q0,${y+3} -40,${y-4}Z`,'#fff')+F(el(0,y+31,19,14),'#e8707c')});
 if(m==='yell')return shp(`M-26,${y-18}Q0,${y-28} 26,${y-18}Q38,${y+40} 0,${y+44}Q-38,${y+40} -26,${y-18}Z`,'#5a2433',{w:5,in:F(`M-40,${y-34}H40V${y-10}Q0,${y-4} -40,${y-10}Z`,'#fff')+F(el(0,y+42,20,16),'#e8707c')});
 if(m==='grit')return shp(rr(-26,y-14,52,24,9),'#fff',{w:5})+ink(`M-24,${y-2}H24M-9,${y-13}V${y+9}M9,${y-13}V${y+9}`,3.5);return''}
const HEAD='M4,-104C58,-106 96,-64 96,-6C96,30 88,56 74,74C82,84 90,88 96,90C78,100 58,98 46,94C22,104 -26,102 -50,92C-80,78 -92,42 -92,0C-92,-58 -52,-102 4,-104Z';
function head(o){const f=(o.fx||0)*22;return (o.back?'':'')+shp(HEAD,PAPER,{w:6,sh:o.blush?'':''})+ink('M0,-102C-6,-122 -10,-134 -22,-140M4,-103C6,-126 8,-138 4,-152M10,-102C18,-118 26,-126 38,-128',6)
 +(o.back?'':`<g transform="translate(${f} ${(o.fy||0)*14-4})">${o.blush?F(el(-58,44,17,10)+el(58,44,17,10),'#ff7b6e88'):''}${eyes(o)}${o.brow?ink(`M-58,${-50+o.brow*-6}L-12,${-46+o.brow*8}M58,${-50+o.brow*-6}L12,${-46+o.brow*8}`,8):''}${mouth(o.m||'flat',o)}</g>`)}
// boy: feet on y. hands L,R relative to hips; feet offsets; lean in degrees
function boy(x,y,s,o={}){const[lx,ly]=o.L||[-66,14],[rx,ry]=o.R||[66,14],[a,b]=o.feet||[[-26,0],[26,0]],bob=o.bob||0,h=o.h||{};
 const leg=(p,k)=>tube(`M${k*22},${-62+bob}Q${k*24+p[0]*.2},${-36+p[1]*.4} ${p[0]},${p[1]-16}`,19,PAPER)+shp(`M${p[0]-20},${p[1]}Q${p[0]-24},${p[1]-22} ${p[0]-2},${p[1]-23}Q${p[0]+26},${p[1]-20} ${p[0]+25},${p[1]}Z`,'#fff',{w:5});
 const arm=(k,hx,hy)=>{const sx=k*38,sy=-150,ex=(sx+hx)/2+k*(o.elb??16),ey=(sy+hy-70)/2+10;return tube(`M${sx},${sy}Q${ex},${ey} ${hx},${hy-70}`,27,COL.hood)+shp(el(hx+(hx-ex)*.14,hy-70+(hy-70-ey)*.14,14,13),PAPER,{w:4.5})};
 return (o.air?'':shadow(x,y+4,86*s))+G(x,y,s,0,()=>leg(a,-1)+leg(b,1)+`<g transform="translate(0 ${bob}) rotate(${o.lean||0} 0 -60)">`+(o.armBack?arm(-1,lx,ly)+arm(1,rx,ry):'')
  +shp('M-50,-86H50Q56,-52 46,-44Q22,-38 2,-50Q-22,-38 -46,-44Q-56,-52 -50,-86Z',COL.short,{w:5})
  +shp('M-34,-172Q0,-182 34,-172Q56,-160 58,-84Q0,-70 -58,-84Q-56,-160 -34,-172Z',COL.hood,{w:5,sh:'M18,-190H90V-60H-60V-86Q30,-80 18,-190Z',sc:'#2a158055'})+(o.back?'':ink('M-26,-102Q0,-112 26,-102M-26,-102L-36,-82M26,-102L36,-82M-8,-168V-146M10,-168V-148',4))
  +(o.armBack?'':arm(-1,lx,ly)+arm(1,rx,ry))
  +`<g transform="translate(${o.hx||0} ${-252+(o.hy||0)}) rotate(${o.hr||0} 0 80)">${head(h)}</g>`+ink('M-44,-172Q0,-150 46,-172',5)+'</g>',o.flip?-1:1)}
// girl with a juice box
function girl(x,y,s,o={}){const[a,b]=o.feet||[[-14,0],[14,0]],bob=o.bob||0;const R=o.R||[40,-70],L=o.L||[-14,-104];
 return shadow(x,y+3,58*s)+G(x,y,s,0,()=>[a,b].map((p,i)=>tube(`M${i?13:-13},-44L${p[0]},${p[1]-12}`,13,PAPER)+shp(`M${p[0]-13},${p[1]}Q${p[0]-15},${p[1]-16} ${p[0]},${p[1]-16}Q${p[0]+18},${p[1]-14} ${p[0]+18},${p[1]}Z`,'#fff',{w:4.5})).join('')+`<g transform="translate(0 ${bob}) rotate(${o.lean||0})">`
  +shp('M-22,-124Q0,-130 22,-124L48,-38Q0,-26 -48,-38Z',COL.dress,{w:5,sh:'M10,-130L60,-130V-20H-50V-40Q30,-44 10,-130Z',sc:'#c2185b44'})
  +tube(`M-20,-114Q-36,-92 ${L[0]},${L[1]}`,13,PAPER)+(o.box===false?'':G(L[0]+6,L[1]-6,1,o.boxr||0,()=>ink('M4,-22L10,-46L22,-50',5,'#17151c')+shp(rr(-15,-22,30,42,3),'#fff',{w:4.5,in:F('M-20,-6H20V8H-20Z','#ff9a3d')})))+shp(el(L[0],L[1]+4,8),PAPER,{w:4})
  +tube(`M20,-114Q${(20+R[0])/2+6},${(-114+R[1])/2+16} ${R[0]},${R[1]}`,13,PAPER)+shp(el(R[0],R[1],8.5),PAPER,{w:4})+(o.point?tube(`M${R[0]+4},${R[1]}L${R[0]+20},${R[1]-1}`,6,PAPER,4):'')
  +`<g transform="translate(0 -188) rotate(${o.hr||0} 0 60)">`+shp('M0,-70C44,-70 72,-40 70,4C68,46 40,66 0,66C-40,66 -68,46 -70,4C-72,-40 -44,-70 0,-70Z',PAPER,{w:5.5})+ink('M-66,-14C-40,-14 -10,-30 6,-66C20,-36 44,-18 68,-14',5)+shp('M-4,-74L-46,-104L-42,-54ZM4,-74L46,-104L42,-54Z',COL.dress,{w:5})+shp(el(0,-76,11,12),COL.dress,{w:4.5})
  +`<g transform="translate(${(o.fx||0)*18} ${(o.fy||0)*8+16})">${G(0,0,.62,0,()=>eyes({e:'open',a:24,b:30,gap:32,pr:6,...o.h}))}${o.mouth==='sip'?shp(el(0,28,5,5),'#5a2433',{w:3}):G(0,-4,.6,0,()=>mouth(o.mouth||'flat'))}</g></g></g>`,o.flip?-1:1)}
// gray people: flat, faceless
function gray(k,x,y,s,o={}){const c=COL.gray;return shadow(x,y+3,80*s)+G(x,y,s,o.r||0,()=>{const q=o.bob||0;
 const legs=shp(`M-34,-150L-30,0H-6L0,-120L6,0H30L34,-150Z`,COL.gray2,{w:5});
 if(k===0)return legs+shp(`M-30,${-330+q}Q0,-342 30,${-330+q}Q60,-300 56,-140H-56Q-60,-300 -30,${-330+q}Z`,c,{w:5})+ink('M-34,-290Q-40,-220 -28,-170M36,-290Q42,-220 30,-170',4.5)+shp(el(0,-388+q,44,52),c,{w:5})+shp(`M-66,${-412+q}Q0,-428 66,${-412+q}L62,${-400+q}Q0,-412 -62,${-400+q}ZM-40,${-416+q}L-34,${-462+q}Q0,-474 34,${-462+q}L40,${-416+q}Q0,-426 -40,${-416+q}Z`,COL.gray2,{w:5});
 if(k===1)return shp('M-16,-110L-18,0H-4L0,-100L4,0H18L16,-110Z',COL.gray2,{w:5})+shp(`M-24,${-296+q}Q0,-304 24,${-296+q}L62,-90Q0,-76 -62,-90Z`,c,{w:5})+ink('M-28,-262Q-46,-210 -10,-196M28,-262Q46,-210 8,-190',4.5)+shp(el(0,-350+q,42,48)+'',c,{w:5})+shp(`M-46,${-340+q}C-54,-400 -20,-412 6,${-408+q}C40,-408 54,-380 46,${-338+q}C36,-372 0,-380 -46,${-340+q}ZM-4,${-404+q}C-30,-440 34,-444 14,${-404+q}Z`,COL.gray2,{w:5});
 return legs+shp(`M-34,${-290+q}Q0,-300 34,${-290+q}Q90,-240 74,-130Q0,-108 -74,-130Q-90,-240 -34,${-290+q}Z`,c,{w:5})+ink('M-50,-240Q-60,-190 -24,-176M50,-240Q60,-190 24,-172',4.5)+shp(el(0,-340+q,50,50),c,{w:5})+ink('M-44,-356Q-20,-376 0,-374',4)})}
// snacks: kind 0 packet 1 can 2 bar 3 ball bag
const SC=['#ff8a3d','#3fa9f5','#ffcf3f','#ff86b3','#8e6bff','#2fc4b2','#ffffff'];
function snack(k,c,x,y,s,r){return G(x,y,s,r,()=>k===1?shp(rr(-19,-32,38,64,8),c,{w:4,in:F('M-20,-8H20V10H-20Z','#ffffffcc')})+ink('M-15,-24Q0,-19 15,-24',3):k===2?shp('M-16,-36L-10,-31L-4,-36L4,-31L10,-36L16,-31V34L10,30L4,35L-4,30L-10,35L-16,31Z',c,{w:4,in:F('M-20,-14L20,-22V-6L-20,2Z','#ffffffbb')}):k===3?shp('M-8,-36H8L5,-26Q28,-16 26,10Q22,34 0,34Q-22,34 -26,10Q-28,-16 -5,-26Z',c,{w:4})+F(el(-6,8,6)+el(8,4,6)+el(2,20,6),'#ffffffcc'):shp('M-27,-36Q0,-30 27,-36L24,0L28,36Q0,30 -28,36L-24,0Z',c,{w:4,in:F(el(0,2,14),'#ffffffcc')}))}
// THE snack: big green packet with a potato-chip mark
const PK='M-78,-104L-66,-98L-52,-105L-38,-98L-22,-105L-8,-98L8,-105L22,-98L38,-105L52,-98L66,-105L78,-99Q68,-40 72,0Q68,44 80,98L66,104L52,97L38,104L22,97L8,104L-8,97L-22,104L-38,97L-52,104L-66,97L-80,102Q-68,44 -72,0Q-68,-40 -78,-104Z';
const packet=(x,y,s,r)=>G(x,y,s,r,()=>shp(PK,COL.pk,{w:6,sh:'M34,-120H100V120H-90V80Q60,70 34,-120Z',sc:'#0a4a1866',in:''})+shp('M-46,6C-50,-32 -10,-46 18,-38C50,-30 54,6 34,28C10,48 -42,40 -46,6Z','#ffe08a',{w:5})+ink('M-26,2Q0,-20 30,-10M-22,18Q4,2 32,10',4,'#c98a2b')+ink('M-68,-84Q0,-76 68,-84M-68,84Q0,78 68,84M-56,-60Q-50,-30 -56,-8',4,'#17151c99'));
// machine: bottom centre at x,y ; 460 x 800
function machine(x,y,s,o={}){const t=o.tilt||0;let c='';const cols=[-168,-98,-28],rows=[-640,-500,-360];
 return shadow(x,y+6,270*s,34*s)+G(x+(o.dx||0),y,s,0,()=>`<g transform="rotate(${t} ${t>0?230:-230} 0)">`+shp(rr(-214,-22,60,24,4)+rr(154,-22,60,24,4),COL.dark,{w:4.5})+shp(rr(-230,-800,460,782,26),COL.mach,{w:7,sh:'M150,-900H300V0H-240V-60H150Z',sc:'#7a120a3d'})
  +shp(rr(-206,-728,250,490,12),COL.glass,{w:6,in:rows.map((ry,j)=>F(`M-210,${ry+44}H50V${ry+54}H-210Z`,'#5d6a75')+(o.empty?'':cols.map((cx,i)=>(j===1&&i===1&&o.pk!==null)?'':snack((i+j*2)%4,SC[(i*2+j*3)%7],cx+14,ry+8,.92,0)).join(''))+cols.map(cx=>ink(`M${cx-10},${ry+40}q9,-17 18,0q9,-17 18,0q9,-17 18,0`,3.5,'#46505a')).join('')).join('')
   +(o.pk===null?'':packet(-84+Math.sin((o.pk||0)*PI/180)*-28,-486,.36,24+(o.pk||0)))+F('M-190,-238L-60,-728H-10L-140,-238Z','#ffffff44')})
  +shp(rr(70,-700,130,84,10),'#ffd9c9',{w:5})+ink('M88,-672H182M88,-646H160',5,'#c43a2c')+[0,1,2,3,4,5].map(i=>shp(el(94+(i%3)*41,-566+(i/3|0)*46,14),i===(o.btn??-1)?'#fff':'#ffcf3f',{w:4})).join('')
  +shp(rr(108,-450,54,74,8),COL.dark,{w:4.5})+ink('M135,-436V-398',7,'#e8e4d8')+shp(el(135,-340,13),o.lamp?'#7dff8a':'#8c2a20',{w:4})
  +shp(rr(-196,-196,232,116,12),COL.dark,{w:6,in:o.flap?F('M-200,-200H40V-80H-200Z','#17131f'):shp(rr(-186,-188,212,72,8),'#6d6780',{w:4})+ink('M-120,-134H-40',6,'#fff')})
  +ink('M-190,-762H-60M-40,-762H-10',7,'#ffffffaa')+'</g>')}
// place: low wall, wires with birds, far town. thin gray lines, mostly empty
function place(o={}){const g='#8b8b80',b=o.birds??0;let c=F('M-300,-300H1400V2300H-300Z',PAPER);
 c+=F('M-40,1180V1120H20V1090H50V1120H96V1064H150V1180ZM196,1180V1100H226L240,1072L254,1100H292V1180Z','#c9c9b8');
 c+=ink('M-120,1180C80,1172 300,1184 520,1179M560,1180C760,1184 960,1174 1200,1180',4.5,g)+ink('M-100,1262H400M930,1262H1180M-60,1220H60M120,1240H200M980,1222H1060',3,'#a9a99c');
 c+=ink('M214,1180V480M170,520H258M182,556H246',6,g)+ink('M172,520Q-20,590 -160,548M256,520Q600,650 1200,500M184,556Q0,628 -160,592M246,556Q600,700 1200,548',3,g);
 for(const[i,x,y]of[[0,350,549],[1,400,560],[2,820,572]]){const u=b?cl((b-i*2)/16):0;const fl=b&&u>0;c+=G(x+u*(i<2?-520:420),y-u*560,1,0,()=>fl?ink(`M-26,${(b>>1)%2?-14:8}Q-10,-10 0,0Q10,-10 26,${(b>>1)%2?-14:8}`,8):F('M-10,0C-16,-20 -8,-34 4,-34L12,-29L5,-26C8,-12 4,0 -2,0L-6,14Z',INK))}
 c+=ink('M60,1520l14,-8l12,8M470,1610l18,-10l16,10M860,1690l14,-8l14,8M190,1720l20,-9l16,9',4,g)+F('M-20,1960V1640L120,1700L60,1780L220,1840L170,1960Z','#dcdcc2');return c}
const cam=(x,y,z,c,r=0)=>`<g transform="translate(540 960) rotate(${r}) scale(${z}) translate(${-x} ${-y})">${c}</g>`;
