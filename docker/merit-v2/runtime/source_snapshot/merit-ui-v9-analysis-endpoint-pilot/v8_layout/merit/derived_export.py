"""Explicit public-export schema. Source inputs and arbitrary text never pass through.

This is an application distribution policy, not a legal opinion or a change to
the MIT software licence. Internal calculations may still read source inputs.
"""
from __future__ import annotations
import datetime
import hashlib
import html
import io
import json
import math
import os
from pathlib import Path
import re
import zipfile
from urllib.parse import urlsplit

POLICY = 'merit-derived-only-2026-11-30'
TERMS = 'https://www.metabolomicsworkbench.org/about/termsofuse.php'
SHARING = 'https://www.metabolomicsworkbench.org/data/datasharing.php'
CITATION = 'https://www.metabolomicsworkbench.org/about/howtocite.php'
INDEPENDENCE = 'Academic research software, free to use; not affiliated with or endorsed by Metabolomics Workbench or the NIH NMDR.'
NOTICE = ('MERIT downloads contain derived assessment results, not source measurements or deposited metadata '
          '(apart from study ID/title and separate licence/attribution notices). Source inputs are fetched from '
          'Metabolomics Workbench to calculate results on your device. Obtain original data and publication '
          'details directly from the study record and follow its declared terms. The MIT software licence '
          'does not relicense third-party data or reference databases. A favourable profile is not certification.')
SCORES = frozenset(('sample_support','samples_with_factor','numeric_values','unique_sample_ids','missingness',
    'low_information','redundancy','outliers','units','named_coverage','refmet_mapping','class_separability',
    'class_support','cv_feasible','fair_metabolite_identifier_resolvability','external_cross_references_via_refmet',
    'mass_rt_like_metadata_presence','lc_method_context_presence'))
PROFILE = frozenset(('features','eligible_sample_ids','labelled_sample_ids','features_per_sample','measured_positions',
    'qc_blank_positions','tier1_alignment_rows','malformed_matrix','subjects_with_several_samples','subjects_confirmed'))
TASK = frozenset(('n_classes','smallest','class_support','separability','chance','association_available','associated',
    'tested','adjusted','shared_subjects','subjects_confirmed'))
CUSTOM_PARAMS=frozenset(f'readiness_cut_{m}_{t}' for m in ('missingness','low_information','redundancy','outliers') for t in ('extreme','low'))
PARAMS = frozenset(('cv_folds','structural_sample_support_n','low_information_freq_ratio','low_information_unique_pct',
    'low_information_cv_pct','redundancy_cutoff','qc_rsd_cutoff','outlier_iqr_k','readiness_extreme_pct',
    'readiness_low_pct','sep_k','sep_theta','sep_fdr'))
STATUSES = frozenset(('met','not met','unresolved','no alerts','low alerts','extreme alerts','checks incomplete',
    'not assessed','no_file','valid','empty','invalid','none','low','extreme'))

def number(v):
    return v if isinstance(v,(bool,int,float)) and (not isinstance(v,float) or math.isfinite(v)) else None

def numeric_fields(obj,keys):
    return {k:number(obj[k]) for k in sorted(keys) if k in (obj or {})}

def score_fields(obj):
    return {k:number(v.get('value')) for k,v in (obj or {}).items() if k in SCORES and isinstance(v,dict)}

def record_url(sid):
    if not re.fullmatch(r'ST\d{6}',str(sid)):raise ValueError('Invalid study ID')
    return 'https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID='+sid

def source_notice(sid):
    """Use the fetched study summary when present; never infer a universal licence."""
    result={'study_record':record_url(sid),'license':'Not reported in the available study summary',
            'license_url':None,'terms_url':TERMS,'data_sharing_policy_url':SHARING,'citation_guidance_url':CITATION}
    root=Path(os.environ.get('MERIT_MW_DUMP_ROOT','/home/shayantan/metabolomics/ML-ready/online-tool/source_snapshot/mw-dump-latest-18thSep-2026-version'))
    try:
        value=json.loads((root/sid/'summary.json').read_text())
        rows=value if isinstance(value,list) else list(value.values()) if isinstance(value,dict) and value and all(isinstance(x,dict) for x in value.values()) else [value]
        rs=[x for x in rows if isinstance(x,dict) and str(x.get('study_id','')).upper()==sid]
        choices={(str(r.get('license') or '').strip(),str(r.get('license_url') or '').strip()) for r in rs}
        if len(choices)==1:
            name,url=next(iter(choices));u=urlsplit(url)
            if name and re.fullmatch(r'[A-Za-z0-9 .()/+_-]{1,100}',name):result['license']=name
            if u.scheme=='https' and u.hostname and not u.username and not u.password:result['license_url']=url
    except (OSError,ValueError,TypeError):pass
    result.update(_licence_details(sid,root))
    return result

