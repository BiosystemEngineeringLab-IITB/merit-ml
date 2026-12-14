"""Shared user-facing reference and privacy disclosures."""
from __future__ import annotations
import html
import json
import os
from pathlib import Path

NOTICES_VERSION = '2026-12-02'
SUPPORT_EMAIL = 'banerjeeshayantan@iitb.ac.in'
BROWSER_PRIVACY = (
    'The study ID is the only study-specific information visible to MERIT-ML hosting providers in application/reference requests. '
    'MERIT-ML hosting does not receive, store or distribute native Metabolomics Workbench study matrices or sample metadata. '
    'Study inputs travel directly from Workbench to your device; measurements, sample and subject identifiers, class labels, '
    'edits and assessment results are processed locally and are not uploaded to MERIT-ML hosting. '
    'Downloads offered by MERIT-ML contain derived assessments, not native Workbench data. '
    'Hosting providers also receive ordinary connection information, including your IP address and browser details.'
)
LIVE_REFMET = (
    'For each new online assessment, RefMet is fetched directly from Metabolomics Workbench to your device. '
    'That reference copy is reused while you adjust settings in the assessment. No RefMet database is '
    'bundled with the current application or fetched from MERIT-ML hosting. Temporary local files support '
    'calculation and checkpoint recovery. RefMet-dependent annotation and identifier results can change '
    'when RefMet is updated; the analytical alerts and class-count requirement do not depend on RefMet.'
)
SAVED_REFMET = (
    'This report retains the reference version used when it was calculated. New online assessments '
    'retrieve current RefMet directly from Metabolomics Workbench. Reference-dependent annotation and '
    'identifier results can therefore differ from a previously calculated report.'
)
PANREDU = (
    'Pan-ReDU-derived acquisition evidence is a separate third-party reference input, not a MERIT-hosted '
    'study measurement matrix. Pan-ReDU and the originating repositories are credited, and their '
    'applicable terms remain in force. This evidence does not enter analytical alerts or class-count support.'
)
PANREDU_URL = 'https://redu.gnps2.org/'
PANREDU_CITATION_URL = 'https://doi.org/10.1038/s41467-025-60067-y'


def reference_text():
    root = Path(os.environ.get('MERIT_MW_DUMP_ROOT', '.'))
    p = root.parent / 'inputs/reference/reference_policy.json'
    try:
        policy=json.loads(p.read_text())
        if policy.get('policy')!='live_refmet':return SAVED_REFMET
        stamps=[str(r.get('finished_utc') or '') for r in policy.get('files',{}).values() if r.get('finished_utc')]
        return LIVE_REFMET+(' Retrieved: '+min(stamps)+' to '+max(stamps)+'.' if stamps else ' Current RefMet could not be retrieved completely; affected results are not assessed.')
    except (OSError, ValueError):
        return SAVED_REFMET


def report_reference_notice():
    return ("<details id='merit-reference-privacy' data-notices-version='"+NOTICES_VERSION+
            "' style='margin:12px 0;font-size:.82rem;line-height:1.5'><style>.merit-privacy-summary{cursor:pointer;padding:12px;border:1px solid;border-radius:8px;font-weight:600}.merit-privacy-summary:hover{outline:2px solid #398c8c}</style><summary class=merit-privacy-summary>Privacy and reference inputs — how your study data stay local (click to expand)</summary>"
            '<p>'+html.escape(BROWSER_PRIVACY)+'</p><p>'+html.escape(reference_text())+'</p><p>'+html.escape(PANREDU)+
            " <a href='"+PANREDU_URL+"' target='_blank' rel='noopener noreferrer'>Pan-ReDU</a> · "
            "<a href='"+PANREDU_CITATION_URL+"' target='_blank' rel='noopener noreferrer'>Pan-ReDU publication</a></p></details>")

