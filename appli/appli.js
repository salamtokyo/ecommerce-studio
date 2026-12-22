'use strict';
const DEPOT='salamtokyo/ecommerce-studio',API='https://api.github.com/repos/'+DEPOT;
const $=i=>document.getElementById(i),el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
const lit=(k,d)=>{try{return JSON.parse(localStorage.getItem('raplapla.'+k))??d}catch{return d}},garde=(k,v)=>{try{localStorage.setItem('raplapla.'+k,JSON.stringify(v))}catch{}};
let jeton=lit('jeton',''),courses=lit('courses',[]),videos=[],R={format:'vertical',duree:30,lieu:'auto',ton:'cash',vedette:'auto',...lit('reglages',{})};
const IDEES=["Raplapla trouve un poil inconnu sur le nouvel oreiller","Le Plug fait une promo Black Friday dans son parking","Kenzo dit que c'est fini, Raplapla sort les dossiers en live","La police perquisitionne une chambre et saisit un oreiller","Raplapla veut une pension alimentaire pour six ans de bave","Kenzo répète sa rupture devant le miroir, Raplapla corrige"];
const NOMS={auto:'Au choix',chambre:'Chambre',parking:'Parking',neuf:'Invente un décor',raplapla:'Raplapla',kenzo:'Kenzo',plug:'Le Plug',policier:'Le policier',nuqea:'Nuqéa'},nomme=k=>NOMS[k]||k[0].toUpperCase()+k.slice(1);
/* --- Raplapla commente --- */
function dit(h,t){$('tete').innerHTML=HUMEURS[h];$('bulle').textContent=t;const c=$('tete').classList;c.remove('tape');void $('tete').getBoundingClientRect();c.add('tape')}
const AVIS={format:{vertical:['repos',"Vertical. Comme toi quand tu devrais être couché."],carre:['blase',"Carré. T'as quel âge, 2014 ?"],horizontal:['fier',"Horizontal. Enfin quelqu'un qui me comprend."]},duree:{15:['choc',"15 secondes ?! J'ai six ans de dossiers !"],30:['repos',"30 secondes. Le temps de ruiner une réputation."],45:['fier',"45 secondes. Là on peut humilier proprement."],60:['fier',"Une minute rien qu'à moi. Pleure pas après."]},ton:{piquant:['blase',"Sans gros mots. Ta mère regarde ou quoi ?"],cash:['fier',"Cash. Ça me va."],trash:['rage',"SANS FILTRE. Retenez-moi, bande de [BIP] !"]},lieu:{auto:['repos',"Je choisis où. Comme d'habitude."],chambre:['rage',"Ma chambre. C'est MOI qui habite ici."],parking:['blase',"Le parking. J'y suis mal garé."],neuf:['choc',"Un décor inventé ? Ça va être un carnage."]},vedette:{raplapla:['fier',"Évidemment que c'est moi."],nuqea:['rage',"LUI ?! La vedette ?! Tu me dégoûtes !"]}};
/* --- réglages --- */
function peint(){document.querySelectorAll('fieldset[data-r]').forEach(f=>f.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(R[f.dataset.r])===b.dataset.v)));$('libre').hidden=R.lieu!=='neuf';$('estime').textContent=R.lieu==='neuf'?'Compte 45 minutes à 1 h 30':`Prête dans ${({15:'10 à 15',30:'15 à 20',45:'20 à 30',60:'25 à 40'})[R.duree]} minutes environ`}
function puces(id,l){$(id).replaceChildren(...l.map(k=>{const b=el('button',{type:'button',textContent:nomme(k)});b.dataset.v=k;return b}));peint()}
document.addEventListener('click',e=>{const b=e.target.closest('fieldset[data-r] button');if(!b)return;const r=b.closest('fieldset').dataset.r;R[r]=r==='duree'?+b.dataset.v:b.dataset.v;garde('reglages',R);peint();const a=AVIS[r]?.[b.dataset.v];a?dit(...a):dit('blase',nomme(b.dataset.v)+". Si tu veux.")});
puces('lieux',['auto','chambre','parking','neuf']);puces('vedettes',['auto','raplapla','kenzo','plug','policier','nuqea']);
$('idees').append(...IDEES.map(t=>el('button',{type:'button',textContent:t,onclick(){$('idee').value=t;garde('idee',t);dit('fier',"Celle-là, je la valide.")}})));
$('idee').value=lit('idee','');$('idee').addEventListener('input',e=>garde('idee',e.target.value));
$('soustitres').checked=lit('st',true);$('propre').checked=lit('propre',false);$('soustitres').onchange=e=>garde('st',e.target.checked);$('propre').onchange=e=>{garde('propre',e.target.checked);if(e.target.checked)dit('blase',"Une pub. On m'a vendu.")};
/* décors et personnages ajoutés au studio plus tard */
fetch('studio/controle.py',{cache:'no-cache'}).then(r=>r.ok?r.text():'').then(t=>{const l=t.match(/LIEUX = \[([^\]]*)\]/);if(l){const x=[...l[1].matchAll(/'([a-z]+)'/g)].map(m=>m[1]).filter(k=>!['chambre','parking'].includes(k));puces('lieux',['auto','chambre','parking',...x,'neuf'])}}).catch(()=>{});
/* --- GitHub --- */
async function gh(ch,o={}){const r=await fetch(API+ch,{...o,cache:'no-store',headers:{Accept:'application/vnd.github+json',...(jeton?{Authorization:'Bearer '+jeton}:{})}});if(!r.ok){const e=new Error('GitHub '+r.status);e.code=r.status;throw e}return r.status===204?null:r.text().then(t=>t?JSON.parse(t):null)}
const lance=(f,inputs)=>gh(`/actions/workflows/${f}/dispatches`,{method:'POST',body:JSON.stringify({ref:'main',inputs})});
let mt;const toast=t=>{$('toast').textContent=t;$('toast').classList.add('on');clearTimeout(mt);mt=setTimeout(()=>$('toast').classList.remove('on'),3500)};
const faitId=t=>{const m=t.normalize('NFD').replace(/[^\x00-\x7f]/g,'').toLowerCase().match(/[a-z]{5,}/g)||[];return ((m.find(x=>!['raplapla','kenzo','oreiller','nouvel'].includes(x))||m[0]||'video').slice(0,11))+Date.now().toString(36).slice(-6)};
$('lancer').onclick=async()=>{
 const idee=$('idee').value.trim();if(idee.length<8){dit('rage',"Et l'idée ? Je lis pas dans tes pensées, j'y dors dessus.");$('idee').focus();return}
 const decor=$('decor').value.trim();if(R.lieu==='neuf'&&decor.length<4){dit('blase',"Décris le décor, sinon je mets tes toilettes.");$('decor').focus();return}
 if(!jeton){ouvreCle();return}
 $('lancer').disabled=true;const id=faitId(idee),st=$('soustitres').checked,version=$('propre').checked?'propre':'bipee';
 try{
  if(R.lieu==='neuf')await lance('4-mission-libre.yml',{nom:id,action:'Lancer',mission:`Crée un épisode complet. Idée : ${idee}. Construis un nouveau décor 3D, très reconnaissable et vivant : ${decor}. Dans le fichier de l'épisode, mets "duree": ${R.duree}, "format": "${R.format}", "ton": "${R.ton}", "soustitres": ${st} et respecte les longueurs de DUREES dans studio/controle.py. Format ${R.format} : vérifie les cadrages dans ce format. Raplapla, le vieil oreiller, garde son apparence.${R.vedette!=='auto'?' Vedette : '+nomme(R.vedette)+'.':''} L'oreiller neuf Nuqéa apparaît et reste désirable : on peut se moquer de tout sauf de sa qualité.`});
  else await lance('0-appli.yml',{id,idee,reglages:JSON.stringify({format:R.format,duree:R.duree,lieu:R.lieu,ton:R.ton,vedette:R.vedette,soustitres:st,version})});
  courses.unshift({id,idee,t:Date.now(),neuf:R.lieu==='neuf'});garde('courses',courses);$('idee').value='';garde('idee','');dit('rage',"C'est parti. Va dormir, pour une fois.");affiche();scrollTo({top:0,behavior:'smooth'});setTimeout(suit,6000);
 }catch(e){if(e.code===401||e.code===403||e.code===404){ouvreCle("GitHub refuse cette clé. Vérifie qu'elle vise ecommerce-studio avec Actions en lecture et écriture.")}else{dit('choc',"Ça a planté. C'est pas moi.");toast(e.code===422?"GitHub a refusé la demande. Mets l'appli à jour en la rouvrant.":'Pas de réponse de GitHub. Vérifie ta connexion et relance.')}}
 $('lancer').disabled=false};
