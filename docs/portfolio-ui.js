(function portfolio(catalog){
 const root=document.documentElement,config=document.currentScript.dataset,section=+config.area;
 const hosts=new Set(['priyatham9.github.io','priyatham-personal-site.vercel.app','priyatham-projects.vercel.app','grounded-chi-five.vercel.app','ehs-osha-analysis.vercel.app','ehs-ai-grounding-eval.vercel.app','ehs-human-factors-ontology.vercel.app','ehs-risk-sem.vercel.app','chemical-safety-gaps.vercel.app']);
 const media=matchMedia('(prefers-color-scheme: dark)'),valid=x=>x==='light'||x==='dark';
 const saved=()=>{try{return localStorage.getItem('pc-theme')}catch{return null}};
 const save=x=>{try{localStorage.setItem('pc-theme',x)}catch{}};
 const url=new URL(location.href),requested=url.searchParams.get('pcTheme');
 if(valid(requested)){save(requested);url.searchParams.delete('pcTheme');try{history.replaceState(history.state,'',url)}catch{}}
 root.dataset.area=section;root.dataset.layout=config.layout;
 function apply(theme){
   root.dataset.theme=theme;
   root.style.colorScheme=theme;
   document.querySelectorAll('.pc-tone').forEach(b=>{b.setAttribute('aria-label',theme==='dark'?'Use light mode':'Use dark mode');b.title=b.getAttribute('aria-label');b.textContent=theme==='dark'?'☀':'☾'});
 }
 const system=()=>media.matches?'dark':'light';
 apply(valid(requested)?requested:valid(saved())?saved():system());
 new MutationObserver(()=>{if(valid(root.dataset.theme))applyTone()}).observe(root,{attributes:true,attributeFilter:['data-theme']});
 function applyTone(){
  const t=root.dataset.theme;
  root.style.colorScheme=t;
  document.querySelectorAll('.pc-tone').forEach(b=>{b.textContent=t==='dark'?'☀':'☾';b.title=t==='dark'?'Use light mode':'Use dark mode';b.setAttribute('aria-label',b.title)});
 }
 media.addEventListener?.('change',()=>{if(!valid(saved()))apply(system())});
 addEventListener('pageshow',()=>{if(valid(saved())&&saved()!==root.dataset.theme)apply(saved())});
 addEventListener('storage',e=>{if(e.key==='pc-theme'&&valid(e.newValue))apply(e.newValue)});
 function themed(href){
  try{
   const dest=new URL(href,location.href);
   if(dest.origin===location.origin||dest.protocol!=='https:'||!hosts.has(dest.hostname)||/\.[a-z0-9]+$/i.test(dest.pathname)&&!dest.pathname.endsWith('.html'))return href;
   dest.searchParams.set('pcTheme',root.dataset.theme);return dest.href;
  }catch{return href}
 }
 window.portfolioLink=themed;
 function follow(e){
  const a=e.target.closest?.('a[href]');if(!a||a.hasAttribute('download'))return;
  const before=a.getAttribute('href'),after=themed(before);
  if(before!==after){a.setAttribute('href',after);setTimeout(()=>{if(a.getAttribute('href')===after)a.setAttribute('href',before)},0)}
 }
 document.addEventListener('click',follow,true);document.addEventListener('auxclick',follow,true);
 document.addEventListener('DOMContentLoaded',()=>{
  const icons='<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="1" y="1" width="6" height="6" rx="1.5"/><rect x="9" y="1" width="6" height="6" rx="1.5"/><rect x="1" y="9" width="6" height="6" rx="1.5"/><rect x="9" y="9" width="6" height="6" rx="1.5"/></svg>';
  const links=catalog.map(([title,href,,color],i)=>`<a href="${href}" style="--pt:${color}" ${i===section?'aria-current="true"':''}>${title}</a>`).join('');
  const resume=config.layout==='resume';
  if(resume){
    const init=()=>{let d=document.querySelector('.cmdk-top');if(d&&!document.querySelector('.pc-quick'))d.insertAdjacentHTML('afterend','<div class="pc-quick">'+links+'</div>')};
    init();document.getElementById('cmdkOpen')?.addEventListener('click',init);
    return;
  }
  const trigger=document.createElement('button');
  trigger.className='pc-browse';trigger.type='button';trigger.setAttribute('aria-haspopup','dialog');trigger.setAttribute('aria-label','Explore portfolio');trigger.title='Explore portfolio';trigger.innerHTML=icons+'<span>Explore</span>';
  const modal=document.createElement('dialog');modal.className='pc-directory';modal.setAttribute('aria-label','Explore portfolio');
  modal.innerHTML=`<div class="pc-dtop"><strong>Explore the portfolio</strong><button aria-label="Close portfolio" type="button">×</button></div><input type="search" placeholder="Find a project, report or topic" aria-label="Search portfolio" autocomplete="off"><div class="pc-directory-grid">${catalog.map(([title,href,description,color,projects],i)=>`<div class="pc-dgroup" style="--pt:${color}"><a class="pc-dmain" href="${href}">${title} <span>${i===section?'Current section':'↗'}</span></a><div class="pc-dhint">${description}</div>${projects.map(([name,path])=>`<a class="pc-deep" href="${/^https:/.test(path)?path:href+path}">${name}</a>`).join('')}</div>`).join('')}</div><div class="pc-empty" hidden>No matches. Try “sales”, “AI” or “plant”.</div>`;
  document.body.append(modal);
  const input=modal.querySelector('input');
  function filter(){
   let n=0;const q=input.value.trim().toLowerCase();
   modal.querySelectorAll('.pc-dgroup').forEach(group=>{
    const all=group.querySelector('.pc-dmain').textContent.toLowerCase().includes(q);
    let match=all;
    group.querySelectorAll('.pc-deep').forEach(a=>{a.hidden=!all&&!a.textContent.toLowerCase().includes(q);if(!a.hidden)match=true});
    group.hidden=!match;if(match)n++;
   });modal.querySelector('.pc-empty').hidden=n>0;
  }
  input.oninput=filter;
  input.onkeydown=e=>{if(e.key==='Enter'){const list=modal.querySelectorAll('.pc-dgroup:not([hidden]) .pc-deep:not([hidden])');if(list.length===1)list[0].click()}};
  trigger.onclick=()=>{input.value='';filter();modal.showModal();modal.scrollTop=0;modal.querySelector('button').focus({preventScroll:true})};
  modal.querySelector('button').onclick=()=>modal.close();
  modal.addEventListener('click',e=>{if(e.target.closest('a')||e.target===modal&&!(e.clientX>=modal.getBoundingClientRect().left&&e.clientX<=modal.getBoundingClientRect().right&&e.clientY>=modal.getBoundingClientRect().top&&e.clientY<=modal.getBoundingClientRect().bottom))modal.close()});
  const rs=document.querySelector('.rs-row'),top=document.querySelector('.topbar-inner'),toggle=document.querySelector('#themeToggle');
  if(rs){rs.insertBefore(trigger,rs.querySelector('.rs-sep')||rs.querySelector('#rs-find')||null)}
  else if(top&&toggle){toggle.before(trigger)}
  else{
   let bar=document.createElement('div');bar.className='pc-strip';
   bar.innerHTML=`<a href="${catalog[section][1]}" style="--pt:${catalog[section][3]}">${catalog[section][0]}</a><button class="pc-tone" type="button"></button>`;
   bar.querySelector('button').before(trigger);
   const first=document.querySelector('body > .skip,body > .skip-link');
   if(first)first.after(bar);else document.body.prepend(bar);
   bar.querySelector('.pc-tone').onclick=()=>{const t=root.dataset.theme==='dark'?'light':'dark';save(t);apply(t);document.dispatchEvent(new CustomEvent('rs-themechange',{detail:{theme:t}}))};
  }
  applyTone();
  let foot=document.querySelector('.pc-route');
  if(!foot){foot=document.createElement('nav');foot.className='pc-route';foot.setAttribute('aria-label','Portfolio destinations');document.body.append(foot)}
  foot.innerHTML=links;
 });
})([["Résumé","https://priyatham9.github.io/","Career, skills and credentials","#0d865e",[["Selected work","#work"],["Technology stack","#architecture"],["Experience","#experience"],["Contact","#contact"]]],["Case studies","https://priyatham-personal-site.vercel.app/work/","How I designed and delivered six projects","#356ddd",[["Global Gensuite rollout","gensuite-refresh.html"],["Micro Market Model","micro-market-model.html"],["EHS Insight Hub","insight-hub.html"],["Enterprise AI agents","agent-layer.html"],["Plant Blueprint · simulation","plant-blueprint.html"],["OSHA review workflow","safety-ontology.html"]]],["Research","https://grounded-chi-five.vercel.app/","Investigations, data and working papers","#8492a9",[["Compare the findings","investigations.html"],["OSHA injury rates","https://ehs-osha-analysis.vercel.app/"],["AI retrieval audit","https://ehs-ai-grounding-eval.vercel.app/"],["Human factors","https://ehs-human-factors-ontology.vercel.app/"],["Statistical models","https://ehs-risk-sem.vercel.app/"],["Chemical plant safety","https://chemical-safety-gaps.vercel.app/"],["Working papers","#papers"]]],["Analytics","https://priyatham-projects.vercel.app/","Interactive tools, reports and labs","#9464ed",[["Benchmarks","ehs-benchmarks/"],["Chemical peers","ehs-chemical-peers/"],["Cost and payback","ehs-capitals-calculator/"],["All reports","#reports"],["Analytical labs","https://priyatham9.github.io/labs/"],["Sales pipeline","https://priyatham-personal-site.vercel.app/reports/d365-data-strategy/"],["Supply chain simulator","https://priyatham-personal-site.vercel.app/reports/value-chain-twin/"],["Safety metrics","https://priyatham-personal-site.vercel.app/reports/ehs-metrics-command/"],["Verifiable AI answers","https://priyatham-personal-site.vercel.app/reports/verifiable-answers/"],["Research findings","https://priyatham-personal-site.vercel.app/reports/findings-digest/"],["Accident trends","https://priyatham-personal-site.vercel.app/reports/rmp-accident-insights/"],["Linked data workflows","https://priyatham-personal-site.vercel.app/foundry-style/"]]]]);