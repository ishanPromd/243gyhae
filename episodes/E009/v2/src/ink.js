// thin, plain pen line on empty paper. flat colours only
const INK='#17151a',P='#ecebdc',PI=Math.PI;let ID=0,LW=5;
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
function sm(p,cl){const n=p.length,g=i=>cl?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];let d=`M${p[0][0].toFixed(1)},${p[0][1].toFixed(1)}`;for(let i=0;i<(cl?n:n-1);i++){const a=g(i-1),b=g(i),c=g(i+1),e=g(i+2),k=.18,u=b[2]?[b[0]+(c[0]-b[0])*.3,b[1]+(c[1]-b[1])*.3]:[b[0]+(c[0]-a[0])*k,b[1]+(c[1]-a[1])*k],v=c[2]?[c[0]-(c[0]-b[0])*.3,c[1]-(c[1]-b[1])*.3]:[c[0]-(e[0]-b[0])*k,c[1]-(e[1]-b[1])*k];d+=`C${u.map(z=>z.toFixed(1))} ${v.map(z=>z.toFixed(1))} ${c[0].toFixed(1)},${c[1].toFixed(1)}`}return d+(cl?'Z':'')}
const pe=document.createElementNS('http://www.w3.org/2000/svg','path');
function pts(d,st=6){pe.setAttribute('d',d);const L=pe.getTotalLength(),n=Math.max(12,Math.min(320,Math.round(L/st))),r=[];for(let i=0;i<=n;i++){const q=pe.getPointAtLength(L*i/n);r.push([q.x,q.y])}return r}
const memo=new Map();
function ink(d,w,c=INK){const K=d+'|'+w+c;let o=memo.get(K);if(o!==undefined)return o;o=d.split(/(?=M)/).filter(q=>q.length>3).map(q=>{const cd=/Z\s*$/.test(q),R=pts(q),n=R.length-1,A=[],B=[],sd=(d.length%17);
 for(let i=0;i<=n;i++){const a=R[cd?(i-1+n)%n:Math.max(0,i-1)],b=R[cd?(i+1)%n:Math.min(n,i+1)];let x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y)||1;x/=l;y/=l;const t=i/n,wob=.16*Math.sin(t*2*PI*2+sd)+.1*Math.sin(t*2*PI*5+sd*2),k=cd?.95+wob:(.55+.5*Math.pow(Math.sin(t*PI),.5))*(1+wob*.6),h=w*k/2;A.push(`${(R[i][0]-y*h).toFixed(1)},${(R[i][1]+x*h).toFixed(1)}`);B.unshift(`${(R[i][0]+y*h).toFixed(1)},${(R[i][1]-x*h).toFixed(1)}`)}
 return cd?`<path fill="${c}" fill-rule="evenodd" d="M${A.join('L')}ZM${B.join('L')}Z"/>`:`<path fill="${c}" d="M${A.join('L')}L${B.join('L')}Z"/>`}).join('');if(memo.size>9000)memo.clear();memo.set(K,o);return o}
const F=(d,c,x='')=>`<path d="${d}" fill="${c}" ${x}/>`;
const el=(x,y,a,b=a)=>`M${(x-a).toFixed(1)},${y.toFixed(1)}a${a},${b} 0 1 0 ${2*a},0a${a},${b} 0 1 0 ${-2*a},0Z`;
const D=(p,c,o={})=>{const d=typeof p==='string'?p:sm(p,1),i='k'+ID++;return F(d,c)+(o.in?`<clipPath id="${i}"><path d="${d}"/></clipPath><g clip-path="url(#${i})">${o.in}</g>`:'')+(o.w===0?'':ink(d,(o.w||1)*LW,o.c))};
const L=(p,w=1,c)=>ink(typeof p==='string'?p:sm(p),w*LW,c);
// limb: a tube along points, width w0 -> w1
function tube(p,w0,w1,c,o={}){const R=pts(sm(p),8),n=R.length-1,A=[],B=[];for(let i=0;i<=n;i++){const a=R[Math.max(0,i-1)],b=R[Math.min(n,i+1)];let x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y)||1;x/=l;y/=l;const h=(w0+(w1-w0)*i/n)/2;A.push([R[i][0]-y*h,R[i][1]+x*h]);B.unshift([R[i][0]+y*h,R[i][1]-x*h])}const q=a=>a.map(z=>z.map(v=>v.toFixed(1)).join(',')).join('L');const s='M'+q(A)+'L'+q(B)+'Z';return F(s,c)+L('M'+q(A),1)+L('M'+q(B),1)+(o.end?L('M'+A[n].map(v=>v.toFixed(1))+'L'+B[0].map(v=>v.toFixed(1)),1):'')}
const X=(x,y,sx,sy,r,c)=>`<g transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${(r||0).toFixed(2)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)})">${c}</g>`;
// draw something at a scale but keep the pen the same width
const at=(x,y,s,fn,r=0,flip=1)=>{const o=LW;LW=o/s;const c=fn();LW=o;return X(x,y,s*flip,s,r,c)};
const show=c=>{document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${c}</svg>`};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),li=(f,a,b)=>cl((f-a)/(b-a)),e=(f,a,b)=>{const t=li(f,a,b);return t*t*(3-2*t)},mx=(a,b,t)=>a+(b-a)*t;
const pop=(f,a,n=7)=>{const t=(f-a)/n;return t<=0?0:t>=1.6?1:1-Math.exp(-5*t)*Math.cos(7*t)};