/* --- suivi --- */
const ET=['Script','Voix','Images','Montage','Envoi'],EN=['Décor et script','Voix','Images','Montage','Envoi'];
function avance(c,jobs){const j=n=>jobs.find(x=>x.name.toLowerCase()===n),s=j(c.neuf?'coder':'script'),v=j(c.neuf?'filmer':'vidéo'),r=j(c.neuf?'ranger':'rangement');if(r&&r.status!=='queued'&&v?.conclusion==='success')return 4;if(v&&v.status==='in_progress'){const a=(v.steps||[]).find(x=>x.status==='in_progress')?.name;return Math.max(1,ET.indexOf(a))}if(v?.conclusion==='success')return 4;if(s?.conclusion==='success')return 1;return 0}
async function suit(){
 if(!courses.length||document.hidden)return;
 let l;try{l=(await gh('/actions/runs?per_page=40&event=workflow_dispatch')).workflow_runs}catch{return}
 for(const c of [...courses]){const r=l.find(x=>x.display_title===(c.neuf?'mission:':'appli:')+c.id);if(!r)continue;c.run=r.id;
  if(r.status==='completed'){if(r.conclusion==='success'){await charge();if(videos.some(v=>v.id===c.id||v.id===c.id+'-propre')){courses=courses.filter(x=>x!==c);dit('fier',"Ta vidéo est prête. Je suis magnifique dedans.");toast('Vidéo prête dans « Mes vidéos »');continue}c.e=4;c.fin=1}else c.rate=r.conclusion==='cancelled'?'Annulée.':(c.e||0)===0?"L'IA n'a pas réussi le script. Relance, ou formule l'idée autrement.":'Le studio a planté. Relance la vidéo.'}
  else{try{c.e=avance(c,(await gh(`/actions/runs/${r.id}/jobs`)).jobs)}catch{}}}
 garde('courses',courses);affiche()}
