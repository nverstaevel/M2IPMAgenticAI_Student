/* Interactions du site. Sans JavaScript, tout le contenu reste lisible. */
(function(){
'use strict';
const root=document.body.dataset.root||'', $=(s,e=document)=>e.querySelector(s), $$=(s,e=document)=>[...e.querySelectorAll(s)];
const lire=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(e){return d}};
const ecrire=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const echap=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/’/g,"'").replace(/\u00a0/g,' ');
const petit=matchMedia('(max-width:860px)');

/* thème */
$('#btn-theme').onclick=()=>{const d=document.documentElement,n=d.dataset.theme==='dark'?'light':'dark';d.dataset.theme=n;try{localStorage.setItem('m2ipm:theme',n)}catch(e){}};

/* menus : un seul ouvert à la fois sur grand écran, tout déplié sur téléphone */
const nav=$('.top>nav'), menus=$$('.menu'), bm=$('#btn-menu');
const fermerMenus=()=>menus.forEach(m=>m.open=false);
menus.forEach(m=>m.addEventListener('toggle',()=>{if(m.open&&!petit.matches)menus.forEach(x=>{if(x!==m)x.open=false})}));
function panneau(o){nav.classList.toggle('open',o);bm.setAttribute('aria-expanded',o);menus.forEach(m=>m.open=o);document.body.style.overflow=o?'hidden':''}
bm.onclick=()=>panneau(!nav.classList.contains('open'));
petit.addEventListener('change',()=>{panneau(false);sommaire(false)});
document.addEventListener('click',e=>{if(!petit.matches&&!e.target.closest('.menu'))fermerMenus()});

/* sommaire en bas d'écran sur téléphone */
const side=$('.side'), bs=$('#btn-somm');
function sommaire(o){if(!side)return;side.classList.toggle('open',o);bs.setAttribute('aria-expanded',o)}
if(side){bs.onclick=()=>sommaire(!side.classList.contains('open'));side.addEventListener('click',e=>{if(e.target.closest('a'))sommaire(false)});
 document.addEventListener('click',e=>{if(side.classList.contains('open')&&!side.contains(e.target)&&!bs.contains(e.target))sommaire(false)})}

/* progression : cases cochées, gardées dans ce navigateur */
const K='m2ipm:checks', etat=()=>lire(K,{});
function peindre(){const o=etat();
 $$('[data-prefix][data-total]').forEach(el=>{let n=0;for(const k in o)if(o[k]&&k.startsWith(el.dataset.prefix))n++;const p=+el.dataset.total?Math.min(100,Math.round(100*n/el.dataset.total)):0;const i=$('.bar i',el),t=$('.pct',el);if(i)i.style.width=p+'%';if(t)t.textContent=p+' %'});
 $$('.side .et[data-k]').forEach(a=>{a.classList.toggle('fait',!!o[a.dataset.k]);const s=$('.sr',a);if(s)s.textContent=o[a.dataset.k]?' (validée)':''})}
$$('input[data-k]').forEach(c=>{c.checked=!!etat()[c.dataset.k];c.addEventListener('change',()=>{const o=etat();if(c.checked)o[c.dataset.k]=1;else delete o[c.dataset.k];ecrire(K,o);peindre()})});
peindre();

/* tableaux trop larges : défilement au clavier */
$$('.tw,.fig').forEach(x=>{if(x.scrollWidth>x.clientWidth+1){x.tabIndex=0;x.setAttribute('role','region');x.setAttribute('aria-label',x.matches('.fig')?'Schéma, à faire défiler':'Tableau, à faire défiler')}});

/* copier le code */
$$('.codehilite,pre').forEach(b=>{if(b.tagName==='PRE'&&b.closest('.codehilite'))return;const btn=document.createElement('button');btn.className='copy';btn.type='button';btn.textContent='Copier';
 btn.onclick=()=>{const t=($('code',b)||$('pre',b)||b).innerText.replace(/\n?Copier$/,'');if(navigator.clipboard)navigator.clipboard.writeText(t).then(()=>{btn.textContent='Copié';setTimeout(()=>btn.textContent='Copier',1500)})};b.appendChild(btn)});