MERIT_CITATION_TEXT = 'Banerjee, S.; Wangikar, P. P. MERIT-ML: A Machine-Learning-Readiness Framework for Tabular Public Metabolomics Data. ChemRxiv 2026. https://doi.org/10.26434/chemrxiv.15004429/v2'
MERIT_CITATION_DOI = '10.26434/chemrxiv.15004429/v2'
MERIT_CITATION_URL = 'https://doi.org/10.26434/chemrxiv.15004429/v2'
SOFTWARE_LICENCE_NAME = 'MIT License'
SOFTWARE_LICENCE_URL = 'https://github.com/BiosystemEngineeringLab-IITB/merit-ml/blob/main/LICENSE'
COPYRIGHT_LINE = 'Copyright (c) 2026 Biosystem Engineering Lab, IIT Bombay'
WORKBENCH_TERMS_URL = 'https://www.metabolomicsworkbench.org/about/termsofuse.php'
WORKBENCH_SHARING_URL = 'https://www.metabolomicsworkbench.org/data/datasharing.php'
WORKBENCH_CITE_URL = 'https://www.metabolomicsworkbench.org/about/howtocite.php'
ISSUES_URL = 'https://github.com/BiosystemEngineeringLab-IITB/merit-ml/issues'
SOFTWARE_VERSION = 'v2-live-20261205-r24'
CLEAR_CONFIRM = 'Delete all study data and saved assessment checkpoints stored by MERIT-ML in this browser? Downloaded JSON or ZIP files on your computer are not affected.\n[Cancel] [Delete]'
SUBTITLE = 'Evaluating machine-learning readiness of public tabular metabolomics data from Metabolomics Workbench. Academic research software, free to use.'
SEARCH_HELP = 'Enter a public study accession such as ST000001. Only public, released studies can be assessed.'
LATEST_NOTE = 'Recently released studies, listed directly from Metabolomics Workbench. This list is not a ranking or assessment.'
ACKNOWLEDGEMENT = "Before you start\n\nMERIT-ML is academic research software, free to use. It is not affiliated with or endorsed by Metabolomics Workbench or the NIH National Metabolomics Data Repository.\n\n- Study data are downloaded from Metabolomics Workbench to your computer and processed there. They are not sent to MERIT-ML servers.\n- Each study remains under the licence declared by Metabolomics Workbench. Follow that licence and cite the original study, its publication and Metabolomics Workbench when you use the data.\n- An assessment describes properties of deposited files. It does not judge the scientific validity of the study, and a favourable result is not a certification.\n- MERIT-ML is provided as is, without warranty, for research use. It is not intended for clinical or diagnostic decisions.\n\n[ ] I have read this and will follow each study's licence.\n\n[Continue]   Disclaimer and terms · Privacy"
SCOPE_STATEMENT = "MERIT-ML is an independent, source-aware assessment of whether public tabular metabolomics data can support a supervised classification task. This report is derived from publicly available Metabolomics Workbench records. It does not judge the scientific validity or biological importance of the original study. Analytical alerts compare this matrix with other deposited matrices and are not a verdict on the study's quality. A favourable profile is not a certification and does not predict model performance. Verify the current source record on Metabolomics Workbench, and cite the original Project ID, Project DOI where available, Study ID, associated publication(s), Metabolomics Workbench, and MERIT-ML."
QC_INTRO = 'These checks compare this matrix with the fixed R1 reference of deposited matrices. An alert means the value is unusual among deposited matrices and worth reviewing. It is not a judgement of the study, its authors or its laboratory.'
REPORT_FOOTER_TEMPLATE = 'Generated by MERIT-ML {version} on {UTC timestamp} from Metabolomics Workbench records retrieved at {retrieval timestamp}. The source record can change after retrieval. Software: MIT License. Study data: licence shown above. Not affiliated with or endorsed by Metabolomics Workbench or the NIH NMDR. Provided as is, without warranty. Not for clinical or diagnostic use.'
DOWNLOAD_HELP = 'Derived results only. No measurements or sample identifiers.'
DOWNLOAD_CONFIRM = "This file contains MERIT-ML's derived assessment results for {ST}, the study ID and title, the settings used, and licence and citation notices. It does not contain measurements, sample or subject identifiers, feature names or deposited metadata. If you share it, keep the notices with it and cite the original study and MERIT-ML.\n\n[Cancel] [Download]"
CITATION_DIALOG = 'How to cite\n\nThe study\nCite the original study using its Study ID, Project ID and DOI where available, and its associated publication(s). Cite Metabolomics Workbench as described at: https://www.metabolomicsworkbench.org/about/howtocite.php\n[Open study record]\n\nMERIT-ML\nBanerjee, S.; Wangikar, P. P. MERIT-ML: A Machine-Learning-Readiness Framework for Tabular Public Metabolomics Data. ChemRxiv 2026. https://doi.org/10.26434/chemrxiv.15004429/v2\n[Copy citation] [Copy BibTeX] [Open DOI]'
BIBTEX = '@article{banerjee2026meritml,\n  author  = {Banerjee, Shayantan and Wangikar, Pramod P.},\n  title   = {{MERIT-ML}: A Machine-Learning-Readiness Framework for Tabular Public Metabolomics Data},\n  journal = {ChemRxiv},\n  year    = {2026},\n  doi     = {10.26434/chemrxiv.15004429/v2},\n  url     = {https://doi.org/10.26434/chemrxiv.15004429/v2}\n}'
ZIP_NOTICE_TEMPLATE = "MERIT-ML assessment export\nNotices version: 2026-12-02\nGenerated by MERIT-ML {version} on {UTC}\n\nWHAT THIS FILE SET CONTAINS\nDerived MERIT-ML assessment results for {ST} ({study title}), the settings used, and these notices. It contains no source measurements, sample or subject identifiers, feature names or deposited metadata apart from the study ID and title.\n\nHOW THE SOURCE DATA WERE HANDLED\nThe source data were downloaded from Metabolomics Workbench to the user's device and processed there. They were not sent to MERIT-ML servers.\n\nSOURCE STUDY LICENCE\n{licence display} {licence url}\n{plain-language summary}\nSummary only. The licence text governs.\nSource record: {study_url} (retrieved {retrieved UTC}). The record can change after retrieval.\n\nHOW TO CITE\nOriginal study: cite the Study ID, Project ID and DOI where available, and the associated publication(s).\nMetabolomics Workbench: https://www.metabolomicsworkbench.org/about/howtocite.php\nMERIT-ML: {MERIT_CITATION_TEXT}\n\nSOFTWARE LICENCE\nMERIT-ML software is released under the MIT License ({SOFTWARE_LICENCE_URL}). {COPYRIGHT_LINE}. The MIT License applies to the software only. It does not apply to study data, RefMet or other third-party reference data, and does not cover the MERIT-ML name or logo.\n\nINDEPENDENCE AND WARRANTY\nMERIT-ML is academic research software, free to use. It is not affiliated with or endorsed by Metabolomics Workbench or the NIH National Metabolomics Data Repository. It is provided as is, without warranty of any kind, and is not intended for clinical or diagnostic decisions. An assessment describes properties of deposited files and does not judge the scientific validity of the study."
ABOUT = 'About MERIT-ML\n\nWhat it does\nMERIT-ML assesses whether a public tabular metabolomics study from Metabolomics Workbench can support a supervised classification task. It reports matrix properties, analytical alerts against a fixed reference, and sample-count support for a chosen task. It does not fit models, judge scientific validity or rank studies.\n\nWhere your data go\nStudy data are downloaded by your browser directly from Metabolomics Workbench and processed on your computer. They are not sent to or stored on MERIT-ML servers. MERIT-ML servers deliver only the application, the manual and fixed reference files. See Privacy.\n\nLicences\nMERIT-ML software is released under the MIT License. Each study remains under the licence declared by Metabolomics Workbench, shown on its report. Reference data used by MERIT-ML keep their own terms. See Licences and notices.\n\nIndependence\nMERIT-ML is developed by the Biosystem Engineering Lab, IIT Bombay. It is not affiliated with or endorsed by Metabolomics Workbench or the NIH National Metabolomics Data Repository. We thank the Metabolomics Workbench team and all data depositors.\n\nResponsible use\nUse and cite each study under its licence. Do not use MERIT-ML for clinical or diagnostic decisions. MERIT-ML queries Metabolomics Workbench one request at a time; please use the Docker application for bulk work and avoid repeated large runs.\n\nCite MERIT-ML\n{MERIT_CITATION_TEXT}\n\nContact\n{SUPPORT_EMAIL} · GitHub issues'
TERMS_PAGE = 'Disclaimer and terms of use\n\nUpdated 2 December 2026.\n\nBy using MERIT-ML for any purpose, you agree to these terms and applicable software and study-data licensing conditions. The browser assessment requires explicit acceptance before it starts. Acceptance does not grant additional rights to source data.\n\n1. MERIT-ML is free research software. The hosted service delivers the application to your browser; assessments run on your computer.\n\n2. No warranty. MERIT-ML is provided as is, without warranty of any kind, as stated in its MIT License. Results may contain errors. Check them against the source record before relying on them.\n\n3. Not for clinical use. MERIT-ML is a research tool. Do not use it for clinical, diagnostic or treatment decisions.\n\n4. Source data. Study data come from Metabolomics Workbench and remain under the licence declared for each study and under the Metabolomics Workbench terms of use and data sharing policy. You are responsible for following those terms, including any non-commercial and no-derivatives conditions, and for citing the original study and Metabolomics Workbench. MERIT-ML grants no rights to source data.\n\n5. Downloads. MERIT-ML downloads contain derived results and notices. Keep the notices with any file you share.\n\n6. Fair use of the source repository. Do not use or automate MERIT-ML in a way that places excessive load on Metabolomics Workbench. Use the Docker application for bulk work and keep its built-in pauses.\n\n7. Independence. MERIT-ML is not affiliated with or endorsed by Metabolomics Workbench, the NIH National Metabolomics Data Repository, the NIH or EMBL-EBI.\n\n8. Corrections and exclusions. Depositors and repository maintainers can ask for a correction or for a study to be excluded. See Contact.'
CONTACT_PAGE = 'Contact and corrections\n\nReport a problem with MERIT-ML: open a GitHub issue or email {SUPPORT_EMAIL}. Never send passwords, tokens or private sample information.\n\nDepositors and repository maintainers. If you deposited a study or maintain Metabolomics Workbench and want a statement corrected, or want a study excluded from assessment by MERIT-ML, email {SUPPORT_EMAIL} with the study ID. We aim to reply within 10 working days. Exclusion takes effect at the next release and is listed in the release notes.\n\nErrors in source data. MERIT-ML cannot change Metabolomics Workbench records. Report errors in a deposited record to Metabolomics Workbench.'
EXCLUDED_NOTICE = '{ST} is excluded from MERIT-ML assessment at the request of the depositor or repository. Use the study record on Metabolomics Workbench directly.\n[Open study record]'
THRESHOLD_WARNING = 'A threshold update downloads every public study in the selected date range from Metabolomics Workbench. A full-repository update can take hours or days and sends thousands of requests. Run it only when needed, keep the built-in pauses, and do not run several updates in parallel.\nContinue? [y/N]'
CONTAINER_NOTICE = 'MERIT-ML {version}. Study data are downloaded from Metabolomics Workbench and stored in the local volume "merit-v2-studies". The volume contains original study data under each study\'s licence. Do not share, publish or upload it. Software: MIT License. Not for clinical or diagnostic use.'
LICENCE_SCOPE = 'Scope of the MIT License in this repository\n\nThe MIT License in LICENSE applies to the MERIT-ML source code and documentation in this repository.\n\nIt does not apply to:\n- data from Metabolomics Workbench or any other repository, which keep the licence declared for each study;\n- third-party reference data, including RefMet and Pan-ReDU-derived evidence, which keep their own terms (see docs/REFERENCE_ASSETS.md);\n- third-party software components, which keep their own licences (see THIRD_PARTY_LICENSES.txt);\n- the MERIT-ML name and logo.\n\nCopyright (c) 2026 Biosystem Engineering Lab, IIT Bombay.'
MANUAL_ADDITIONS = '24.x Study licences in plain language\nMany Metabolomics Workbench studies declare CC BY-NC-ND 4.0. This licence allows you to copy and share the original data for non-commercial purposes, with attribution. It does not allow you to share modified or adapted versions, such as filtered or relabelled matrices. You may prepare such versions for your own non-commercial work, but do not share them. This is a summary; the licence text governs. Other studies may declare other licences; MERIT-ML shows the declared licence on each report.\n\n24.x How to cite MERIT-ML\n{MERIT_CITATION_TEXT}\nAlso cite each study you use, its publication(s) and Metabolomics Workbench.\n\n24.x No warranty and no clinical use\nMERIT-ML is provided as is, without warranty of any kind. It is a research tool and is not intended for clinical, diagnostic or treatment decisions.\n\n24.x Privacy\nSee the Privacy page. In short: study data stay on your device; MERIT-ML servers deliver only the application, the manual and reference files.\n\n24.x Contact, corrections and exclusion\nSee the Contact page. Depositors and repository maintainers can ask for corrections or for a study to be excluded.'


