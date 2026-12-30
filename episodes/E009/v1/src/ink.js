// Brush engine 2: smooth hand-placed curves, line is heavy on the shadow side and thin towards the light
const INK='#1a1420',P='#e8edf0',PI=Math.PI;let ID=0;
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
// points -> smooth path. third value 1 = sharp corner
function sm(p,cl){const n=p.length,g=i=>cl?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];let d=`M${p[0][0]},${p[0][1]}`;for(let i=0;i<(cl?n:n-1);i++){const a=g(i-1),b=g(i),c=g(i+1),e=g(i+2),k=.18,u=b[2]?[b[0]+(c[0]-b[0])*.3,b[1]+(c[1]-b[1])*.3]:[b[0]+(c[0]-a[0])*k,b[1]+(c[1]-a[1])*k],v=c[2]?[c[0]-(c[0]-b[0])*.3,c[1]-(c[1]-b[1])*.3]:[c[0]-(e[0]-b[0])*k,c[1]-(e[1]-b[1])*k];d+=`C${u.map(z=>z.toFixed(1))} ${v.map(z=>z.toFixed(1))} ${c[0]},${c[1]}`}return d+(cl?'Z':'')}
const pe=document.createElementNS('http://www.w3.org/2000/svg','path');
function pts(d){pe.setAttribute('d',d);const L=pe.getTotalLength(),n=Math.max(16,Math.min(260,Math.round(L/6))),r=[];for(let i=0;i<=n;i++){const q=pe.getPointAtLength(L*i/n);r.push([q.x,q.y])}return r}
// w: main width. closed shapes get weight at the lower right, open strokes taper at both ends
var ink=function(d,w=7,c=INK){return d.split(/(?=M)/).filter(q=>q.length>3).map(q=>{const cd=/Z\s*$/.test(q),R=pts(q),n=R.length-1,A=[],B=[];let ar=0;for(let i=0;i<n;i++)ar+=R[i][0]*R[i+1][1]-R[i+1][0]*R[i][1];const sg=ar>0?1:-1;
 for(let i=0;i<=n;i++){const a=R[cd?(i-1+n)%n:Math.max(0,i-1)],b=R[cd?(i+1)%n:Math.min(n,i+1)];let x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y)||1;x/=l;y/=l;const nx=y*sg,ny=-x*sg,t=i/n;let k=cd?.72+.5*Math.max(-.7,nx*.55+ny*.83):Math.pow(Math.sin(Math.min(1,Math.max(0,t))*PI),.55)*1.05+.08;const h=w*k/2;A.push(`${(R[i][0]-y*h).toFixed(1)},${(R[i][1]+x*h).toFixed(1)}`);B.unshift(`${(R[i][0]+y*h).toFixed(1)},${(R[i][1]-x*h).toFixed(1)}`)}
 return cd?`<path fill="${c}" fill-rule="evenodd" d="M${A.join('L')}ZM${B.join('L')}Z"/>`:`<path fill="${c}" d="M${A.join('L')}L${B.join('L')}Z"/>`}).join('')};
const F=(d,c,x='')=>`<path d="${d}" fill="${c}" ${x}/>`;
const el=(x,y,a,b=a)=>`M${x-a},${y}a${a},${b} 0 1 0 ${2*a},0a${a},${b} 0 1 0 ${-2*a},0Z`;
// filled drawing: colour, things clipped inside (shadows, patterns), outline
const D=(p,c,o={})=>{const d=typeof p==='string'?p:sm(p,1),i='k'+ID++;return F(d,c)+(o.in?`<clipPath id="${i}"><path d="${d}"/></clipPath><g clip-path="url(#${i})">${o.in}</g>`:'')+(o.w===0?'':ink(d,o.w||7,o.c))};
const L=(p,w=6,c)=>ink(typeof p==='string'?p:sm(p),w,c);
const Sh=(p,c='#2a104033')=>F(sm(p,1),c);
const G=(x,y,s,r,c,sx=1)=>`<g transform="translate(${x} ${y}) rotate(${r||0}) scale(${s*sx} ${s})">${c}</g>`;
const show=c=>{document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${c}</svg>`};
{const M=new Map(),o=ink;ink=function(d,w=7,c=INK){const k=d+'|'+w+c;let r=M.get(k);if(r===undefined){r=o(d,w,c);if(M.size>9000)M.clear();M.set(k,r)}return r}}
