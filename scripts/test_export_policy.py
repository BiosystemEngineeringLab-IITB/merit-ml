from pathlib import Path
import importlib.util,io,json,zipfile
p=Path(__file__).resolve().parents[1]/'docker/merit-v2/runtime/source_snapshot/merit-ui-v9-analysis-endpoint-pilot/v8_layout/merit/derived_export.py'
s=importlib.util.spec_from_file_location('public_policy',p);d=importlib.util.module_from_spec(s);s.loader.exec_module(d)
x={'study_id':'ST000001','study_title':'Test study','raw':'SOURCE_SENTINEL','matrices':[{'analysis':'AN000001','endpoint':'datatable','scores':{'missingness':45.0,'feature_name':'SOURCE_SENTINEL'},'profile':{'features':3,'sample_id':'SOURCE_SENTINEL'},'class_diagnostics':{'smallest':5,'labels':'SOURCE_SENTINEL'}}]}
b,name=d.archive(x)
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert set(z.namelist())=={'assessment.json','LICENSE_AND_CITATION.txt'}
 text=z.read('assessment.json').decode();assert 'SOURCE_SENTINEL' not in text and 'AN000001' not in text
 v=json.loads(text);assert v['matrices'][0]['scores']['missingness']==45.0
 assert v['matrices'][0]['class_diagnostics']['smallest']==5
 assert b'Workbench' in z.read('LICENSE_AND_CITATION.txt')
print('PASS: derived-only schema, nested source-field exclusion, numeric preservation and archive notices')
