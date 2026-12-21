"""Offline regression test. Synthetic data only. Neither Stata nor REDCap is needed."""
import tempfile
import runpy
import sys,shutil,subprocess,csv,types,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import validate as v
from unittest.mock import patch
if __name__ == '__main__':
    # Use a disposable private sibling, never the workstation data tree.
    tmp=tempfile.TemporaryDirectory()
    base=Path(tmp.name).resolve()
    sources=Path(__file__).resolve().parents[2]/'stata'
    v.PRIVATE=base/'info-hub-private'
    v.HERE=v.PRIVATE/'testing/pid1107-20261221-1400'
    v.STATE=v.HERE/"state.json"
    v.SETTINGS=v.HERE/"settings.json"
    v.REPO=base/'info-hub'
    cfg=dict(pid='1107',title='BNR-CVD_JC',file='redcap-test-token-dummy.txt',commit='a'*40,period='202611')
    v.configure(cfg)
    v.HERE.mkdir(parents=True)
    v.TOKEN.parent.mkdir()
    v.TOKEN.write_text('DUMMY_TEST_KEY')
    shutil.copy(v.__file__,v.HERE)
    fp=v.PRIVATE/'data/frozen'/v.HIST;fp.parent.mkdir(parents=True);fp.write_text('synthetic')
    src=[Path(sources,f).read_text() for f in v.FILES]
    names=v.contract(src)
    def fakegit(a):
     if 'show' in a:return Path(sources,a[-1].split('stata/')[1]).read_bytes()
     if '--show-toplevel' in a:return v.REPO.as_posix().encode()
     if ':scripts/stata/' in a[-1]:return v.BLOBS[v.FILES.index(a[-1].split('stata/')[1])].encode()
     return (v.PIN if 'rev-parse' in a else 'phase2-extract-validation' if 'branch' in a else '').encode()
    p='202611'
    header=[x if x!='casefinding_demographics_complet' else x+'e' for x in names]
    rows=[dict.fromkeys(header,'') for i in range(2)]
    for i,r in enumerate(rows):
     r.update(recid='SYNTHETIC'+str(i),edate='2026-01-01',redcap_event_name=sorted(v.EVENTS)[i])
     for k in ['cfage','edatemon','edatemondash','duprec','cfdod','vstatus','ecgd','doct','reperfd']:r[k]='1'
    def makecsv(root):
     f=v.rawfile(root,p);f.parent.mkdir(parents=True,exist_ok=True)
     with f.open('w',newline='') as h:
      w=csv.DictWriter(h,header);w.writeheader();w.writerows(rows)
     f.with_name(f.stem+'_manifest.yml').write_text('2026-11-30\nrecord_rows: 2\nfield_count: 152\n'+v.sha(f.read_bytes()))
     f.with_suffix('.dta').write_text('dummy')
     return f
    makecsv(v.PRIVATE/'data/raw')
    for ds in v.SETS:
     f=v.derived(v.PRIVATE/'data/derived',p)/'metric_inputs'/f'bnr_cvd_input_{ds}_{p}_v01.dta'
     f.parent.mkdir(parents=True,exist_ok=True);f.write_text('dummy')
    def mock(k,content,**kw):
     if content=='project':return dict(project_id=1107,project_title='BNR-CVD_JC')
     if content=='record':return rows
     if content=='metadata':return [dict(field_name=n,field_annotation='@HIDDEN',field_type='checkbox' if n in ('cfsource','asp','dismeds','ward') else 'radio',form_name='event',select_choices_or_calculations='age_at_date' if n=='cfage' else '|'.join(map(str,range(28))),text_validation_type_or_show_slider_number='date_dmy') for n in set(x.split('___')[0] for x in header)]
     if content in ('event','formEventMapping'):return [dict(unique_event_name=x,form='event') for x in v.EVENTS]
     if content=='repeatingFormsEvents':return []
     raise ValueError(content)
    def reject(fn,*args):
     try:fn(*args)
     except v.Stop:return
     raise AssertionError('should have stopped')
    for bad in [dict(pid='670'),dict(file='../token.txt'),dict(period='202613'),dict(title=''),dict(commit='HEAD')]:
     reject(v.configure,dict(cfg,**bad))
    v.configure(dict(cfg,pid='1122',title='Second test',period='202503'))
    assert v.PID=='1122' and v.window(v.PERIOD).isoformat()=='2025-03-31'
    v.configure(cfg)
    print('PASS reusable parameters and TEST safeguards')
    for x in [dict(project_id=670,project_title='BNR-CVD_JC'),dict(project_id=1107,project_title='unexpected')]:
     with patch.object(v,'api',return_value=x) as m:
      reject(v.pre_records,v.URL,'DUMMY_TEST_KEY',v.TOKEN)
      assert m.call_count==1
    print('PASS wrong project/title denied before records')
    v.api=mock
    sys.argv=['validate.py','prepare',*cfg.values()]
    with patch.object(subprocess,'check_output',side_effect=fakegit):v.main()
    worker=runpy.run_path(str(v.HERE/'validate.py'))
    assert worker['PID']=='1107' and worker['state']()['stage']==0
    sys.modules['redcap']=types.SimpleNamespace(Project=object)
    reject(v.before,2)
    v.before(1)
    v.pre_records(v.URL,'DUMMY_TEST_KEY',v.TOKEN)
    f=makecsv(v.HERE/'raw')
    assert v.state()['independent']['heart_arm_2']==1
    def qa(n,**kw):
     (v.HERE/f'qa/results{n}.txt').write_text(''.join(k+' '+str(x)+'\n' for k,x in kw.items()))
     v.finish(n,0)
    qa(1,rows=2,heart_arm_2=1,stroke_arm_1=1)
    reject(v.before,1)
    f.write_text('edit')
    reject(v.before,2)
    makecsv(v.HERE/'raw')
    v.before(2)
    folder=v.derived(v.HERE/'derived',p);rev=folder/'review';rev.mkdir(parents=True)
    for ext in ['yml','dta']:(folder/f'bnr_cvd_confidential_{p}_v01.{ext}').write_text('dummy')
    for ext in ['xlsx','dta']:(rev/f'bnr_cvd_step2_quarantine_{p}.{ext}').write_text('dummy')
    (rev/f'bnr_cvd_step2_quarantine_summary_{p}.csv').write_text('source_events,retained_events,quarantined_events,fully_quarantined_events,partially_quarantined_events\n2,2,0,0,0\n')
    qa(2,history=16306,combined=16308,partial=0,worklist=0,age_missing=0)
    v.before(3)
    met=folder/'metric_inputs';met.mkdir()
    args={}
    for ds in v.SETS:
     for ext in ['yml','dta']:(met/f'bnr_cvd_input_{ds}_{p}_v01.{ext}').write_text('dummy')
     args[ds]=16308;args['matched_'+ds]=2;args['old_'+ds]=args['new_'+ds]=0
    qa(3,**args)
    s=v.state()
    assert v.status(s)=='PASS'
    assert all((v.HERE/f'reports/return-{n}.txt').exists() for n in range(1,5))
    reject(v.inputs,s,dict(args,count=4))
    reject(v.preparation,s,dict(history=0,partial=0,worklist=0,combined=2))
    v.inputs(s,dict(args,changed_case_fatality_dod=2))
    assert v.status(s)=='PARTIAL'
    v.note(s,'Stop','Synthetic error');assert v.status(s)=='FAIL'
    for a in v.HERE.rglob('*.do'):
     t=a.read_text()
     assert 'DUMMY_TEST_KEY' not in t
     for b in re.findall('^python:\n(.+?)^end$',t,re.S|re.M):compile(b,'embedded','exec')
    assert all('SYNTHETIC' not in a.read_text() and 'DUMMY_TEST_KEY' not in a.read_text() for a in (v.HERE/'reports').glob('*.txt'))
    print('PASS all synthetic QA and generated embedded Python compilation')
    # Run embedded exporter from the generated copy, entirely offline.
    endpoint=v.HERE/'mock'
    endpoint.mkdir()
    class Macro:
     @staticmethod
     def getLocal(k):
      return dict(redcap_url=v.URL,start_date='2024-01-01',end_date='2026-11-30',year4='2026',month2='11',outcsv=str(endpoint/'raw.csv'),outmanifest=str(endpoint/'manifest.yml'))[k]
     @staticmethod
     def getGlobal(k):return str(v.TOKEN)
    class Project:
     def __init__(self,u,t):assert u==v.URL and t=='DUMMY_TEST_KEY'
     def export_records(self,fmt,**kwargs):
      assert fmt=='csv' and kwargs['filter_logic']=="[edate] >= '2024-01-01' and [edate] <= '2026-11-30'"
      return f.read_text()
    sys.modules['redcap']=types.SimpleNamespace(Project=Project)
    sys.modules['sfi']=types.SimpleNamespace(Macro=Macro)
    block=re.search('^python:\n(.+?)^end$',(v.HERE/'code'/v.FILES[0]).read_text(),re.M|re.S)[1]
    with patch('runpy.run_path',return_value={'pre_records':v.pre_records,'record_missing':v.record_missing}):
     exec(block,{})
    assert v.readcsv(endpoint/'raw.csv')[1]==rows
    print('PASS isolated mock of actual extraction Python, including filter and receipt')
    with patch.object(v,'api',return_value=dict(project_id='670',project_title='BNR-CVD_JC')),patch('runpy.run_path',return_value={'pre_records':v.pre_records}):
     reject(exec,block,{})
    print('PASS wrong project blocked in generated Step 1')
    # Check failure report and aggregate-only output on an intentionally incomplete sample.
    v.record_missing(['edatemon','edatemondash'])
    v.report(v.state())
    assert 'edatemon' in (v.HERE/'reports/aggregate-review.txt').read_text()

    v.SETTINGS.write_text('{}')
    reject(v.state)
    print('PASS settings change detected')
    tmp.cleanup()
    print('PASS offline validation tests complete. No REDCap access.')