def _module(name):
    import importlib.util
    spec=importlib.util.spec_from_file_location('merit_public_'+name,Path(__file__).with_name(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def _licence_details(sid,root):
    raw=None;url=None;fetched=False;stamp=None
    try:
        value=json.loads((root/sid/'summary.json').read_text())
        rows=value if isinstance(value,list) else list(value.values()) if isinstance(value,dict) and value and all(isinstance(x,dict) for x in value.values()) else [value]
        choices={(str(r.get('license') or ''),str(r.get('license_url') or '')) for r in rows if isinstance(r,dict) and str(r.get('study_id','')).upper()==sid}
        fetched=True
        if len(choices)==1:raw,url=next(iter(choices))
        stamp=datetime.datetime.fromtimestamp((root/sid/'summary.json').stat().st_mtime,datetime.timezone.utc).isoformat()
        manifest=root.parent/'inputs/fetch_manifest.json'
        if manifest.exists():
            entry=next((x for x in reversed(json.loads(manifest.read_text()).get('requests',[])) if x.get('file')==sid+'/summary.json'),{})
            stamp=entry.get('finished_utc') or stamp
            fetched=entry.get('http_status')==200 and not entry.get('error')
    except (OSError,ValueError,TypeError):pass
    return _module('licence_display').licence_display(raw,url,fetched=fetched,retrieved_utc=stamp)


def public_reference_inputs():
    root=Path(os.environ.get('MERIT_MW_DUMP_ROOT','.')).parent
    p=root/'inputs/reference/reference_policy.json'
    try:value=json.loads(p.read_text())
    except (OSError,ValueError):return []
    allowed={'reference/refmet_all.json':'https://www.metabolomicsworkbench.org/rest/refmet/all/',
        'reference/refmet_all_ids.json':'https://www.metabolomicsworkbench.org/rest/refmet/all_ids',
        'reference/refmet_download.csv':'https://www.metabolomicsworkbench.org/databases/refmet/refmet_download.php'}
    out=[]
    for name,url in allowed.items():
        v=value.get('files',{}).get(name,{})
        if v.get('url')!=url:continue
        out.append({'reference':name.split('/')[-1],'url':url,
            'response_sha256':v.get('sha256') if re.fullmatch('[a-f0-9]{64}',str(v.get('sha256',''))) else None,
            'retrieved_utc':str(v.get('finished_utc') or '')[:40],
            'available':v.get('http_status')==200 and not v.get('error')})
    return out


def _notices(value):
    n=_module('notices');src=value['source_notice']
    return {'notices_version':n.NOTICES_VERSION,'generated_by':'MERIT-ML '+n.SOFTWARE_VERSION,
        'generated_utc':value['created_utc'],
        'content_statement':'Derived MERIT-ML assessment results only. Contains no source measurements, sample or subject identifiers, feature names or deposited metadata apart from study ID and title.',
        'processing_statement':"Source data were downloaded from Metabolomics Workbench to the user's device and processed there. "+n.BROWSER_PRIVACY,
        'source_study':{'study_id':value['study_id'],'study_title':value['study_title'],'study_url':src['study_record'],'retrieved_utc':src.get('licence_retrieved_utc')},
        'source_licence':{'display':src['licence_display'],'raw':src['licence_raw'],'url':src['licence_url'],'summary':src['summary']},
        'cite_source':'Cite the original study (Study ID, Project ID and DOI where available, and associated publications) and Metabolomics Workbench. See '+CITATION,
        'cite_merit':n.MERIT_CITATION_TEXT,
        'software_licence':'MERIT-ML software: MIT License. The MIT License does not apply to study data, RefMet or other third-party reference data.',
        'independence':'Not affiliated with or endorsed by Metabolomics Workbench or the NIH National Metabolomics Data Repository.',
        'warranty':'Provided as is, without warranty of any kind. Not intended for clinical or diagnostic decisions.'}


def _with_notices(value):
    value['notices']=_notices(value)
    value['reference_inputs']=public_reference_inputs()
    return value


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,default=str).encode()).hexdigest()