function affiche(){$('encours').replaceChildren(...courses.map(c=>{const d=el('div',{className:'course'+(c.rate?' rate':'')},el('h3',{textContent:c.idee}));if(!c.rate){d.append(el('div',{className:'etapes'},...(c.neuf?EN:ET).map((t,i)=>el('span',{textContent:t,className:i<(c.e||0)?'fait':i===(c.e||0)?'actif':''}))));d.append(el('p',{textContent:c.fin?"Dernière minute : la vidéo arrive dans l'appli.":`Lancée il y a ${Math.max(0,Math.round((Date.now()-c.t)/6e4))} min. Tu peux fermer l'appli, ça continue.`}))}else d.append(el('p',{textContent:c.rate}));
  if(c.rate){d.append(el('button',{type:'button',textContent:"Reprendre l'idée",onclick(){$('idee').value=c.idee;garde('idee',c.idee);oublie(c)}}),el('button',{type:'button',textContent:'Retirer',onclick(){oublie(c)}}))}
  else if(c.run&&!c.fin)d.append(el('button',{type:'button',textContent:'Annuler',async onclick(){if(!confirm('Arrêter cette vidéo ?'))return;try{await gh(`/actions/runs/${c.run}/cancel`,{method:'POST'});oublie(c)}catch{toast("Impossible d'annuler pour l'instant.")}}}));return d}))}
const oublie=c=>{courses=courses.filter(x=>x!==c);garde('courses',courses);affiche()};
/* --- vidéos --- */
async function charge(){try{const r=await fetch('out/index.json?'+Date.now(),{cache:'no-store'});if(r.ok)videos=await r.json()}catch{}
 $('nb').textContent=videos.length||'';$('liste').replaceChildren(...(videos.length?videos.map(v=>{const b=el('button',{type:'button',className:'v',onclick:()=>ouvre(v)},el('span',{className:'im'},el('img',{src:`out/${v.id}.jpg?${v.date}`,alt:'',loading:'lazy'}),el('em',{textContent:v.duree+' s'}),...(v.essai?[el('em',{className:'badge',textContent:'Décor à valider'})]:v.propre?[el('em',{className:'badge',textContent:'Pour la pub'})]:[])),el('b',{textContent:v.titre}));b.dataset.f=v.format;return b}):[el('p',{className:'vide',textContent:"Rien ici. Écris une idée dans « Créer » et lance ta première vidéo."})]))}
