// Acceptance stays on this device; no acknowledgement is uploaded.
(function(){
 const VERSION='2026-12-02-1',KEY='merit-terms-acceptance',RELEASE='v2-live-20261202-r22';let resolve,accepted=false;
 window.__meritConsent=new Promise(r=>resolve=r);
 try{const saved=JSON.parse(localStorage.getItem(KEY)||'null');accepted=saved?.terms_version===VERSION;}catch{}
 if(accepted){resolve();return;}
 // Defence in depth: no repository/context request before acceptance.
 const original=window.fetch.bind(window);window.fetch=async function(input,options){const u=new URL(typeof input==='string'?input:input.url||String(input),location.href);if(u.hostname.endsWith('metabolomicsworkbench.org')||u.hostname==='redu.gnps2.org')await window.__meritConsent;return original(input,options);};
 document.addEventListener('submit',e=>{if(!accepted&&e.target.id==='start')e.preventDefault();},true);
 function show(){
  const go=document.getElementById('go');if(go)go.disabled=true;
  const list=document.getElementById('latest-list');if(list)list.textContent='Accept the terms to load recent studies.';
  const d=document.createElement('dialog');d.id='merit-terms-dialog';d.setAttribute('aria-labelledby','merit-terms-title');d.style.cssText='max-width:620px;width:calc(100% - 40px);padding:25px;border:1px solid var(--line,#8a999f);border-radius:14px;background:var(--surface,#fff);color:var(--ink,#132327);line-height:1.6;max-height:85vh;overflow:auto';
  d.innerHTML='<h2 id="merit-terms-title">Before using MERIT-ML</h2><p><strong>Academic research software, free to use.</strong></p><p>By using MERIT-ML for any purpose, you agree to its <a href="/live/terms/" target="_blank" rel="noopener noreferrer">terms of use</a> and applicable licensing conditions. Please confirm your agreement before continuing.</p><p>The software is provided under the <a href="https://github.com/BiosystemEngineeringLab-IITB/merit-ml/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT License</a>, as is and without warranty. It is not for clinical or diagnostic use.</p><p><strong>Study data keep their own licences.</strong> Follow each study’s declared licence and the <a href="https://www.metabolomicsworkbench.org/about/termsofuse.php" target="_blank" rel="noopener noreferrer">Workbench terms</a>; cite the study and repository. Accepting this notice grants no additional rights to source data.</p><p>Study data travel directly from Workbench to your device. MERIT hosting does not receive native study matrices or sample tables. The study ID and normal connection information can be visible to hosting providers. See <a href="/live/privacy/" target="_blank" rel="noopener noreferrer">Privacy</a>.</p><label style="display:block;margin:16px 0"><input id="merit-terms-checkbox" type="checkbox"> I agree to the terms and will follow the applicable software and study-data licences.</label><button type="button" id="merit-terms-accept" disabled>Accept and continue</button> <button type="button" id="merit-terms-decline">Decline</button><p style="font-size:12px">Acceptance is remembered in this browser until the terms change or you clear site data. It is not uploaded to MERIT hosting.</p>';
  const c=d.querySelector('input'),a=d.querySelector('#merit-terms-accept');c.onchange=()=>a.disabled=!c.checked;
  a.onclick=()=>{if(!c.checked)return;try{localStorage.setItem(KEY,JSON.stringify({terms_version:VERSION,software_release:RELEASE,accepted_utc:new Date().toISOString()}));}catch{}accepted=true;d.close();d.remove();resolve();};
  d.querySelector('#merit-terms-decline').onclick=()=>{d.close();d.remove();const box=document.createElement('p');box.id='merit-terms-required';box.textContent='Acceptance is required to use the assessment tool. ';const b=document.createElement('button');b.textContent='Review terms';b.onclick=()=>{box.remove();show();};box.append(b);(document.querySelector('main')||document.body).prepend(box);};
  d.addEventListener('cancel',e=>e.preventDefault());document.body.append(d);d.showModal();
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',show,{once:true});else show();
})();
