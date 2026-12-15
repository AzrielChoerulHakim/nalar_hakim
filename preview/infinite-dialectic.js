/* The Infinite Dialectic — original swept metal ribbon, real WebGL mesh. */
(()=>{
 'use strict';
 const journal=document.documentElement.dataset.surface==='journal';
 const host=journal?document.body:document.querySelector('.nh-landing .landing-hero-stage');
 if(!host||host.querySelector('.nh-dialectic'))return;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const narrow=matchMedia('(max-width:899px)');
 const canvas=document.createElement('canvas');
 canvas.className='nh-dialectic';canvas.setAttribute('aria-hidden','true');
 let gl,program,buffer,count=0,uniforms,raf=0,last=0,elapsed=0,visible=true,lost=false,failed=false;
 const TAU=2*Math.PI;
 const vs=`attribute vec3 p;attribute vec3 n;
 uniform float angle;uniform float aspect;uniform float pitch;
 varying vec3 normal;varying vec3 position;
 vec3 rx(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(v.x,c*v.y-s*v.z,s*v.y+c*v.z);}
 vec3 ry(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(c*v.x+s*v.z,v.y,-s*v.x+c*v.z);}
 vec3 rz(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(c*v.x-s*v.y,s*v.x+c*v.y,v.z);}
 vec3 pose(vec3 v){return rz(rx(ry(v,angle),pitch),-.34);}
 void main(){vec3 q=pose(p);normal=pose(n);position=q;float d=6.3-q.z;
 gl_Position=vec4(q.x*2.65/max(aspect,1.0),q.y*2.65*min(aspect,1.0),d*.96-1.7,d);}`;
 const fs=`precision mediump float;
 varying vec3 normal;varying vec3 position;
 float panel(vec3 r,vec3 l,float power){return pow(max(dot(r,normalize(l)),0.0),power);}
 void main(){vec3 N=normalize(normal);vec3 V=normalize(vec3(0.,0.,6.3)-position);
 vec3 R=reflect(-V,N);float ndv=clamp(dot(N,V),0.0,1.0);
 float key=max(dot(N,normalize(vec3(-.8,1.,1.3))),0.);
 float rim=max(dot(N,normalize(vec3(1.,.3,-.65))),0.);
 float fres=pow(1.-ndv,3.5);
 vec3 base=vec3(.46,.105,.075);
 vec3 reflection=vec3(.92,.46,.32)*panel(R,vec3(-.65,.8,1.),12.)
  +vec3(.84,.22,.15)*panel(R,vec3(1.,.28,-.45),8.)
  +vec3(.96,.70,.54)*panel(R,vec3(.45,1.,.45),46.)
  +vec3(.42,.12,.095)*panel(R,vec3(-1.,-.6,.2),5.);
 vec3 c=base*(.11+.47*key+.13*rim)+reflection*(.62+.32*fres)+vec3(.35,.09,.065)*fres*.40;
 c=pow(max(c,vec3(0.)),vec3(.82));gl_FragColor=vec4(min(c,vec3(1.)),1.);}`;
 function mesh(){
  const steps=256,sides=16,vertices=[],points=[],normals=[];
  const unit=v=>{const d=Math.hypot(...v)||1;return v.map(x=>x/d);};
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  function path(u){const t=u*TAU*2.35-.8,r=.76+.43*Math.sin(Math.PI*u*.92)+.10*u;return [r*Math.cos(t),(u-.5)*3.02,r*Math.sin(t)];}
  for(let i=0;i<=steps;i++){
   const u=i/steps,t=u*TAU*2.35-.8,c=path(u),a=path(Math.max(0,u-.0005)),b=path(Math.min(1,u+.0005));
   const tangent=unit(b.map((x,k)=>x-a[k]));let radial=unit(cross(tangent,[0,1,0]));
   if(radial[0]*Math.cos(t)+radial[2]*Math.sin(t)<0)radial=radial.map(x=>-x);
   const bin=unit(cross(tangent,radial)),twist=.45*Math.sin(t*.56)+.24;
   const U=radial.map((x,k)=>x*Math.cos(twist)+bin[k]*Math.sin(twist));
   const B=bin.map((x,k)=>x*Math.cos(twist)-radial[k]*Math.sin(twist));
   const taper=.10+.90*Math.min(1,Math.sin(Math.PI*u)*5.5),w=.32*taper,h=.092*taper;
   for(let j=0;j<sides;j++){
    const k=j/sides*TAU,x=Math.cos(k),y=Math.sin(k);
    points.push(c.map((v,m)=>v+U[m]*x*w+B[m]*y*h));
    normals.push(unit(U.map((v,m)=>v*x/w+B[m]*y/h)));
   }
  }
  function add(i,j){const k=i*sides+(j+sides)%sides;vertices.push(...points[k],...normals[k]);}
  for(let i=0;i<steps;i++)for(let j=0;j<sides;j++){
   add(i,j);add(i+1,j);add(i+1,j+1);add(i,j);add(i+1,j+1);add(i,j+1);
  }
  // End caps close the tapered solid, rather than leaving a hollow ribbon.
  for(const i of [0,steps])for(let j=1;j<sides-1;j++){add(i,0);add(i,j);add(i,j+1);}
  return new Float32Array(vertices);
 }
 function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){gl.deleteShader(s);throw Error('Dialectic shader unavailable');}return s;}
 function init(){
  gl=canvas.getContext('webgl',{alpha:true,antialias:true,depth:true,premultipliedAlpha:true,powerPreference:'low-power',preserveDrawingBuffer:false});
  if(!gl)return false;
  const v=shader(gl.VERTEX_SHADER,vs),f=shader(gl.FRAGMENT_SHADER,fs);program=gl.createProgram();gl.attachShader(program,v);gl.attachShader(program,f);gl.linkProgram(program);gl.deleteShader(v);gl.deleteShader(f);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))return false;
  gl.useProgram(program);buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);const data=mesh();count=data.length/6;gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
  for(const [name,offset] of [['p',0],['n',12]]){const a=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,24,offset);}
  uniforms=['angle','aspect','pitch'].map(name=>gl.getUniformLocation(program,name));
  gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,0);return true;
 }
 function stop(){if(raf)cancelAnimationFrame(raf);raf=0;last=0;}
 function hide(){stop();canvas.removeAttribute('data-dialectic-ready');}
 function size(){const b=canvas.getBoundingClientRect();if(!b.width||!b.height)return false;const d=Math.min(devicePixelRatio||1,narrow.matches?1:1.35,900/Math.max(b.width,b.height));const w=Math.max(1,Math.round(b.width*d)),h=Math.max(1,Math.round(b.height*d));if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}gl.viewport(0,0,w,h);return true;}
 function draw(){gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform1f(uniforms[0],.72+elapsed*(journal?.13:.25));gl.uniform1f(uniforms[1],canvas.width/canvas.height);gl.uniform1f(uniforms[2],.32+.10*Math.sin(elapsed*.13));gl.drawArrays(gl.TRIANGLES,0,count);canvas.setAttribute('data-dialectic-ready','');}
 function tick(now){raf=0;if(reduced.matches||document.hidden||!visible||lost||failed)return;const interval=journal?50:33;if(!last||now-last>=interval){elapsed+=last?Math.min((now-last)/1000,.12):0;last=now;draw();}raf=requestAnimationFrame(tick);}
 function sync(){stop();if(reduced.matches||lost||failed){hide();return;}if(document.hidden||!visible)return;try{if(!gl&&!init()){failed=true;hide();return;}if(size()){draw();raf=requestAnimationFrame(tick);}}catch(e){failed=true;hide();}}
 host.prepend(canvas);
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;hide();});
 canvas.addEventListener('webglcontextrestored',()=>{lost=false;failed=false;gl=null;sync();});
 reduced.addEventListener('change',sync);narrow.addEventListener('change',sync);
 window.addEventListener('resize',sync,{passive:true});document.addEventListener('visibilitychange',sync);window.addEventListener('pagehide',stop);window.addEventListener('pageshow',sync);
 if(!journal&&'IntersectionObserver' in window)new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync();}).observe(host);
 if('ResizeObserver' in window)new ResizeObserver(sync).observe(canvas);
 sync();
})();