function ouvre(v){const src=`out/${v.id}.mp4?${v.date}`,vid=el('video',{src,poster:`out/${v.id}.jpg?${v.date}`,controls:true,preload:'metadata'});vid.setAttribute('playsinline','');
 const leg=(v.legende+' '+(v.hashtags||[]).join(' ')).trim(),a=el('div',{className:'actions'}),p=el('button',{type:'button',className:'fort',textContent:'Partager ou enregistrer'});let f=null;
 p.onclick=async()=>{if(!f){p.disabled=true;p.textContent='Préparation…';try{const b=await(await fetch(src)).blob();f=new File([b],v.id+'.mp4',{type:'video/mp4'})}catch{toast('Téléchargement impossible. Vérifie ta connexion.')}p.disabled=false;p.textContent=f?'Vidéo prête : appuie pour partager':'Partager ou enregistrer';if(!f)return;if(!navigator.canShare?.({files:[f]}))return telecharge(f);if(!navigator.userActivation?.isActive)return}
  if(!navigator.canShare?.({files:[f]}))return telecharge(f);try{await navigator.share({files:[f]})}catch{}};
 a.append(p,el('button',{type:'button',textContent:'Copier la légende',async onclick(){try{await navigator.clipboard.writeText(leg);toast('Légende copiée')}catch{toast('Copie impossible sur ce navigateur')}}}),el('button',{type:'button',textContent:"Refaire l'idée",onclick(){$('idee').value=v.idee||v.titre;garde('idee',$('idee').value);$('fiche').close();onglet('creer');dit('blase',"Encore ? T'as rien d'autre ?")}}));
 if(v.essai)a.append(el('button',{type:'button',className:'fort',textContent:'Garder ce décor dans le studio',async onclick(){if(!jeton)return ouvreCle();if(!confirm("Ajouter ce décor et ses personnages au studio ? Le code écrit par l'IA rejoindra ton dépôt."))return;try{await lance('4-mission-libre.yml',{nom:v.id,action:'Accepter',mission:''});toast('Demande envoyée. Le décor arrive dans une minute.')}catch{toast("GitHub n'a pas accepté la demande.")}}}));
 $('contenu').replaceChildren(el('h2',{textContent:v.titre}),vid,a,el('p',{textContent:leg}),el('ul',{className:'script'},...v.script.map(([q,t])=>el('li',{},el('b',{textContent:nomme(q)+' '}),t))));$('fiche').showModal()}
function telecharge(f){const u=URL.createObjectURL(f);el('a',{href:u,download:f.name}).click();setTimeout(()=>URL.revokeObjectURL(u),6e4)}
/* --- clé --- */
$('creecle').href='https://github.com/settings/personal-access-tokens/new?name=Raplapla+Studio&description=Lance+mes+videos&target_name=salamtokyo&expires_in=366&actions=write';
function ouvreCle(m=''){$('errcle').textContent=m;$('oublier').hidden=!jeton;if(!$('cle').open)$('cle').showModal()}
$('garder').onclick=async()=>{const j=$('jeton').value.trim();if(!/^(github_pat_|ghp_)\w{20,}$/.test(j)){$('errcle').textContent='Ça ne ressemble pas à une clé GitHub. Elle commence par github_pat_.';return}const av=jeton;jeton=j;try{await gh('/actions/workflows');garde('jeton',j);$('jeton').value='';$('cle').close();dit('fier',"Relié. Maintenant, appuie sur Lancer.");toast('Appli reliée à GitHub')}catch(e){jeton=av;$('errcle').textContent=e.code?'GitHub refuse cette clé. Vérifie que tu as tout copié.':'Pas de connexion. Réessaie.'}};
$('oublier').onclick=()=>{jeton='';try{localStorage.removeItem('raplapla.jeton')}catch{}$('cle').close();toast('Clé retirée')};
/* --- navigation --- */
function onglet(n){for(const k of['creer','videos']){$(k).hidden=k!==n;$('t-'+k).setAttribute('aria-selected',k===n)}if(n==='videos')charge()}
$('t-creer').onclick=()=>onglet('creer');$('t-videos').onclick=()=>onglet('videos');
document.querySelectorAll('dialog').forEach(d=>{d.addEventListener('click',e=>{if(e.target===d||e.target.closest('.fermer'))d.close()});d.addEventListener('close',()=>d.querySelector('video')?.pause())});
$('tete').onclick=()=>{const l=[['rage',"Me touche pas, j'ai pas été lavé depuis 2020."],['dodo',"Zzz… j'économise mes insultes."],['choc',"Hé ! Et le consentement ?"],['fier',"Oui, c'est moi la star."]];dit(...l[Math.floor(Math.random()*l.length)])};
$('tete').addEventListener('dblclick',()=>ouvreCle());
$('tete').innerHTML=HUMEURS.repos;peint();affiche();charge();suit();setInterval(suit,jeton?20000:75000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){suit();affiche()}});