def fill(text, **values):
    defaults={k:v for k,v in globals().items() if k.isupper() and isinstance(v,str)}
    defaults.update(values)
    for k,v in defaults.items():text=text.replace('{'+k+'}',str(v))
    return text


def public_text():
    return {k:fill(v) for k,v in globals().items() if k.isupper() and isinstance(v,str)}


def global_footer():
    e=html.escape
    return ("<footer class='merit-global-footer' data-notices-version='"+NOTICES_VERSION+"' style='max-width:960px;margin:24px auto;padding:12px;font:12px/1.6 sans-serif;color:inherit'>"
      '<p>Academic research software, free to use. Not affiliated with or endorsed by Metabolomics Workbench or the NIH National Metabolomics Data Repository.</p>'
      "<p><strong>MERIT-ML v2 · Release "+SOFTWARE_VERSION+" · Browser build 20261205-r32</strong> · <a href='https://github.com/BiosystemEngineeringLab-IITB/merit-ml/commits/main/' target='_blank' rel='noopener noreferrer'>Release history</a></p>"+'<p>'+e(BROWSER_PRIVACY)+'</p><p>Each study keeps the licence declared by Metabolomics Workbench. Provided as is, without warranty. Not for clinical or diagnostic use.</p>'
      "<p><a href='"+WORKBENCH_TERMS_URL+"' target='_blank' rel='noopener noreferrer'>Workbench terms</a> · "
      "<a href='"+WORKBENCH_SHARING_URL+"' target='_blank' rel='noopener noreferrer'>Data sharing policy</a> · "
      "<a href='"+WORKBENCH_CITE_URL+"' target='_blank' rel='noopener noreferrer'>Workbench citation guidance</a> · "
      "<button type='button' data-merit-cite>Cite MERIT-ML</button> · "
      "<a href='/live/terms/'>Disclaimer and terms</a> · <a href='/live/privacy/'>Privacy</a> · "
      "<a href='/live/licences/'>Licences and notices</a> · <a href='/live/contact/'>Report an issue</a></p>"
      "<p>MERIT-ML software: <a href='"+SOFTWARE_LICENCE_URL+"' target='_blank' rel='noopener noreferrer'>MIT License</a>. "+e(COPYRIGHT_LINE)+'. Study data and third-party reference data keep their own terms.</p></footer>')