/* où suis-je : section courante dans le sommaire, et dernière étape visitée */
const liens=$$('.toc a'), sujet=$('.sujet'), parties=$$('.partie'), td=document.body.dataset.td;
let ici='';
function marquer(id){if(!id||id===ici)return;const a=liens.find(l=>l.getAttribute('href')==='#'+id);if(!a)return;ici=id;
 liens.forEach(l=>{l.classList.toggle('on',l===a);l===a?l.setAttribute('aria-current','location'):l.removeAttribute('aria-current')});
 if(!petit.matches&&side.scrollHeight>side.clientHeight){const h=a.offsetTop-side.clientHeight/2;side.scrollTop=h}
 $('#btn-somm span').textContent=a.dataset.court||a.textContent;
 if(td)ecrire('m2ipm:dernier',{u:'td/'+td+'.html#'+id,t:td.toUpperCase()+(a.dataset.court?', '+a.dataset.court.toLowerCase():'')})}
if(liens.length){const cibles=liens.map(a=>document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)))).filter(Boolean);
 let tic=0;const voir=()=>{tic=0;if(document.body.classList.contains('pas-a-pas'))return;let c=null;for(const h of cibles){if(h.getBoundingClientRect().top<innerHeight*.35)c=h;else break}
  if(innerHeight+scrollY>document.documentElement.scrollHeight-4)c=cibles[cibles.length-1];if(c)marquer(c.id)};
 addEventListener('scroll',()=>{if(!tic)tic=requestAnimationFrame(voir)},{passive:true});voir()}

/* sujet : tout, ou une partie à la fois */
if(td&&parties.length){const boutons=$$('.vue button'), pas=$('.pas');let cur=0;
 const nom=i=>{const h=$('h2,h3',parties[i]);return h.dataset.court||h.textContent.replace(/#$/,'').trim()};
 function montrer(i,defiler){cur=Math.max(0,Math.min(parties.length-1,i));parties.forEach((p,j)=>p.classList.toggle('vu',j===cur));
  const [a,b]=pas.children;a.hidden=cur===0;b.hidden=cur===parties.length-1;if(cur)a.textContent='Précédent : '+nom(cur-1);if(cur<parties.length-1)b.textContent='Suivant : '+nom(cur+1);
  marquer($('h2,h3',parties[cur]).id);if(defiler)$('.vue').scrollIntoView()}
 const pour=h=>{const e=h&&document.getElementById(decodeURIComponent(h.slice(1)));return e?parties.findIndex(p=>p.contains(e)):-1};
 function mode(m,garder){const un=m==='un';const vis=un?Math.max(0,pour('#'+ici)):0;document.body.classList.toggle('pas-a-pas',un);boutons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===m));if(garder)ecrire('m2ipm:vue',m);
  if(un){const h=pour(location.hash);montrer(garder?vis:(h>=0?h:0),false)}else if(garder&&ici)document.getElementById(ici).scrollIntoView()}
 boutons.forEach(b=>b.onclick=()=>mode(b.dataset.v,true));
 pas.children[0].onclick=()=>{montrer(cur-1,true)};pas.children[1].onclick=()=>{montrer(cur+1,true)};
 document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||!document.body.classList.contains('pas-a-pas'))return;const i=pour(a.getAttribute('href'));if(i>=0){e.preventDefault();montrer(i,true);history.replaceState(null,'',a.getAttribute('href'))}});
 addEventListener('hashchange',()=>{const i=pour(location.hash);if(i>=0&&document.body.classList.contains('pas-a-pas'))montrer(i,true)});
 if(lire('m2ipm:vue','tout')==='un')mode('un',false)}

/* accueil : reprendre, et l'application qui grandit */
const rep=$('#reprendre'), der=lire('m2ipm:dernier',null);
if(rep&&der&&/^td\/td[1-6]\.html/.test(der.u)){rep.href=der.u;rep.textContent='Reprendre : '+der.t;rep.hidden=false;$('#premier').classList.add('ghost')}
const cr=$('.crois');
if(cr){const bt=$$('.seg button',cr), txt=$$('.dit',cr);
 const voir=n=>{bt.forEach((b,i)=>b.setAttribute('aria-pressed',i+1===n));txt.forEach((t,i)=>t.hidden=i+1!==n);$$('.g',cr).forEach(g=>{const k=+g.dataset.n;g.classList.toggle('futur',k>n);g.classList.toggle('neuf',k===n)})};
 bt.forEach((b,i)=>b.onclick=()=>voir(i+1));$('.seg',cr).hidden=false;const m=der&&/^td\/td([1-6])/.exec(der.u);voir(m?+m[1]:1)}