def safe_reference(value):
    ref=value.get('reference') or {}
    version=str(ref.get('reference_version') or value.get('reference_version') or '')
    return {'reference_version':version if re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',version) else None,
        **numeric_fields(value,('folds','extreme_percentile','low_percentile')),
        'cutoffs_in_force':{tier:numeric_fields((value.get('cutoffs_in_force') or {}).get(tier),('missingness','low_information','redundancy','outliers')) for tier in ('low','extreme')}}

def assessment(sid,params=None,overrides=None,title='',overview=None):
    from merit import pilot_analysis_endpoint as p
    overview=overview if overview is not None else p.export_overview_block(sid,params,overrides) or {}
    matrices=[];analyses=[]
    for i,a in enumerate(overview.get('analyses') or [],1):
        analysis='Analysis '+str(i)
        analyses.append({'analysis':analysis,'label_scores':score_fields(a.get('labels')),'fair_scores':score_fields(a.get('fair'))})
        for endpoint in ('datatable','mwtab','untarg_data'):
            ep=(a.get('endpoints') or {}).get(endpoint)
            if not isinstance(ep,dict):continue
            r=ep.get('readiness') or {};data=r.get('data') or {};task=r.get('task') or {}
            alerts=[]
            for alert in data.get('alerts') or []:
                if alert.get('key') not in ('missingness','low_information','redundancy','outliers'):continue
                alerts.append({'metric':alert['key'],'tier':alert.get('tier') if alert.get('tier') in ('low','extreme') else None,
                               **numeric_fields(alert,('value','cutoff','percentile','custom'))})
            matrices.append({'matrix':'Matrix '+str(len(matrices)+1),'analysis':analysis,'endpoint':endpoint,'availability':ep.get('availability') if ep.get('availability') in ('valid','no_file','empty','invalid') else 'unavailable',
                'scores':score_fields(ep.get('items')),'profile':numeric_fields(ep.get('profile'),PROFILE),
                'analytical_checks_assessed':number(data.get('assessed')),'alerts':alerts,
                'class_count_status':task.get('result') if task.get('result') in STATUSES else None,
                'class_diagnostics':numeric_fields(task,TASK),'summary_counts':numeric_fields(r.get('summary_parts'),('n_extreme','n_low','assessed','checks'))})
    effective={}
    for module in ('sv','li','cr','ov','qr','lb','sp','rd'):
        effective.update(getattr(getattr(p,module),'DEFAULT_PARAMS',{}))
    effective.update(params or {})
    settings={k:number(v) for k,v in effective.items() if k in PARAMS|CUSTOM_PARAMS}
    # Custom controls arrive as form strings. Preserve valid numeric settings,
    # while continuing to reject arbitrary strings in exported numeric fields.
    for k in CUSTOM_PARAMS:
        v=effective.get(k)
        try:n=float(v) if v is not None and str(v).strip() else None
        except (ValueError,TypeError):n=None
        settings[k]=n if n is not None and math.isfinite(n) and 0<=n<=100 else None
    return _with_notices({'schema':'merit.derived_assessment.v1','export_policy':POLICY,'study_id':sid,'study_title':str(title or '')[:2000],
        'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'notice':NOTICE,'independence':INDEPENDENCE,
        'source_notice':source_notice(sid),'settings':settings,'selection_fingerprint':fingerprint({'params':params or {},'edits':overrides or {}}),
        'alert_reference':safe_reference(overview.get('readiness_settings') or {}),'study_metadata_score':(100*number((overview.get('study_metadata') or {}).get('score')) if number((overview.get('study_metadata') or {}).get('score')) is not None else None),'analyses':analyses,'matrices':matrices,
        'scope':'Only MERIT-derived results. Generated analysis/matrix identifiers do not reproduce repository identifiers. Deposited labels, identifiers, metadata and measurements are excluded.'})