def citation_script():
    data=json.dumps({'citation':MERIT_CITATION_TEXT,'bibtex':BIBTEX,'doi':MERIT_CITATION_URL,
                     'download':DOWNLOAD_CONFIRM},ensure_ascii=False).replace('</','<\\/')
    return '<script>(function(){if(window.__meritNoticeControls)return;window.__meritNoticeControls=true;const n='+data+''';
function cite(){const d=document.createElement('dialog');d.style.cssText='max-width:650px;width:90%;padding:24px;border:1px solid #8a999f;border-radius:12px;background:var(--panel,#fff);color:var(--ink,#132327)';
const dark=document.documentElement.dataset.theme==='dark';d.style.background=dark?'#1b2226':'#fff';d.style.color=dark?'#e8eaed':'#132327';const h=document.createElement('h2');h.textContent='How to cite';d.append(h);const p=document.createElement('p');p.textContent='The study: cite its Study ID, Project ID and DOI where available, its associated publications and Metabolomics Workbench.';d.append(p);const sid=window.__MERIT_STATE_JSON?.study_id;if(/^ST\\d{6}$/.test(sid||'')){const link=document.createElement('a');link.href='https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID='+sid;link.target='_blank';link.rel='noopener noreferrer';link.textContent='Open study record';d.append(link);}
const q=document.createElement('p');q.textContent=n.citation;d.append(q);function b(text,fn){let x=document.createElement('button');x.type='button';x.textContent=text;x.style.margin='5px';x.onclick=fn;d.append(x);}
async function copy(text){try{await navigator.clipboard.writeText(text);}catch{const t=document.createElement('textarea');t.value=text;d.append(t);t.select();document.execCommand('copy');t.remove();}}
b('Copy citation',()=>copy(n.citation));b('Copy BibTeX',()=>copy(n.bibtex));const a=document.createElement('a');a.href=n.doi;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Open DOI';d.append(a);b('Close',()=>{d.close();d.remove();});d.addEventListener('cancel',()=>d.remove());document.body.append(d);d.showModal();}
document.addEventListener('click',e=>{const c=e.target.closest?.('[data-merit-cite]');if(c){e.preventDefault();e.stopImmediatePropagation();cite();return;}const button=e.target.closest?.('button,a');const st=window.__MERIT_STATE_JSON?.study_id;if(!st||!button||!/download/i.test(button.textContent)||String(button.getAttribute('href')||'').includes('/manual/'))return;
let seen=false;try{seen=sessionStorage.getItem('merit_download_notice')==='1';}catch{seen=window.__meritDownloadNotice;}if(seen)return;
if(!confirm(n.download.replace('{ST}',st).replace(/\\n\\n\\[Cancel\\] \\[Download\\]$/,''))){e.preventDefault();e.stopImmediatePropagation();return;}try{sessionStorage.setItem('merit_download_notice','1');}catch{window.__meritDownloadNotice=true;}
},true);})();</script>'''