/* filtres des notions et des recettes, réglables par l'adresse (?td=td3) */
const fl=$('#filtres');
if(fl){const s={fam:'',td:''},ps=new URLSearchParams(location.search),bt=$$('button',fl);for(const k in s)if(ps.get(k)&&bt.some(b=>b.dataset.f===k&&b.dataset.v===ps.get(k)))s[k]=ps.get(k);
 const ap=()=>{let n=0;bt.forEach(b=>b.setAttribute('aria-pressed',s[b.dataset.f]===b.dataset.v));$$('a.rec').forEach(c=>{const ok=(!s.fam||c.dataset.fam===s.fam)&&(!s.td||c.dataset.td.split(' ').includes(s.td));c.hidden=!ok;if(ok)n++});$$('.famrec').forEach(f=>f.hidden=!$('a.rec:not([hidden])',f));$('#nb').textContent=n===0?'Aucune fiche pour ces filtres. Choisissez « Toutes » ou « Tous ».':n+(n>1?' fiches':' fiche')};
 bt.forEach(b=>b.onclick=()=>{s[b.dataset.f]=b.dataset.v;ap();const u=new URLSearchParams();for(const k in s)if(s[k])u.set(k,s[k]);history.replaceState(null,'',location.pathname+(u+''?'?'+u:''))});ap()}

/* dépannage : filtrer les symptômes */
const sy=$('#symptome');
if(sy){const rs=$$('.sympt tbody tr');sy.addEventListener('input',()=>{const m=norm(sy.value).split(/\s+/).filter(Boolean);let n=0;rs.forEach(r=>{const t=norm(r.textContent);r.hidden=!m.every(x=>t.includes(x));if(!r.hidden)n++});$$('.sympt').forEach(x=>x.hidden=!$('tbody tr:not([hidden])',x));
  $('.card').hidden=m.length>0&&n>0;
  $('#nb').textContent=m.length?(n?n+(n>1?' symptômes trouvés':' symptôme trouvé'):'Aucun symptôme ne contient ces mots. Essayez un seul mot du message d\u2019erreur, ou suivez la recette de diagnostic.'):''})}

/* recherche */
const dlg=$('#search'),q=$('#q'),res=$('#res');let idx=null,sel=0;
async function charger(){if(idx)return;try{idx=(await(await fetch(root+'assets/search-index.json')).json()).map(d=>({...d,n:norm(d.t),m:norm(d.p||''),b:norm(d.x)}))}catch(e){idx=[]}}
function ouvrir(){if(!dlg.open)dlg.showModal();q.select();charger().then(chercher)}
$('#btn-search').onclick=ouvrir;$$('[data-chercher]').forEach(b=>b.onclick=ouvrir);
dlg.addEventListener('click',e=>{if(e.target===dlg)dlg.close()});
$('form',dlg).addEventListener('submit',e=>{e.preventDefault();if(e.submitter&&e.submitter.value==='fermer')return dlg.close();const a=$$('a',res)[sel];if(a){dlg.close();location.href=a.href}});
function surligner(t,ms){const n=norm(t);if(n.length!==t.length)return echap(t);const z=[];ms.forEach(m=>{let i=-1;while((i=n.indexOf(m,i+1))>=0)z.push([i,i+m.length])});z.sort((a,b)=>a[0]-b[0]);let o='',p=0;z.forEach(([a,b])=>{if(a<p)return;o+=echap(t.slice(p,a))+'<mark>'+echap(t.slice(a,b))+'</mark>';p=b});return o+echap(t.slice(p))}
function extrait(d,ms){const i=Math.max(0,...ms.slice(0,1).map(m=>d.b.indexOf(m)));const a=Math.max(0,i-50);return(a?'… ':'')+surligner(d.x.slice(a,a+150),ms)+(a+150<d.x.length?' …':'')}
function chercher(){const ms=norm(q.value).split(/\s+/).filter(Boolean);$('#nres').textContent='';if(!ms.length||!idx){res.innerHTML='';return}
 const ph=ms.join(' ');const r=idx.map(d=>{let s=0;for(const m of ms){let k=0;if(d.n.includes(m))k=d.n.split(/[^a-z0-9]+/).includes(m)?12:8;else if(d.m.includes(m))k=4;else if(d.b.includes(m))k=1;if(!k)return null;s+=k}if(ms.length>1&&d.b.includes(ph))s+=5;if(!d.p)s+=3;if(d.g==='Cours')s-=2;return[d,s]}).filter(Boolean).sort((a,b)=>b[1]-a[1]);
 sel=0;$('#nres').textContent=r.length+(r.length>1?' résultats. ':' résultat. ');
 res.innerHTML=r.length?r.slice(0,12).map(([d],i)=>`<li><a class="${i?'':'sel'}" href="${root+d.u}"><span class="d"><span>${echap(d.g)}</span><span>${echap(d.p||'')}</span></span><b>${surligner(d.t,ms)}</b><span class="x">${extrait(d,ms)}</span></a></li>`).join(''):`<li><a class="sel" href="${root}depannage.html"><b>Rien pour « ${echap(q.value)} »</b><span class="x">Essayez un seul mot, sans faute de frappe, ou parcourez la page Dépannage.</span></a></li>`}
