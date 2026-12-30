// Clean brush-line engine: thin ink with thick-thin swell and tapered ends. Lines never wobble between frames.
const INK='#17151c',PAPER='#EDEDD9',PI=Math.PI;let ID=0,LS=1;
const lerp=(a,b,t)=>a+(b-a)*t,cl=(t,a=0,b=1)=>Math.max(a,Math.min(b,t)),ease=t=>{t=cl(t);return t*t*(3-2*t)};
const K=(f,k)=>{if(f<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(f<=k[i][0])return lerp(k[i-1][1],k[i][1],ease((f-k[i-1][0])/(k[i][0]-k[i-1][0])));return k[k.length-1][1]};
const settle=(i,a=1,w=.4,d=.82)=>i<0||i>30?0:a*Math.pow(d,i/2)*Math.cos(i*PI*w);
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const pe=document.createElementNS('http://www.w3.org/2000/svg','path'),PC=new Map();
function pts(d){let r=PC.get(d);if(r)return r;pe.setAttribute('d',d);const L=pe.getTotalLength(),n=Math.max(26,Math.min(170,Math.round(L/6)));r=[];for(let i=0;i<=n;i++){const p=pe.getPointAtLength(L*i/n);r.push([p.x,p.y])}r.L=L;if(PC.size>6000)PC.clear();PC.set(d,r);return r}
// one tapered brush stroke along a path
function ink(d,w=5,c=INK,o={}){w/=LS;return d.split(/(?=M)/).filter(q=>q.length>3).map(q=>{let P=pts(q);const L0=P.L,cz=/[zZ]\s*$/.test(q);if(cz&&!o.shut&&L0*1>60){const k=Math.floor(rnd(L0)*P.length*.9),g=Math.max(1,Math.round(P.length*.022));P=P.slice(k).concat(P.slice(1,k+1));P=P.slice(0,P.length-g);P.L=L0}const n=P.length-1,cd=cz&&!(!o.shut&&L0>60),A=[],B=[],sd=(P.L*7.3)%6;
 for(let i=0;i<=n;i++){const a=P[cd?(i-1+n)%n:Math.max(0,i-1)],b=P[cd?(i+1)%n:Math.min(n,i+1)];let tx=b[0]-a[0],ty=b[1]-a[1],l=Math.hypot(tx,ty)||1;tx/=l;ty/=l;const t=i/n;
  let k=cd?1:Math.min(1,Math.min(t,1-t)*7+.22);if(o.flat)k=1;k*=.82+.3*Math.sin(t*PI*2+sd)*.5+.22*Math.abs(tx);const h=w*k/2;A.push(`${(P[i][0]-ty*h).toFixed(1)},${(P[i][1]+tx*h).toFixed(1)}`);B.unshift(`${(P[i][0]+ty*h).toFixed(1)},${(P[i][1]-tx*h).toFixed(1)}`)}
 return cd?`<path fill="${c}" fill-rule="evenodd" d="M${A.join('L')}ZM${B.join('L')}Z"/>`:`<path fill="${c}" d="M${A.join('L')}L${B.join('L')}Z"/>`}).join('')}
const F=(d,c,x='')=>`<path d="${d}" fill="${c}" ${x}/>`;
// filled shape + soft flat shadow on one side + ink outline
function shp(d,c,o={}){const i='c'+ID++;return F(d,c)+(o.sh?`<clipPath id="${i}"><path d="${d}"/></clipPath><g clip-path="url(#${i})">${F(o.sh,o.sc||'#00000022')}</g>`:'')+(o.in?`<clipPath id="q${i}"><path d="${d}"/></clipPath><g clip-path="url(#q${i})">${o.in}</g>`:'')+(o.w===0?'':ink(d,o.w||5,o.c))}
const G=(x,y,s,r,fn,sx)=>{const q=LS;LS*=s;const c=fn();LS=q;return `<g transform="translate(${x} ${y}) rotate(${r||0}) scale(${(sx||1)*s} ${s})">${c}</g>`};
const el=(x,y,a,b=a)=>`M${x-a},${y}a${a},${b} 0 1 0 ${2*a},0a${a},${b} 0 1 0 ${-2*a},0Z`;
const rr=(x,y,w,h,r)=>`M${x+r},${y}h${w-2*r}q${r},0 ${r},${r}v${h-2*r}q0,${r} ${-r},${r}h${-(w-2*r)}q${-r},0 ${-r},${-r}v${-(h-2*r)}q0,${-r} ${r},${-r}Z`;
const tube=(d,w,c,lw=5)=>`<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w+lw*1.7/LS}" stroke-linejoin="round" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;
const shadow=(x,y,a,b=a*.17)=>F(el(x,y,a,b),'#00000026');
const show=c=>{document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${c}</svg>`};
