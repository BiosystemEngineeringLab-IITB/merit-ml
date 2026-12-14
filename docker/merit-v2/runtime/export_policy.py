"""Public export boundary, available before loading the scientific renderer."""
import importlib.util
import json
from pathlib import Path
SOURCE=Path(__file__).resolve().parent/'source_snapshot/merit-ui-v9-analysis-endpoint-pilot/v8_layout/merit/derived_export.py'
spec=importlib.util.spec_from_file_location('merit_export_boundary',SOURCE)
policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
install_guards=policy.install_guards

def threshold_document(path,name):
    """Reference downloads retain derived numbers and study accessions, never registry bodies."""
    obj=json.loads((Path(path)/name).read_text())
    out={'export_policy':policy.POLICY,'notice':policy.NOTICE,'source_terms_url':policy.TERMS,'citation_guidance_url':policy.CITATION}
    if name=='scores.json':
        out['matrices']=[]
        for sid,r in obj.items():
            for row in r.get('rows') or []:
                if len(row)<7:continue
                out['matrices'].append({'study_id':sid,'matrix':'Matrix '+str(len(out['matrices'])+1),
                     'endpoint':row[2] if row[2] in ('datatable','mwtab','untarg_data') else None,
                     'scores':{k:policy.number(v) for k,v in zip(('missingness','low_information','redundancy','outliers'),row[3:7])}})
    elif name=='cohort.json':
        studies=obj.get('studies') or []
        out.update(study_ids=[r['study_id'] for r in studies if isinstance(r,dict) and __import__('re').fullmatch(r'ST\d{6}',str(r.get('study_id','')))],selected_studies=len(studies))
    else:
        # Both status and candidate contain private provenance; expose only calculated statistics.
        out.update(policy.numeric_fields(obj,('reference_matrices','selected_studies','completed_studies','new_valid_matrices')))
        for key in ('sensitivity','statistics','n_matrices_with_a_value'):
            def numeric_tree(v):
                if isinstance(v,dict):return {str(k):numeric_tree(x) for k,x in v.items() if k in ('cutoffs','missingness','low_information','redundancy','outliers','median','q1','q3','n','2.5','5','7.5','10')}
                return policy.number(v)
            if key in obj:out[key]=numeric_tree(obj[key])
    return out