def handling_panel(browser=True):
    first=BROWSER_PRIVACY if browser else ('This local application processes study data on the computer running it. Original inputs remain in its local working volume. Do not publish or upload that volume. '+BROWSER_PRIVACY)
    return ("<details id='merit-reference-privacy' class='reference-privacy' data-notices-version='"+NOTICES_VERSION+
            "' style='max-width:650px;margin:16px auto;text-align:left;font-size:12px;line-height:1.5;color:var(--muted)'>"
            '<style>.merit-privacy-summary{cursor:pointer;padding:12px;border:1px solid;border-radius:8px;font-weight:600}.merit-privacy-summary:hover{outline:2px solid #398c8c}</style><summary class=merit-privacy-summary>Privacy and reference inputs — how your study data stay local (click to expand)</summary><p>'+html.escape(first)+'</p><p>'+html.escape(LIVE_REFMET)+'</p><p>'+html.escape(PANREDU)+
            " <a href='"+PANREDU_URL+"' target='_blank' rel='noopener noreferrer'>Pan-ReDU</a> · <a href='"+PANREDU_CITATION_URL+"' target='_blank' rel='noopener noreferrer'>Pan-ReDU publication</a></p></details>")


def info_page(name):
    privacy=('Privacy\n\nUpdated 1 December 2026.\n\n'+BROWSER_PRIVACY+'\n\n'+LIVE_REFMET+
        '\n\nDownloaded study inputs and checkpoints are stored locally in IndexedDB. On startup, entries older than seven days are deleted; Clear stored study data removes them earlier. Application code and contextual reference assets are cached separately. Downloaded files already saved on your computer are not deleted.\n\n'
        'Vercel and Cloudflare deliver application and reference requests. Request logs are governed by provider configuration and policies; MERIT does not assert a verified retention period or anonymous browsing. MERIT does not require tracking cookies. Tour and acknowledgement preferences, where present, use browser storage.\n\n'
        'Requests for study data go directly to Metabolomics Workbench, which handles them under its own policies. The Docker application keeps working inputs in a local volume.\n\nContact: '+SUPPORT_EMAIL)
    licences=('Licences and notices\n\nMERIT-ML software\n'+LICENCE_SCOPE+'\n\nStudy data\nEach study retains the licence shown in its Workbench record. No rights to study data are granted by MERIT.\n'+WORKBENCH_TERMS_URL+'\n'+WORKBENCH_SHARING_URL+
              '\n\nReference inputs\n'+LIVE_REFMET+'\n\n'+PANREDU+'\n'+PANREDU_URL+'\n'+PANREDU_CITATION_URL+
              '\n\nThe fixed R1 reference contains derived statistics. Curated control configuration contains MERIT-authored decisions and the short matching tokens required to apply them. These are reference inputs, not a redistribution of study measurement tables.\n\nThird-party software retains its own licences. See THIRD_PARTY_LICENSES.txt and docs/REFERENCE_ASSETS.md in the GitHub distribution.\n'+SOFTWARE_LICENCE_URL)
    text={'privacy':privacy,'terms':TERMS_PAGE,'contact':CONTACT_PAGE,'licences':licences}.get(name)
    if text is None:raise ValueError('Unknown notice page')
    text=fill(text);parts=text.split('\n\n');body='<h1>'+html.escape(parts[0])+'</h1>'+''.join('<p>'+html.escape(p).replace('\n','<br>')+'</p>' for p in parts[1:])
    return ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>'+html.escape(parts[0])+' | MERIT-ML</title><style>body{font:15px/1.65 system-ui,sans-serif;max-width:960px;margin:28px auto;padding:0 20px;color:#132327;background:#fff}a{color:#0d6e6e}button{font:inherit;cursor:pointer}p{overflow-wrap:anywhere}@media(prefers-color-scheme:dark){body{background:#111518;color:#e8eaed}a{color:#6ed7d2}}</style></head><body><a href="/">MERIT-ML</a><main data-notices-version="'+NOTICES_VERSION+'">'+body+"<p><a href='"+ISSUES_URL+"'>GitHub issues</a> · <a href='mailto:"+SUPPORT_EMAIL+"'>"+SUPPORT_EMAIL+"</a></p></main>"+global_footer()+citation_script()+'</body></html>')
