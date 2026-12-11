/* How Far site script: mobile menu, hero motion, stories carousel, tracker search. No libraries. */
(function(){
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
// Mobile menu
var mb=document.querySelector('.menu-btn'),nv=document.getElementById('site-nav');
if(mb&&nv){mb.addEventListener('click',function(){var o=mb.getAttribute('aria-expanded')==='true';mb.setAttribute('aria-expanded',String(!o));nv.classList.toggle('open',!o);});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nv.classList.contains('open')){nv.classList.remove('open');mb.setAttribute('aria-expanded','false');mb.focus();}});}
// Hero: slow "neural network" of drifting nodes on a canvas
var cv=document.querySelector('.hero-bg');
if(cv&&cv.getContext){var cx=cv.getContext('2d'),W,H,P=[],dpr=Math.min(window.devicePixelRatio||1,2),raf=0,vis=true;
function size(){var r=cv.getBoundingClientRect();W=r.width;H=r.height;cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0);
var n=Math.round(Math.min(60,Math.max(18,W*H/16000)));P=[];for(var i=0;i<n;i++)P.push({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.25,vy:(Math.random()-.5)*.25,r:1.2+Math.random()*1.8,a:i%9===0});}
function draw(){cx.clearRect(0,0,W,H);var D=130;
for(var i=0;i<P.length;i++){var p=P[i];for(var j=i+1;j<P.length;j++){var q=P[j],dx=p.x-q.x,dy=p.y-q.y,d=dx*dx+dy*dy;if(d<D*D){cx.strokeStyle='rgba(15,76,92,'+(0.16*(1-Math.sqrt(d)/D))+')';cx.lineWidth=1;cx.beginPath();cx.moveTo(p.x,p.y);cx.lineTo(q.x,q.y);cx.stroke();}}}
for(i=0;i<P.length;i++){p=P[i];cx.fillStyle=p.a?'rgba(242,184,75,.9)':'rgba(15,76,92,.35)';cx.beginPath();cx.arc(p.x,p.y,p.a?p.r+1:p.r,0,6.283);cx.fill();}}
function step(){for(var i=0;i<P.length;i++){var p=P[i];p.x+=p.vx;p.y+=p.vy;if(p.x<0||p.x>W)p.vx*=-1;if(p.y<0||p.y>H)p.vy*=-1;}draw();raf=requestAnimationFrame(step);}
function start(){if(!RM&&vis&&!raf&&!document.hidden)raf=requestAnimationFrame(step);}function stop(){cancelAnimationFrame(raf);raf=0;}
size();draw();start();
var to;window.addEventListener('resize',function(){clearTimeout(to);to=setTimeout(function(){size();draw();},200);});
document.addEventListener('visibilitychange',function(){document.hidden?stop():start();});
if('IntersectionObserver'in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;vis?start():stop();}).observe(cv);}
// Carousel
var car=document.querySelector('.carousel');
if(car){var S=[].slice.call(car.querySelectorAll('.slide')),dots=[].slice.call(car.querySelectorAll('.dot')),cnt=car.querySelector('.car-count'),
pb=car.querySelector('.car-pause'),box=car.querySelector('.slides'),k=0,timer=0,userPaused=RM,hover=false,focus=false,DELAY=7000;
function show(n){k=(n+S.length)%S.length;S.forEach(function(s,i){s.hidden=i!==k;});dots.forEach(function(d,i){i===k?d.setAttribute('aria-current','true'):d.removeAttribute('aria-current');});cnt.textContent=(k+1)+' / '+S.length;}
function running(){return !userPaused&&!hover&&!focus;}
function sync(){clearInterval(timer);timer=0;if(running())timer=setInterval(function(){show(k+1);},DELAY);
pb.textContent=userPaused?'Play':'Pause';pb.setAttribute('aria-label',userPaused?'Start automatic rotation':'Pause automatic rotation');pb.setAttribute('aria-pressed',String(userPaused));}
pb.hidden=false;
pb.addEventListener('click',function(){userPaused=!userPaused;sync();});
car.querySelector('.car-prev').addEventListener('click',function(){show(k-1);});
car.querySelector('.car-next').addEventListener('click',function(){show(k+1);});
dots.forEach(function(d,i){d.addEventListener('click',function(){show(i);});});
car.addEventListener('keydown',function(e){if(e.target.tagName==='INPUT')return;if(e.key==='ArrowRight'){show(k+1);e.preventDefault();}else if(e.key==='ArrowLeft'){show(k-1);e.preventDefault();}});
car.addEventListener('mouseenter',function(){hover=true;sync();});car.addEventListener('mouseleave',function(){hover=false;sync();});
car.addEventListener('focusin',function(){focus=true;sync();});car.addEventListener('focusout',function(e){if(!car.contains(e.relatedTarget)){focus=false;sync();}});
show(0);sync();}
// Tracker search + filters
var q=document.getElementById('f-q');
if(q){var r=document.getElementById('f-rating'),a=document.getElementById('f-area'),c=document.getElementById('f-count'),none=document.getElementById('f-none'),L=[].slice.call(document.querySelectorAll('#cards .card'));
function go(){var n=0,t=q.value.trim().toLowerCase();L.forEach(function(el){var ok=(!r.value||el.dataset.rating===r.value)&&(!a.value||el.dataset.area===a.value)&&(!t||el.dataset.text.indexOf(t)>-1);el.hidden=!ok;if(ok)n++;});
c.textContent=n+' of '+L.length+' shown';none.hidden=n>0;
var p=new URLSearchParams();if(t)p.set('q',t);if(r.value)p.set('rating',r.value);if(a.value)p.set('area',a.value);history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));}
var p=new URLSearchParams(location.search);q.value=p.get('q')||'';r.value=p.get('rating')||'';a.value=p.get('area')||'';
q.addEventListener('input',go);r.onchange=a.onchange=go;document.getElementById('f-reset').onclick=function(){q.value=r.value=a.value='';go();q.focus();};go();}
})();
(function(){var sw=document.querySelector('.p2-sw');if(!sw)return;var K='howfar-region';
function show(r){sw.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.r===r?'true':'false');});
document.querySelectorAll('.p2-t tbody tr').forEach(function(tr){tr.hidden=!(r==='ALL'||tr.dataset.region===r);});}
var saved=null;try{saved=localStorage.getItem(K);}catch(e){}show(saved||'ALL');
sw.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;show(b.dataset.r);try{localStorage.setItem(K,b.dataset.r);}catch(e){}});})();