def notice_text(value):
    n=_module('notices');src=value['source_notice']
    return n.fill(n.ZIP_NOTICE_TEMPLATE,version=n.SOFTWARE_VERSION,UTC=value['created_utc'],
        ST=value['study_id'],**{'study title':value['study_title'],'licence display':src['licence_display'],
        'licence url':src.get('licence_url') or 'See source study record',
        'plain-language summary':src['summary'],'study_url':src['study_record'],
        'retrieved UTC':src.get('licence_retrieved_utc') or 'not available'})+'\n'


def archive(value):
    value=safe_document(value)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('assessment.json',json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False))
        z.writestr('LICENSE_AND_CITATION.txt',notice_text(value))
    return out.getvalue(),value['study_id']+'_MERIT_derived_assessment.zip'

def _reference_privacy_notice():
    # The export boundary is also imported before the scientific package is on sys.path.
    import importlib.util
    path=Path(__file__).with_name('notices.py')
    spec=importlib.util.spec_from_file_location('merit_public_notices',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.report_reference_notice()

def banner(sid):
    v=source_notice(sid);e=html.escape;n=_module('notices')
    url=v.get('licence_url') or v['study_record']
    return ("<aside id='merit-source-terms' data-notices-version='"+n.NOTICES_VERSION+"' role='note' style='padding:12px;margin:12px 0;border:1px solid #879ba0;border-radius:10px'>"
        '<strong>Source licence and downloads</strong><p>Study licence: '+e(v['licence_display'])+
        " <a target='_blank' rel='noopener noreferrer' href='"+e(url,quote=True)+"'>Source terms</a></p>"
        '<p>'+e(v['summary'])+' Summary only. The licence text governs.</p>'
        +('<p>'+e(v['warning'])+'</p>' if v.get('warning') else '')+
        '<p>MERIT-ML downloads contain only MERIT-ML derived results, the study ID and title, and licence and citation notices. They contain no measurements, sample identifiers or deposited metadata.</p>'
        "<a href='"+e(v['study_record'],quote=True)+"' target='_blank' rel='noopener noreferrer'>Original study and publication</a> · "
        "<a href='"+SHARING+"' target='_blank' rel='noopener noreferrer'>Workbench data sharing policy</a> · "
        "<button type='button' data-merit-cite>Cite this study and MERIT-ML</button></aside>"+n.report_reference_notice())


def matrix_archive(sid,analysis_id,endpoint,params=None,overrides=None):
    # Preserve current calculations; the download carries the assessment, never the matrix.
    return archive(assessment(sid,params,overrides))

def blocked():
    return {'error':'Source-data export is unavailable. Download original inputs directly from Metabolomics Workbench. MERIT exports derived assessment results only.','export_policy':POLICY}

def safe_document(value):
    """Revalidate browser state at the final ZIP boundary, including nested fields."""
    if 'notices' in value:
        expected={'notices_version','generated_by','generated_utc','content_statement','processing_statement','source_study','source_licence','cite_source','cite_merit','software_licence','independence','warranty'}
        if not isinstance(value['notices'],dict) or set(value['notices'])-expected:raise ValueError('Unknown assessment notice field')
        for key,keys in [('source_study',{'study_id','study_title','study_url','retrieved_utc'}),('source_licence',{'display','raw','url','summary'})]:
            part=value['notices'].get(key,{})
            if not isinstance(part,dict) or set(part)-keys:raise ValueError('Unknown assessment notice field')
    sid=str(value.get('study_id',''));record_url(sid)
    out={'schema':'merit.derived_assessment.v1','export_policy':POLICY,'study_id':sid,
         'study_title':str(value.get('study_title') or '')[:2000],'notice':NOTICE,'independence':INDEPENDENCE,
         'source_notice':source_notice(sid),'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'settings':numeric_fields(value.get('settings'),PARAMS|CUSTOM_PARAMS),
         'alert_reference':safe_reference(value.get('alert_reference') or {}),'study_metadata_score':number(value.get('study_metadata_score')),'analyses':[],'matrices':[]}
    if re.fullmatch('[a-f0-9]{64}',str(value.get('selection_fingerprint',''))):out['selection_fingerprint']=value['selection_fingerprint']
    for i,a in enumerate(value.get('analyses') or [],1):
        out['analyses'].append({'analysis':'Analysis '+str(i),
            'label_scores':numeric_fields(a.get('label_scores'),SCORES),'fair_scores':numeric_fields(a.get('fair_scores'),SCORES)})
    for i,m in enumerate(value.get('matrices') or [],1):
        if m.get('endpoint') not in ('datatable','mwtab','untarg_data'):continue
        analysis=str(m.get('analysis') or '')
        if not re.fullmatch(r'Analysis [1-9]\d*',analysis):analysis='Analysis 1'
        alerts=[]
        for a in m.get('alerts') or []:
            if a.get('metric') in ('missingness','low_information','redundancy','outliers'):
                alerts.append({'metric':a['metric'],'tier':a.get('tier') if a.get('tier') in ('low','extreme') else None,
                               **numeric_fields(a,('value','cutoff','percentile','custom'))})
        out['matrices'].append({'matrix':'Matrix '+str(i),'analysis':analysis,'endpoint':m['endpoint'],'availability':m.get('availability') if m.get('availability') in ('valid','no_file','empty','invalid','unavailable') else 'unavailable',
            'scores':numeric_fields(m.get('scores'),SCORES),'profile':numeric_fields(m.get('profile'),PROFILE),
            'analytical_checks_assessed':number(m.get('analytical_checks_assessed')),'alerts':alerts,
            'class_count_status':m.get('class_count_status') if m.get('class_count_status') in STATUSES else None,
            'class_diagnostics':numeric_fields(m.get('class_diagnostics'),TASK),
            'summary_counts':numeric_fields(m.get('summary_counts'),('n_extreme','n_low','assessed','checks'))})
    return _with_notices(out)

def bulk_rows(value,sid):
    d=assessment(sid,overview=value);summaries=[];metrics=[]
    for m in d['matrices']:
        p=m['profile'];t=m['class_diagnostics']
        summaries.append({'study_id':sid,'analysis_id':m['analysis'],'endpoint':m['endpoint'],
            'summary':m['class_count_status'],'smallest_class':t.get('smallest'),'classes':t.get('n_classes'),
            'ml_eligible_sample_ids':p.get('eligible_sample_ids'),'features':p.get('features'),
            'checks_assessed':m['analytical_checks_assessed'],'alerts':len(m['alerts']),
            'class_support':t.get('class_support'),'separability':t.get('separability'),'chance':t.get('chance'),
            'export_policy':POLICY,'source_notice':source_notice(sid)['license'],'source_record':record_url(sid),'source_terms_url':TERMS,'citation_guidance_url':CITATION})
        for metric,v in m['scores'].items():metrics.append({'study_id':sid,'analysis_id':m['analysis'],
            'endpoint':m['endpoint'],'metric':metric,'value':v,'export_policy':POLICY,'source_notice':source_notice(sid)['license'],'source_record':record_url(sid),'source_terms_url':TERMS,'citation_guidance_url':CITATION})
    return {'summary_rows':summaries,'metric_rows':metrics,'settings':d['settings']}

def install_guards(app,native=False):
    """Enforce on routes, independently of whether a download button is visible."""
    from flask import request,jsonify,Response
    @app.before_request
    def derived_only_exports():
        path=request.path
        notice=re.fullmatch(r'/live/(privacy|terms|licences|contact)/?',path)
        if notice and request.method=='GET':return Response(_module('notices').info_page(notice[1]),mimetype='text/html')
        if path.startswith('/api/provenance/') or path=='/bulk/download-data' or path.endswith('/deposition-dates'):
            return jsonify(blocked()),410
        if not native and path.startswith('/download/'):
            sid=str(request.values.get('study_id') or '').upper()
            if not re.fullmatch(r'ST\d{6}',sid):return jsonify(blocked()),400
            from merit import ui
            form=request.form.to_dict();params=ui._coerce_v2_scoring_params(form)
            from merit import readiness_v9 as rd
            for key in rd.CUSTOM_KEYS:params[key]=str(form.get(key) or '').strip()
            params['label_classes']=str(form.get('label_classes') or '')
            params['subjects_confirmed']=str(form.get('subjects_confirmed') or '')
            value=assessment(sid,params,ui._coerce_v2_matrix_overrides(form))
            data,name=archive(value)
            return Response(data,mimetype='application/zip',headers={'Content-Disposition':'attachment; filename="'+name+'"','Cache-Control':'no-store'})