q.addEventListener('input',()=>charger().then(chercher));
q.addEventListener('keydown',e=>{if(e.key!=='ArrowDown'&&e.key!=='ArrowUp')return;const a=$$('a',res);if(!a.length)return;e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach((x,i)=>x.classList.toggle('sel',i===sel));a[sel].scrollIntoView({block:'nearest'})});
res.addEventListener('click',e=>{if(e.target.closest('a'))dlg.close()});

document.addEventListener('keydown',e=>{const saisie=/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
 if((e.key==='/'&&!saisie)||(e.key.toLowerCase()==='k'&&(e.ctrlKey||e.metaKey))){e.preventDefault();ouvrir()}
 if(e.key==='Escape'){const m=menus.find(x=>x.open);if(nav.classList.contains('open')){panneau(false);bm.focus()}else if(m){m.open=false;$('summary',m).focus()}if(side&&side.classList.contains('open')){sommaire(false);bs.focus()}}});

/* avis « utile ? » : un clic par page, compté comme événement GoatCounter (anonyme) */
const zone=$('.haut-page');
if(zone){const page=location.pathname.replace(/^.*M2IPMAgenticAI_Student\//i,'').replace(/^\//,'')||'index.html',cle='m2ipm:avis:'+page;let prev=null;try{prev=localStorage.getItem(cle)}catch(e){}
 const b=document.createElement('div');b.className='avis';b.innerHTML='<span>Page utile ?</span><button type="button" data-v="up">Oui</button><button type="button" data-v="down">Non</button><span role="status"></span>';
 const aff=()=>{$$('button',b).forEach(x=>x.setAttribute('aria-pressed',x.dataset.v===prev))};aff();
 b.addEventListener('click',e=>{const x=e.target.closest('button');if(!x||x.dataset.v===prev)return;prev=x.dataset.v;try{localStorage.setItem(cle,prev)}catch(y){}aff();$('[role=status]',b).textContent=prev==='up'?'Merci.':'Merci. Dites-nous pourquoi en bas de page.';
  try{if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({path:'avis/'+prev+'/'+page,title:(prev==='up'?'👍 ':'👎 ')+document.title,event:true})}catch(y){}});
 zone.appendChild(b)}

/* issues : en affichage « une partie à la fois », ajouter la partie affichée à l'adresse */
$$('a[data-issue]').forEach(a=>a.addEventListener('click',()=>{const s=$('.side a.on');if(!s||!document.body.classList.contains('pas-a-pas'))return;const h=s.getAttribute('href');const u=new URL(a.href),p=u.searchParams.get('page');if(p){u.searchParams.set('page',p.split('#')[0]+decodeURIComponent(h));a.href=u}}));

/* consultation hors ligne des pages (réseau d'abord, copie locale en secours) */
if('serviceWorker'in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))addEventListener('load',()=>navigator.serviceWorker.register(root+'sw.js').catch(()=>{}));
})();
