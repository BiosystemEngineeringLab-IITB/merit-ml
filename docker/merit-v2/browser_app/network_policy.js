// Outbound assessment traffic is limited to public source lookups and app assets.
// Settings, labels, identifiers and calculated results have no upload route.
(function(root){
  'use strict';
  const base=new URL(root.location?.href||'https://merit-ml.in/live/');
  const appDir=new URL('.',base).pathname;
  const source='www.metabolomicsworkbench.org';
  const referenceHost='pub-acf151eb41e04ee795a86a8049d54039.r2.dev';
  const fixedRefs=new Set(['study_reference_manifest.json','reference_policy.json','original_cohort_4121_study_ids.txt','alert_reference_R1.json']);
  function check(input,method='GET',body=null){
    const address=typeof input==='string'?input:(typeof input?.url==='string'?input.url:String(input));
    const u=new URL(address,base),m=String(method).toUpperCase();
    const reject=()=>{throw Error('Blocked unexpected outbound request. Assessment data remain on this device.');};
    if(u.username||u.password||u.hash)return reject();
    if(u.origin===base.origin&&u.pathname.startsWith(appDir)){
      if(m!=='GET'||body||!/[.](?:json|js|zip|whl|svg)$/.test(u.pathname)||[...u.searchParams].some(([k,v])=>k!=='v'||! /^[a-f0-9]{6,64}$/.test(v)))return reject();
      return true;
    }
    // Fixture inputs are admitted only when the application itself is on loopback.
    if(['127.0.0.1','localhost'].includes(base.hostname)&&u.hostname==='127.0.0.1'&&m==='GET'&&!body)return true;
    if(u.protocol!=='https:')return reject();
    if(u.hostname===referenceHost){
      const prefix='/merit-live/reference/20261104/';
      const rel=u.pathname.startsWith(prefix)?u.pathname.slice(prefix.length):'';
      const perStudy=/^(?:panredu_(?:20261004|dump_20261104)\/ST\d{6}\.tsv|design_context_v11_20260601\/st\d{6}\.json)$/;
      if(m!=='GET'||body||u.search||(!fixedRefs.has(rel)&&!perStudy.test(rel)))return reject();
      return true;
    }
    if(u.hostname==='cdn.jsdelivr.net'){
      if(m!=='GET'||body||u.search||!u.pathname.startsWith('/pyodide/v0.29.5/full/'))return reject();
      return true;
    }
    if(u.hostname===source){
      if(m!=='GET'||body)return reject();
      const registry=/^\/rest\/study\/(?:study_id\/(?:ST\d{6}|ST)\/(?:analysis|summary|factors|metabolites|disease|available)|analysis_id\/AN\d{6}\/(?:mwtab\/(?:txt|json)|datatable\/|untarg_data))$/;
      const chemical=/^\/rest\/refmet\/(?:all\/|all_ids)$/;
      if((registry.test(u.pathname)||chemical.test(u.pathname)||u.pathname==='/databases/refmet/refmet_download.php')&&!u.search)return true;
      if(u.pathname==='/data/DRCCMetadata.php'&&u.searchParams.get('Mode')==='Study'&&/^ST\d{6}$/.test(u.searchParams.get('StudyID')||'')&&[...u.searchParams.keys()].every(k=>['Mode','StudyID'].includes(k)))return true;
      const latest={AscDesc:'desc',Mode:'StudySummary',ResultsPerPage:'12',SortBy:'release_date'};
      if(u.pathname==='/data/DRCCStudySummary.php'&&[...u.searchParams].every(([k,v])=>latest[k]===v)&&Object.keys(latest).every(k=>u.searchParams.get(k)===latest[k]))return true;
      return reject();
    }
    if(u.hostname==='redu.gnps2.org'){
      if(m==='GET'&&!body&&!u.search&&u.pathname==='/selection/_dash-dependencies')return true;
      if(m==='POST'&&u.pathname==='/selection/_dash-update-component'&&!u.search&&typeof body==='string'){
        let p;try{p=JSON.parse(body);}catch{return reject();}
        const cols=['ATTRIBUTE_DatasetAccession','filename','MassSpectrometer','IonizationSourceAndPolarity','ChromatographyAndPhase','classification','MS2spectra_count'];
        const expected={output:'download-dataframe-csv.data',outputs:{id:'download-dataframe-csv',property:'data'},inputs:[{id:'download-button',property:'n_clicks',value:1},{id:'USIdownload-button',property:'n_clicks',value:0}],changedPropIds:['download-button.n_clicks']};
        if(Object.keys(p).some(k=>!Object.hasOwn(expected,k)&&k!=='state')||Object.keys(expected).some(k=>JSON.stringify(p[k])!==JSON.stringify(expected[k]))||!Array.isArray(p.state)||p.state.length!==3)return reject();
        const state=Object.fromEntries(p.state.map(x=>[x.property,x]));
        if(p.state.some(x=>x.id!=='data-table'||Object.keys(x).some(k=>!['id','property','value'].includes(k)))||!/^\{ATTRIBUTE_DatasetAccession\} = "ST\d{6}"$/.test(state.filter_query?.value||'')||JSON.stringify(state.sort_by?.value)!=='[]'||JSON.stringify(state.columns?.value)!==JSON.stringify(cols.map(x=>({id:x,name:x}))))return reject();
        return true;
      }
    }
    return reject();
  }
  function checkHeaders(input){
    const allowed={accept:new Set(['*/*','application/json','text/plain','text/csv']),
      'cache-control':new Set(['no-cache','no-store']),
      'content-type':new Set(['application/json','application/json; charset=utf-8'])};
    for(const [k,v] of new Headers(input||{})){
      if(!allowed[k]?.has(v.toLowerCase()))throw Error('Blocked unexpected outbound header. Assessment data remain on this device.');
    }
  }
  root.meritCheckNetwork=check;root.meritCheckHeaders=checkHeaders;
  if(root.fetch){const original=root.fetch.bind(root);root.fetch=(input,options={})=>{
    try{check(input,options.method||input?.method||'GET',options.body||input?.body||null);checkHeaders(options.headers||input?.headers);}
    catch(e){return Promise.reject(e);}
    return original(input,{...options,credentials:'omit',referrerPolicy:'no-referrer'});
  };}
  if(root.XMLHttpRequest){
    const proto=root.XMLHttpRequest.prototype,open=proto.open,send=proto.send,set=proto.setRequestHeader,states=new WeakMap();
    proto.open=function(method,url,...rest){states.set(this,{method,url,headers:{}});return open.call(this,method,url,...rest);};
    proto.setRequestHeader=function(k,v){const s=states.get(this);if(s)s.headers[k]=v;return set.call(this,k,v);};
    proto.send=function(body=null){const s=states.get(this);if(!s)throw Error('Network request was not initialised');check(s.url,s.method,body);checkHeaders(s.headers);this.withCredentials=false;return send.call(this,body);};
  }
  if(root.navigator?.sendBeacon){try{root.navigator.sendBeacon=()=>false;}catch{}}
})(globalThis);
