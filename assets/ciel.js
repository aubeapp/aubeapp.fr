// Le ciel d'Aube : mer, soleil, nuages, étoiles, calculés en direct (WebGL). Même recette à porter en Metal dans l'app.
// Réglages d'une scène : e hauteur du soleil (radians), c nuages, s houle, m lune, y ligne d'horizon (0 en bas, 1 en haut), x azimut, f brume.
const FRAG = `
precision highp float;
uniform vec2 R; uniform float T,E,C,S,M,Y,X,F;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
const mat2 Q=mat2(1.6,1.2,-1.2,1.6);
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=Q*p;a*=.5;}return s;}
vec3 sunDir(){return normalize(vec3(X,tan(E),1.));}
vec3 moonDir(){return normalize(vec3(X,.42,1.));}
vec3 sky(vec3 d,vec3 l,float disc){
  float day=smoothstep(.04,.6,E),night=1.-smoothstep(-.34,-.02,E),tw=exp(-pow((E+.01)/.17,2.));
  float y=max(d.y,0.);
  vec3 zen=mix(mix(vec3(.045,.125,.25),vec3(.10,.27,.60),day),vec3(.006,.011,.038),night);
  vec3 hor=mix(mix(vec3(.98,.47,.24),vec3(.66,.80,.93),day),vec3(.030,.050,.125),night);
  vec3 mid=mix(mix(vec3(.66,.34,.27),vec3(.34,.56,.84),day),vec3(.014,.024,.072),night);
  vec3 c=mix(hor,mid,1.-exp(-y*7.));c=mix(c,zen,1.-exp(-y*2.6));
  float az=pow(max(dot(normalize(d.xz+1e-4),normalize(l.xz)),0.),6.);
  c+=vec3(1.,.36,.12)*tw*exp(-y*8.)*(.10+.75*az);
  float m=max(dot(d,l),0.),vis=smoothstep(-.07,.02,E);
  vec3 sc=mix(vec3(1.,.44,.17),vec3(1.,.90,.74),smoothstep(0.,.45,E));
  c+=sc*vis*(.16*pow(m,9.)+.38*pow(m,70.)+.9*pow(m,900.));
  c+=sc*vis*disc*5.*smoothstep(.99905,.99925,m);
  if(M>0.){float q=max(dot(d,moonDir()),0.);c+=vec3(.55,.66,.90)*M*(.10*pow(q,12.)+.35*pow(q,220.)+2.6*disc*smoothstep(.9993,.99945,q));}
  return c;}
vec3 clouds(vec3 d,vec3 l,vec3 c){
  if(d.y<.004)return c;
  float day=smoothstep(.04,.6,E),night=1.-smoothstep(-.34,-.02,E);
  vec2 p=d.xz/(d.y+.10)*1.15+vec2(T*.012,T*.004);
  vec2 w=vec2(fbm(p*.7+3.),fbm(p*.7+9.));p+=w*.9;
  float v=fbm(p*vec2(.85,1.5)),k=1.-C;
  float a=smoothstep(k*.62+.16,k*.62+.48,v);
  vec3 q=M>0.?moonDir():l;
  float lit=clamp(.42+(v-fbm((p+normalize(q.xz-d.xz*.6)*.34)*vec2(.85,1.5)))*3.1,0.,1.);
  float near=pow(max(dot(d,q),0.),5.);
  vec3 hi=mix(mix(vec3(1.,.55,.34),vec3(1.,.98,.95),day),vec3(.10,.13,.24)+M*vec3(.16,.19,.27)*near,night);
  vec3 lo=mix(mix(vec3(.20,.14,.19),vec3(.52,.62,.76),day),vec3(.010,.016,.045),night);
  vec3 cc=mix(lo,hi*(.62+.95*near),lit);
  cc=mix(cc,lo*.55,S*.55*smoothstep(.45,.8,v));
  float edge=(1.-a)*a*4.;cc+=hi*edge*near*.5*(1.-night*.7);
  return mix(c,cc,a*smoothstep(.0,.16,d.y)*.94);}
float wv(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*abs(n(p+T*(.22+.08*float(i)))*2.-1.);p=Q*p*1.05;a*=.46;}return 1.-s;}
void main(){
  vec2 u=gl_FragCoord.xy/R;
  vec3 d=normalize(vec3((u.x-.5)*R.x/R.y,u.y-Y,.92)),l=sunDir(),c;
  float night=1.-smoothstep(-.34,-.02,E);
  if(d.y>=0.){
    c=sky(d,l,1.);
    if(night>0.){vec2 g=d.xy/d.z*95.;vec2 i=floor(g),o=fract(g)-.5;float r=h(i);
      vec2 j=(vec2(h(i+7.),h(i+13.))-.5)*.7;
      float st=smoothstep(.962,1.,r)*smoothstep(.15,.0,length(o-j))*(.55+.45*sin(T*1.5+r*400.));
      c+=night*st*vec3(.85,.90,1.)*smoothstep(.02,.35,d.y)*1.25;}
    c=clouds(d,l,c);
  }else{
    float t=-1./min(d.y,-.0015);vec2 p=d.xz*t;p.y+=T*.10;
    float e=.018+.004*t,am=(.16+.30*S)/(1.+t*.035),fr=1.35;
    float a0=wv(p*fr),ax=wv((p+vec2(e,0))*fr),az=wv((p+vec2(0,e))*fr);
    vec3 N=normalize(vec3(-(ax-a0)/e*am*.36,1.,-(az-a0)/e*am*.36));
    vec3 r=reflect(d,N);r.y=abs(r.y)+.012;r=normalize(r);
    float fz=.03+.97*pow(1.-max(dot(-d,N),0.),5.);
    vec3 q=sky(r,l,0.);q=mix(q,q*vec3(.72,.74,.82),C*.7);
    float day=smoothstep(.04,.6,E);
    vec3 deep=mix(mix(vec3(.030,.034,.062),vec3(.015,.115,.19),day),vec3(.003,.006,.018),night);
    c=mix(deep,q,fz);
    vec3 sc=mix(vec3(1.,.42,.16),vec3(1.,.88,.70),smoothstep(0.,.45,E));
    float sp=pow(max(dot(r,l),0.),260.);c+=sc*sp*2.6*smoothstep(-.07,.03,E);
    if(M>0.)c+=vec3(.60,.70,.95)*M*pow(max(dot(r,moonDir()),0.),190.)*1.5;
    c+=vec3(.9,.93,1.)*S*.16*smoothstep(.78,.94,a0)*(1.-night*.8);
    c=mix(c,sky(normalize(vec3(d.x,.004,d.z)),l,0.),1.-exp(-t*(.006+.03*F)));
  }
  vec3 fog=sky(normalize(vec3(d.x,.03,d.z)),l,0.);
  c=mix(c,fog*.92,F*exp(-abs(d.y)*5.));
  float g=dot(c,vec3(.3,.5,.2));c=mix(c,g*vec3(.50,.64,.80)+c*.10,smoothstep(.45,1.,S)*.86);
  c=1.-exp(-c*1.42);c=pow(c,vec3(.94));
  c+=(h(gl_FragCoord.xy+fract(T))-.5)/160.;
  gl_FragColor=vec4(c,1.);}`;
function Ciel(canvas){
  const gl=canvas.getContext('webgl',{antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!gl)return null;
  const mk=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o};
  const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,FRAG));gl.linkProgram(p);gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.bindAttribLocation(p,0,'a');gl.vertexAttribPointer(gl.getAttribLocation(p,'a'),2,gl.FLOAT,false,0,0);
  const U={};for(const k of 'RTECSMYXF')U[k]=gl.getUniformLocation(p,k);
  return{size(w,h){canvas.width=w;canvas.height=h},draw(s,t){const w=canvas.width,h=canvas.height;gl.viewport(0,0,w,h);gl.uniform2f(U.R,w,h);gl.uniform1f(U.T,t);gl.uniform1f(U.E,s.e);gl.uniform1f(U.C,s.c);gl.uniform1f(U.S,s.s);gl.uniform1f(U.M,s.m);gl.uniform1f(U.Y,s.y);gl.uniform1f(U.X,s.x);gl.uniform1f(U.F,s.f);gl.drawArrays(gl.TRIANGLES,0,3)}};
}
