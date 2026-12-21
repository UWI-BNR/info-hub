"""BNR CVD TEST compatibility check. Run from an isolated private directory. No operational writes."""
from pathlib import Path
import os, sys, csv, re, subprocess, json, io, hashlib, http.client, calendar, shutil
from datetime import date, datetime
from collections import Counter
from urllib.parse import urlencode

HERE=Path(__file__).resolve().parent
PRIVATE=HERE.parent.parent
REPO=PRIVATE.parent/'info-hub'
SETTINGS=HERE/'settings.json'
HIST=Path('releases/y2023/m12/bnr-cvd-indiv-full-202312-v02.dta')
# Reviewed Step 1, Step 2, Step 3 and quarantine helper at 05577a3.
# Review path guards, field lists and synthetic fixtures before changing these.
BLOBS=['15be90e666a061953bdc2d65819dfacf0bce85cf','e0b114f9e850daafde083d2adf837562454a04b9',
       '8130b8e8976789a4dec558c70f4c87321c2a3240','347c14a29437d4342bd9c87cf23f60a3a7d3e40c']
URL='https://caribdata.org/redcap/api/'
EVENTS={'heart_arm_2','stroke_arm_1'}
FILES=['monthly/bnr_step1_cvd_redcap_extract.do','monthly/bnr_step2_cvd_confidential.do',
       'monthly/bnr_step3_metric_inputs.do','metrics/cvd/bnr_step2_write_quarantine_report.do']
SETS='count case_fatality length_of_stay performance all_variables'.split()
STATE=HERE/'state.json'
class Stop(Exception): pass

def need(ok,msg):
    if not ok: raise Stop(msg)

def write(p,s):
    p.write_text(s,encoding='utf-8')

def state():
    s=json.loads(STATE.read_text(encoding='utf-8'))
    need(s['config_hash']==sha(SETTINGS.read_bytes()),'Run settings changed. Stop for review.')
    return s

def save(s):
    write(STATE.with_suffix('.tmp'),json.dumps(s,indent=2))
    STATE.with_suffix('.tmp').replace(STATE)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def configure(cfg):
    global PID, TITLE, TOKEN, PIN, PERIOD
    PID,TITLE,filename,PIN,PERIOD=[cfg[k] for k in ('pid','title','file','commit','period')]
    need(re.fullmatch('[1-9][0-9]{0,8}',PID) and PID!='670','Use a TEST PID. Production PID 670 is forbidden.')
    need(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _.-]{0,65}',TITLE),'Check TEST project title.')
    need(re.fullmatch(r'redcap-test-token-[A-Za-z0-9_-]+\.txt',filename),'Use only a dedicated TEST token filename.')
    TOKEN=PRIVATE/'config'/filename
    need(re.fullmatch('[0-9a-f]{40}',PIN),'Provide a full source commit.')
    need(re.fullmatch(r'20[0-9]{2}(0[1-9]|1[0-2])',PERIOD) and PERIOD>='202401' and window(PERIOD)<date.today(),
         'Use a completed month from January 2024 onwards.')

def safe():
    need(HERE.parent==(PRIVATE/'testing').resolve() and
         (PRIVATE/'testing').resolve().parent==PRIVATE.resolve() and
         re.fullmatch('pid'+PID+'-[0-9-]+',HERE.name) and
         HERE.parent.parent.name=='info-hub-private','Use a new private testing/pidNUMBER-<timestamp> folder.')
    need(re.fullmatch(r'[A-Za-z0-9 :_./-]+',HERE.as_posix()) and len(HERE.as_posix())<125,'Use a short, simple private path.')
    for d in ['code','raw','derived','logs','frozen','qa','reports','reference']:
        need((HERE/d).resolve()==HERE/d,'Unexpected linked test path.')
    need(TOKEN.resolve()==TOKEN and TOKEN.is_file(),'Expected TEST token file is missing or redirected.')

def read_key():
    safe()
    k=TOKEN.read_text(encoding='utf-8-sig').strip()
    need(bool(k) and not re.search(r'\s',k),'Check the TEST token file format locally.')
    return k

def api(key,content,**opts):
    need(content in ('project','metadata','event','repeatingFormsEvents','record','formEventMapping'),
         'Unsupported request.')
    # HTTPS, no redirects, no token in the URL, no response body in exceptions.
    c=http.client.HTTPSConnection('caribdata.org',timeout=120)
    try:
        c.request('POST','/redcap/api/',urlencode(dict(token=key,content=content,format='json',
                 returnFormat='json',**opts)),{'Content-Type':'application/x-www-form-urlencoded'})
        r=c.getresponse()
        need(r.status==200,f'{content}: HTTP {r.status}. Check TEST export permissions and connectivity.')
        result=json.loads(r.read().decode('utf-8-sig'))
        need(isinstance(result,(list,dict)) and 'error' not in result,content+' request rejected by REDCap.')
        return result
    except Stop: raise
    except Exception as e:
        raise Stop(content+' request failed ('+type(e).__name__+'). Check network and TEST rights.') from None
    finally: c.close()

def verify(k):
    p=api(k,'project')
    need(isinstance(p,dict) and str(p.get('project_id'))==PID,f'Project ID did not verify as {PID}. No records requested.')
    need(str(p.get('project_title','')).strip()==TITLE,'TEST project title mismatch. Confirm with developer.')

def contract(src):
    expected=set(re.findall(r'"(\w+)"',src[0].split('required_fields = {')[1].split('}')[0]))
    names=sorted(expected.union(*(re.search('^local '+x+'_fields (.+)$',src[1],re.M)[1].split() for x in ('core','date','numeric'))))
    need(len(expected)==76 and len(names)==152,'Unexpected source field contract.')
    return names

def note(s,kind,msg):
    s['notes'].append([kind,msg])

def schema(s,k):
    fields=api(k,'metadata')
    ev=api(k,'event')
    names={r['unique_event_name'] for r in ev}
    need(names==EVENTS,'Expected exactly stroke_arm_1 and heart_arm_2 in TEST. Check event names and arms.')
    md={r['field_name']:r for r in fields}
    need(len(fields)==len(md)>0,'Empty or duplicated TEST field metadata.')
    write(HERE/'qa/metadata-private.json',json.dumps([fields,ev]))
    note(s,'OK',f"TEST metadata: {len(fields)} fields. Both expected arms present.")
    missing=[]
    for var in s['required']:
        base=var.split('___')[0]
        if base=='redcap_event_name': continue
        if base=='casefinding_demographics_complet': base+='e'
        if base.endswith('_complete') and base[:-9] in {r['form_name'] for r in fields}: continue
        if base not in md: missing.append(var);continue
        if '___' in var:
            need(md[base]['field_type']=='checkbox',base+' no longer a checkbox.')
            opt=var.split('___')[1]
            choices={x.split(',')[0].strip() for x in md[base]['select_choices_or_calculations'].split('|')}
            if opt not in choices and opt not in ['88','99','999','9999']: missing.append(var)
    if missing: note(s,'Review','Metadata did not confirm these fields/options. Verify actual export: '+', '.join(missing))
    need('edate' in md,'Event date field edate missing. Cannot use the standard filter.')
    if md['edate'].get('text_validation_type_or_show_slider_number','') not in ['date_dmy','date_ymd','date_mdy']:
        note(s,'Review','Confirm the validation type of edate in TEST.')
    info=[]
    for var,r in md.items():
        info.append([var,r.get('form_name',''),r.get('field_type',''),r.get('text_validation_type_or_show_slider_number',''),
                     r.get('select_choices_or_calculations',''),r.get('field_annotation',''),r.get('branching_logic','')])
    write(HERE/'qa/schema-private.json',json.dumps(info))
    for endpoint in ['formEventMapping','repeatingFormsEvents']:
        try: result=api(k,endpoint)
        except Stop as e:
            note(s,'Review',str(e)+' Verify configuration locally.');continue
        write(HERE/('qa/'+endpoint+'-private.json'),json.dumps(result))
        if endpoint=='repeatingFormsEvents' and result: note(s,'Review','Repeating forms or events configured. Check record and event uniqueness.')
        if endpoint=='formEventMapping':
            mapped={x.get('unique_event_name') for x in result if x.get('form')==md['edate']['form_name']}
            if mapped!=EVENTS: note(s,'Review','Check that the form carrying edate is assigned to both arms.')
    for var in ['edatemon','edatemondash','cfage','hstatus','vstatus','duprec','cfdod','edate']:
        if var not in md: continue
        field=md[var]
        typ=field.get('field_type')
        if var in ('edatemon','edatemondash') and '@HIDDEN' not in field.get('field_annotation',''):
            note(s,'Review',var+' does not show the expected hidden-field annotation.')
        if var=='cfage' and 'age_at_date' not in field.get('select_choices_or_calculations','').lower():
            note(s,'Review','Check revised cfage calculation in TEST metadata.')
        if var in ('hstatus','vstatus') and typ not in ('radio','dropdown','yesno'):
            note(s,'Review','Confirm numeric choice coding for '+var+'.')
    note(s,'Scope','No earlier dictionary assumed. Check types and choice codes against the actual export and archived fields.')

def window(period):
    y,m=int(period[:4]),int(period[4:])
    return date(y,m,calendar.monthrange(y,m)[1])

def rawfolder(base,p):
    return base/'redcap/cvd'/('y'+p[:4])/('m'+p[4:])

def derived(base,p):
    return base/'cvd'/('y'+p[:4])/('m'+p[4:])

def rawfile(base,p):
    return rawfolder(base,p)/('bnr_cvd_step1_'+p+'.csv')

def reference(s):
    p=s['period']
    for m in range(int(p[:4])*12+int(p[4:])-1,2024*12-1,-1):
        q=f'{m//12:04}{m%12+1:02}'
        raw=rawfile(PRIVATE/'data/raw',q)
        if not raw.is_file():continue
        rcpt=raw.with_name(raw.stem+'_manifest.yml')
        if not rcpt.exists():continue
        txt=rcpt.read_text(encoding='utf-8-sig')
        if sha(raw.read_bytes()) not in txt or str(window(q)) not in txt:continue
        s['baseline']=q
        shutil.copyfile(raw,HERE/'reference/baseline.csv')
        note(s,'Scope','Archived raw reference verified by receipt and checksum: '+q+'. Compare through '+str(window(q))+'.')
        if q!=p: note(s,'Review','Reference predates TEST month. Later TEST records have no comparator.')
        for ds in SETS:
            f=derived(PRIVATE/'data/derived',q)/'metric_inputs'/f'bnr_cvd_input_{ds}_{q}_v01.dta'
            if f.is_file():shutil.copyfile(f,HERE/'reference'/(ds+'.dta'))
        return
    note(s,'Review','No suitable previous CSV with matching receipt. Historical equivalence cannot be established.')

def record_missing(names):
    s=state()
    missing=sorted(set(names).intersection(s['required']))
    if missing:
        note(s,'Review','Step 1 missing expected columns: '+', '.join(missing)+'. Check TEST field names, checkbox codes and export rights.')
        save(s)

def pre_records(url,k,token_file):
    safe()
    need(url==URL and Path(token_file).resolve()==TOKEN and k==read_key(),'Unexpected TEST connection settings.')
    verify(k)
    s=state()
    # No date filter. Only the minimum fields are requested. No second raw file is saved.
    rows=api(k,'record',type='flat',rawOrLabel='raw',**{'fields[0]':'recid','fields[1]':'edate'})
    counts=Counter()
    in_scope=[]
    for row in rows:
        need('edate' in row and 'redcap_event_name' in row and 'recid' in row,'Cannot reconcile independent date export.')
        v=row['edate'].strip()
        if not v:counts['blank']+=1;continue
        try:d=date.fromisoformat(v)
        except ValueError:counts['invalid']+=1;continue
        if date(2024,1,1)<=d<=window(s['period']):
            counts[row['redcap_event_name']]+=1
            in_scope.append((row['recid'],row['redcap_event_name'],v))
        else:counts['outside']+=1
    s['independent']={v:counts[v] for v in ['blank','invalid','outside',*sorted(EVENTS)]}
    s['scope_hash']=sha(json.dumps(sorted(in_scope)).encode())
    save(s)
    verify(k)

def readcsv(f):
    csv.field_size_limit(10000000)
    with f.open(encoding='utf-8-sig',newline='') as h:
        reader=csv.DictReader(h)
        cols=reader.fieldnames or []
        need(len(cols)==len(set(cols)) and all(cols),'Blank or repeated CSV headers.')
        rows=list(reader)
    need(all(None not in r and None not in r.values() for r in rows),'Inconsistent CSV row widths.')
    return cols,rows

def match(s,cols,rows,oldcols,old):
    q=s['baseline']
    cut=str(window(q))
    before=set(oldcols)
    lost=before-set(cols)
    added=set(cols)-before
    if lost or added:
        note(s,'Review',f'Raw headers compared to {q}: removed {len(lost)}, added {len(added)}. See private comparison.')
    write(HERE/'qa/header-differences-private.json',json.dumps(dict(lost=sorted(lost),added=sorted(added))))
    def indexed(records):
        index={}
        for r in records:
            if not '2024-01-01'<=r['edate']<=cut:continue
            key=(r['recid'],r['redcap_event_name'])
            index[key]=None if key in index or not key[0].strip() else r
        return index
    a,b=indexed(old),indexed(rows)
    common=[t for t in a.keys() & b.keys() if a[t] and b[t]]
    amb=sum(x is None for x in a.values())+sum(x is None for x in b.values())
    delta=len(a.keys()-b.keys())+len(b.keys()-a.keys())
    note(s,'Review' if amb or delta or not common else 'OK',
         f'Common unique ID/arm pairs: {len(common)}. Archive only: {len(a.keys()-b.keys())}. TEST only: {len(b.keys()-a.keys())}. Ambiguous groups: {amb}.')
    changes={}
    for v in sorted(before & set(cols)):
        n=sum(a[t][v]!=b[t][v] for t in common)
        if n:changes[v]=n
    write(HERE/'qa/changed-fields-private.json',json.dumps(changes,indent=2))
    safechanges=[v for v in changes if v in s['required'] or v=='casefinding_demographics_complete']
    if changes:note(s,'Review',f'{len(changes)} raw fields differ on matched records. Workflow fields: '+(', '.join(safechanges) or 'none')+'. Check database copy timing and expected recalculations.')
    else:note(s,'OK' if common else 'Review','No raw differences detected in compared values.' if common else 'No comparable raw records.')


def prepare(s):
    safe()
    p=s['period']
    for d in ['code','raw','derived','logs','frozen','qa','reports','reference']:
        (HERE/d).mkdir()
    def git(*args):
        return subprocess.check_output(['git','--no-optional-locks','-C',str(REPO),*args])
    head=git('rev-parse','HEAD').decode().strip()
    need(Path(git('rev-parse','--show-toplevel').decode().strip())==REPO,'Unexpected repository.')
    need(not git('status','--porcelain','--untracked-files=no'),'Tracked changes found. No changes made to Git.')
    git('merge-base','--is-ancestor',PIN,head)
    src=[]
    for name,blob in zip(FILES,BLOBS):
        spec=PIN+':scripts/stata/'+name
        need(git('rev-parse',spec).decode().strip()==blob,'Review changed source before testing: '+name)
        src.append(git('show',spec).decode('utf-8-sig').replace(chr(13)+chr(10),chr(10)))
    note(s,'Scope',f'Validation code {head[:12]}. Reviewed operational files at {PIN[:12]}.')
    s['required']=contract(src)
    f=PRIVATE/'data/frozen'/HIST
    need(f.is_file(),'Frozen 2023 history missing from standard private folder.')
    (HERE/'frozen'/HIST).parent.mkdir(parents=True)
    shutil.copyfile(f,HERE/'frozen'/HIST)
    need(sha(f.read_bytes())==sha((HERE/'frozen'/HIST).read_bytes()),'Frozen copy failed integrity check.')
    note(s,'OK','Verified source commit and four Stata files. Copied the frozen history into the test folder.')
    reference(s)
    k=read_key()
    verify(k)
    note(s,'OK',f'Project ID {PID} and title {TITLE} confirmed through REDCap.')
    schema(s,k)
    build(s,src)
    s['stage']=0

def build(s,src):
    base=HERE.as_posix()
    p=s['period']
    config=dict(BNR_STATA='code',BNR_PRIVATE='',BNR_DATA_FROZEN='frozen',BNR_DATA_RAW='raw',BNR_DATA_DERIVED='derived',BNR_PRIVATE_LOGS='logs')
    config={k:(HERE/v).as_posix() for k,v in config.items()}
    config['BNR_REDCAP_TOKEN_FILE']=TOKEN.as_posix()
    check=''.join('if "$'+k+'" != "'+v+'" exit 459\n' for k,v in config.items())
    saveold=''.join('local old'+str(i)+' "$'+k+'"\n' for i,k in enumerate(config))
    switch=''.join('global '+k+' "'+v+'"\n' for k,v in config.items())
    restore=''.join('global '+k+' "`old'+str(i)+"'\"\n" for i,k in enumerate(config))
    # Preserve source logic. All four copies refuse to run under operational globals.
    hook='    project = Project(api_url, api_token)'
    need(src[0].count(hook)==1 and URL in src[0],'Extraction source has changed.')
    src[0]=src[0].replace(hook,'    from runpy import run_path\n    run_path("'+base+'/validate.py")["pre_records"](api_url, api_token, token_file)\n'+hook)
    # Keep the project and date guard outside the operational exception handler.
    src[0]=src[0].replace('try:\n    from runpy import run_path\n    run_path(', 'from runpy import run_path\nrun_path(').replace('token_file)\n'+hook,'token_file)\ntry:\n'+hook)
    need('token_file)\ntry:\n'+hook in src[0],'TEST guard could not be installed.')
    src[0]=src[0].replace('if missing_fields:', 'if missing_fields:\n    run_path("'+base+'/validate.py")["record_missing"](missing_fields)')
    for name,c in zip(FILES,src):
        path=HERE/'code'/name
        path.parent.mkdir(exist_ok=True,parents=True)
        write(path,check+c)
    for n in [1,2,3]:
        args=p[:4]+' '+p[4:]+(' '+' '.join(SETS) if n==3 else '')
        entry=f'''version 19
set more off
set trace off
python:
from runpy import run_path
run_path("{base}/validate.py")["before"]({n})
end
{saveold}{switch}capture noisily do "{base}/code/{FILES[n-1]}" {args}
local result = _rc
{restore}capture log close redcap_extract
capture log close step2
capture log close step3
if `result' == 0 {{
    capture noisily do "{base}/qa{n}.do"
    local result = _rc
}}
python:
from runpy import run_path
from sfi import Macro
run_path("{base}/validate.py")["finish"]({n},int(Macro.getLocal("result")))
end
if `result' != 0 exit `result'
'''
        write(HERE/f'S{n}.do',entry)
    raw=rawfile(HERE/'raw',p).with_suffix('.dta').as_posix()
    folder=derived(HERE/'derived',p).as_posix()
    def checks(n,commands):
        txt=f'''version 19
tempname out
file open `out' using "{base}/qa/results{n}.txt", write text
quietly {{
{commands}
}}
file close `out'
'''
        write(HERE/f'qa{n}.do',txt)
    checks(1,f'''use "{raw}", clear
file write `out' "rows " (_N) _n
local expected "{' '.join(s['required'])}"
foreach x of local expected {{
    capture confirm string variable `x', exact
    if _rc file write `out' "missing_`x' 1" _n
}}
foreach arm in stroke_arm_1 heart_arm_2 {{
    count if redcap_event_name == "`arm'"
    file write `out' "`arm' " (r(N)) _n
}}
''')
    checks(2,f'''use "{folder}/bnr_cvd_confidential_{p}_v01.dta", clear
isid eid
file write `out' "combined " (_N) _n
count if source_era == 0
file write `out' "history " (r(N)) _n
count if source_era == 1 & qa_quarantine_partial == 1
file write `out' "partial " (r(N)) _n
count if source_era == 1 & missing(agey)
file write `out' "age_missing " (r(N)) _n
use "{folder}/review/bnr_cvd_step2_quarantine_{p}.dta", clear
file write `out' "worklist " (_N) _n
foreach reason in missing_record_id missing_event_type unrecognised_event_type missing_event_date duplicate_event_identity invalid_numeric_value invalid_date_value event_date_outside_release age_unavailable implausible_calculated_age {{
    count if strpos(review_reason,"`reason'") > 0
    if r(N) file write `out' "reason_`reason' " (r(N)) _n
}}
foreach v in {' '.join(s['required'])} {{
    count if regexm(affected_fields,"(^|[^a-zA-Z0-9_])`v'([^a-zA-Z0-9_]|$)")
    if r(N) file write `out' "affected_`v' " (r(N)) _n
}}
''')
    common='eid dco dco_alt etype doe yoe moe agey age5 age70 sex'
    cf='parish dodi sadi dod'
    los='doa htoa mtoa'
    perf='htoe mtoe htecg mtecg doasp htoasp mtoasp asp_ampm dore htore mtore asp1 asp2 asp3 aspdose htype reperf repertype ecg doecg dmed1 dmed5'
    lines=[]
    for ds,extra in zip(SETS,['',cf,los+' '+cf,perf+' '+los,cf+' '+los+' '+perf]):
        var=(common+' '+extra).split()
        f=folder+'/metric_inputs/bnr_cvd_input_'+ds+'_'+p+'_v01'
        lines.append(f'''confirm file "{f}.yml"
use "{f}.dta", clear
isid eid
unab got : _all
local expected "{' '.join(var)}"
local diff : list expected - got
local extra : list got - expected
if "`diff'`extra'" != "" exit 459
file write `out' "{ds} " (_N) _n
''')
        if (HERE/'reference'/(ds+'.dta')).exists():
            limit=window(s['baseline']).isoformat()
            lines.append(f'''keep if inrange(doe,td(01jan2024),daily("{limit}","YMD"))
foreach x in {' '.join(var[1:])} {{
    rename `x' test_`x'
}}
merge 1:1 eid using "{base}/reference/{ds}.dta"
drop if _merge == 2 & !inrange(doe,td(01jan2024),daily("{limit}","YMD"))
count if _merge == 3
file write `out' "matched_{ds} " (r(N)) _n
count if _merge == 1
file write `out' "new_{ds} " (r(N)) _n
count if _merge == 2
file write `out' "old_{ds} " (r(N)) _n
foreach x in {' '.join(var[1:])} {{
    count if _merge == 3 & test_`x' != `x'
    if r(N) file write `out' "changed_{ds}_`x' " (r(N)) _n
}}
''')
    checks(3,'\n'.join(lines))
    s['digests']={str(f.relative_to(HERE)):sha(f.read_bytes()) for f in [*HERE.glob('*.do'),*HERE.glob('code/**/*.do'),HERE/'validate.py',SETTINGS,HERE/'frozen'/HIST,*sorted((HERE/'reference').glob('*'))]}


def before(n):
    safe()
    s=state()
    need(s['stage']==n-1 and not s.get('failed') and not s.get('running'),'Wrong stage or incomplete prior attempt. Review status before proceeding.')
    for f,d in s['digests'].items():
        need(sha((HERE/f).read_bytes())==d,'Test code or prior output has changed. Stop for review.')
    if n==1:
        import redcap
        need(hasattr(redcap,'Project'),'Stata Python does not have PyCap.')
    s['running']=n
    save(s)

def pin(s,f):
    need(f.is_file() and f.stat().st_size>0,'Missing or empty test output: '+f.name)
    s['digests'][str(f.relative_to(HERE))]=sha(f.read_bytes())

def extract(s,r):
    p=s['period']
    f=rawfile(HERE/'raw',p)
    receipt=f.with_name(f.stem+'_manifest.yml')
    for v in [receipt,f,f.with_suffix('.dta')]:pin(s,v)
    cols,rows=readcsv(f)
    txt=receipt.read_text(encoding='utf-8')
    need(str(window(p)) in txt and len(rows)==r['rows']>0 and ('record_rows: '+str(len(rows))+'\n') in txt and
         ('field_count: '+str(len(cols))+'\n') in txt and sha(f.read_bytes()) in txt,
         'Receipt, CSV and Stata row or field counts or CSV checksum disagree.')
    bad=[x[8:] for x in r if x.startswith('missing_')]
    need(not bad,'Missing or non-text Stata fields: '+', '.join(bad))
    need(not set(s['required'])-set(cols)-{'casefinding_demographics_complet'},'CSV missing expected fields.')
    ind=s['independent']
    scope=sorted((x['recid'],x['redcap_event_name'],x['edate']) for x in rows)
    need(sha(json.dumps(scope).encode())==s['scope_hash'],'Record, arm or date differs from independent TEST export. Check edits during testing.')
    need(all(ind[e]==r[e] for e in EVENTS) and sum(r[e] for e in EVENTS)==len(rows),'Arm counts disagree.')
    note(s,'OK',f"CSV, receipt and Stata agree. {len(cols)} export columns, 152 required Stata fields. Rows {len(rows)}, stroke {r['stroke_arm_1']}, heart {r['heart_arm_2']}.")
    if not all(r[e] for e in EVENTS):note(s,'Review','One event arm has no records to test.')
    note(s,'Review' if ind['blank'] or ind['invalid'] else 'OK',
        f"Independent date screen, all visible TEST records: blank {ind['blank']}, unreadable {ind['invalid']}, outside period {ind['outside']}. In-period keys and dates reconcile.")
    s['rows']=len(rows)
    if 'baseline' in s: match(s,cols,rows,*readcsv(HERE/'reference/baseline.csv'))
    counts=Counter()
    for row in rows:
        v=row['duprec'].strip()
        if v not in ['','.'] and not re.fullmatch(r'[+-]?\d+(\.\d+)?',v):counts['duprec non-standard format']+=1
        for var,targets in [('admtime',['99']),('trop1res',['9999','0','9999.99']),('trop2res',['9999','0','9999.99']),
                            ('sysbp',['9999','99999']),('diasbp',['9999','99999']),('aspdosedis',['99'])]:
            val=row[var].strip()
            for code in targets:
                if re.fullmatch(re.escape(code)+r'(\.0+)?',val):counts[var+' code '+code]+=1
    if counts:
        note(s,'Review','Confirm coding conventions, not necessarily new problems: '+', '.join(sorted(counts))+'.')
    print('Private coding counts retained in qa/coding.json.')
    write(HERE/'qa/coding.json',json.dumps(counts))
    for v in ['cfage','edatemon','edatemondash','duprec','cfdod','vstatus','ecgd','doct','reperfd']:
        if not any(x[v].strip() for x in rows):
            note(s,'Review',v+' has no populated values in this sample. Confirm visibility and applicability.')

def preparation(s,r):
    p=s['period']
    root=derived(HERE/'derived',p)
    for suffix in ['dta','yml']:pin(s,root/f'bnr_cvd_confidential_{p}_v01.{suffix}')
    f=root/'review'/f'bnr_cvd_step2_quarantine_summary_{p}.csv'
    for v in [f,*[f.parent/f'bnr_cvd_step2_quarantine_{p}.{t}' for t in ['dta','xlsx']]]:pin(s,v)
    row=readcsv(f)[1][0]
    a,b,q,full,partial=[int(row[x]) for x in 'source_events retained_events quarantined_events fully_quarantined_events partially_quarantined_events'.split()]
    need(a==s['rows'] and a-full==b and q==full+partial==r['worklist'] and partial==r['partial'] and r['history']==16306 and r['combined']==b+16306,'Step 2 counts do not reconcile.')
    s['combined']=r['combined']
    if r['age_missing']:note(s,'Review',f"Retained post-2023 events with no calculated age: {r['age_missing']}. Check age-dependent outputs.")
    note(s,'Review' if q else 'OK',f"Source {a}, full exclusions {full}, partial {partial}, retained {b}, frozen 16306, combined {r['combined']}. Unique event IDs confirmed.")
    for pre,label in [('reason_','Reasons'),('affected_','Affected fields')]:
        hits=[x[len(pre):] for x in r if x.startswith(pre)]
        if hits:note(s,'Review',label+' recorded in the private worklist: '+', '.join(hits)+'. Check whether these predate the revision.')
    write(HERE/'qa/preparation-counts-private.json',json.dumps(r))

def inputs(s,r):
    p=s['period']
    for ds in SETS:
        need(r[ds]==s['combined'],'Unexpected row count: '+ds)
        for ext in ['dta','yml']:
            pin(s,derived(HERE/'derived',p)/'metric_inputs'/f'bnr_cvd_input_{ds}_{p}_v01.{ext}')
        if 'matched_'+ds not in r:
            note(s,'Review',ds+': structure and count passed. No matching archived analytical dataset.')
            continue
        n,a,b=[r[x+ds] for x in ['matched_','new_','old_']]
        pref='changed_'+ds+'_'
        changes=[x[len(pref):] for x in r if x.startswith(pref)]
        note(s,'Review' if not n or a or b or changes else 'OK',
             f'{ds}: {n} matched, {a} TEST only, {b} archive only. Changed fields: '+(', '.join(changes) or 'none')+'.')
    note(s,'OK',f"All five analytical datasets have the expected columns, unique event IDs and {s['combined']} rows each.")
    write(HERE/'qa/metric-counts-private.json',json.dumps(r))

def finish(n,rc):
    s=state()
    need(s.get('running')==n,'Stage marker mismatch.')
    try:
        if rc:
            detail=''
            if n==1:
                f=HERE/'logs'/('bnr_cvd_step1_'+s['period']+'.log')
                if f.exists():
                    text=f.read_text(errors='replace')
                    for marker,tip in [('Missing expected fields:', 'Missing required raw fields.'),
                                       ('no REDCap records.', 'No rows in period.'),
                                       ('unexpected REDCap event name.', 'Unexpected event name.'),
                                       ('without a valid event date.', 'A returned event date is invalid.')]:
                        if marker in text:detail=' '+tip
            raise Stop(f'Stata stage {n} returned r({rc}).'+detail+' Inspect the local diagnostic before retrying.')
        r={k:int(float(v)) for k,v in (x.split() for x in (HERE/f'qa/results{n}.txt').read_text().splitlines() if x.strip())}
        [None,extract,preparation,inputs][n](s,r)
        s['stage']=n
    except Exception as e:
        s['failed']=True
        note(s,'Stop',str(e) if isinstance(e,Stop) else 'Local verification failed: '+type(e).__name__)
        if not rc:raise
    finally:
        s.pop('running',None)
        save(s)
        report(s)

def status(s):
    if s.get('failed') or any(a=='Stop' for a,b in s['notes']):return 'FAIL'
    if s.get('running') or s['stage']<3 or any(a=='Review' for a,b in s['notes']):return 'PARTIAL'
    return 'PASS'

def report(s):
    # Only controlled messages and workflow names reach the shareable file.
    from textwrap import wrap
    directory=HERE/'reports'
    directory.mkdir(exist_ok=True)
    title=f'BNR-CVD-REDCap-Extract-Validation-PID{PID}-v1.0'
    result=status(s)
    completed=['Preparation incomplete','Project and structure','Step 1 extraction','Step 2 preparation','Step 3 analytical inputs'][s['stage']+1]
    lines=[('Scope','TEST only. Selected event dates 1 Jan 2024 to '+str(window(s['period']))+'. No production token or LIVE extract requested.'),
           ('Stage','Last completed: '+completed+'. '+('Interrupted stage. ' if s.get('running') else '')+'This assessment covers data preparation through Step 3 only.')]
    lines+=s['notes']
    lines.extend([('Action','Check duprec formatting, cfage recalculations, hidden month fields and missing codes against the change list before attributing differences to this revision.'),
                  ('Scope','Blank dates can be absent from the filtered export. Different snapshot dates, edits and recalculated cfage can explain differences. No record IDs have been excluded as dummy data.'),
                  ('Scope','No test of future entry screens, final indicators, publication or complete historical dictionary equivalence. Review the new branching and missing-code rules separately.'),
                  ('Action',{'FAIL':'Hold deployment. Resolve the failed stage and repeat the affected checks.',
                  'PARTIAL':'Do not infer clearance. Complete outstanding stages or reconcile review items with the developer.',
                  'PASS':'The tested extracts and inputs passed. Confirm scope and obtain team approval before any deployment.'}[result])])
    print('\nPID '+PID+' | '+result+' | '+completed)
    for kind,msg in s['notes']:print('['+kind+'] '+msg)
    write(directory/'aggregate-review.txt','PID '+PID+' | '+result+' | '+completed+'\n'+'\n'.join('['+kind+'] '+msg for kind,msg in lines))
    if not s.get('running'):
        number=s['stage']+(2 if s.get('failed') else 1)
        shutil.copyfile(directory/'aggregate-review.txt', directory/('return-'+str(number)+('-failed' if s.get('failed') else '')+'.txt'))
    # Self-contained A4 PDF with built-in fonts. Never embed raw logs or data.
    pages=[[]]; y=692
    def add(x,y,size,t,bold=False,col='0.09 0.21 0.20'):
        text=t.encode('cp1252','replace').hex()
        pages[-1].append(f"BT /F{2 if bold else 1} {size} Tf {col} rg {x} {y} Td <{text}> Tj ET")
    for k,t in lines:
        chunks=wrap(t,77)
        while len(chunks)>40:
            if y<635:pages.append([]);y=692
            add(38,y,10,k,True)
            for line in chunks[:40]:
                add(100,y,10,line)
                y-=14
            chunks=chunks[40:]
            pages.append([]);y=692
        h=len(chunks)*14+15
        if y-h<53:pages.append([]);y=692
        add(38,y,10,k,True,{'Stop':'0.7 0.1 0.1','Review':'0.60 0.30 0.02'}.get(k,'0.03 0.37 0.28'))
        for j,line in enumerate(chunks):add(100,y-j*14,10,line)
        y-=h
    objects=['<< /Type /Catalog /Pages 2 0 R >>','', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
             '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>']
    for i,page in enumerate(list(pages)):
        pages.append(page)
        add(38,791,11,'BARBADOS NATIONAL REGISTRY     /     CVD     /     TEST PROJECT '+PID,True,'0.04 0.37 0.26')
        add(38,758,21,'REDCap events extract validation',True)
        add(38,729,12,result+'     |     '+completed+'     |     '+date.today().isoformat(),True)
        add(38,30,9,TITLE+'     /     Developer review     /     v1.0                                           '+str(i+1)+' of '+str(len(pages)-1))
        pages.pop()
        stream='\n'.join(page)+'\n'
        objects.extend([f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {6+2*i} 0 R >>',
                        f'<< /Length {len(stream)} >>\nstream\n'+stream+'endstream'])
    objects[1]='<< /Type /Pages /Kids ['+' '.join(str(5+2*i)+' 0 R' for i in range(len(pages)))+f'] /Count {len(pages)} >>'
    out='%PDF-1.4\n';offsets=[]
    for i,obj in enumerate(objects,1):
        offsets.append(len(out));out+=f'{i} 0 obj\n{obj}\nendobj\n'
    start=len(out)
    out+='xref\n0 '+str(len(objects)+1)+'\n0000000000 65535 f \n'+''.join(f'{x:010} 00000 n \n' for x in offsets)
    out+=f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'
    (directory/(title+'.pdf')).write_bytes(out.encode('ascii'))
    print('Review file:',directory/'aggregate-review.txt')
    print('STAGE STOPPED' if result=='FAIL' else ('STAGE INCOMPLETE' if s.get('running') else 'STAGE COMPLETE: '+completed))

def main():
    if sys.argv[1:]==['status']:
        need(STATE.exists() and SETTINGS.exists(),'Use status in a private test run only.')
        report(state());return
    need(len(sys.argv)==7 and sys.argv[1]=='prepare','Use run-validation.ps1.')
    cfg=dict(zip(('pid','title','file','commit','period'),sys.argv[2:]))
    configure(cfg)
    safe()
    need(not STATE.exists(),'Use status for an existing test. Do not overwrite an attempt.')
    with SETTINGS.open('x',encoding='utf-8') as f:json.dump(cfg,f)
    s={'config_hash':sha(SETTINGS.read_bytes()),'period':PERIOD,'stage':-1,'notes':[]}
    try:prepare(s)
    except Exception as e:
        s['failed']=True
        note(s,'Stop',str(e) if isinstance(e,Stop) else 'Preflight error: '+type(e).__name__)
        raise
    finally:
        save(s)
        report(s)
    print('Preflight complete. Use a new Stata 19 session.')
    print('cd "'+HERE.as_posix()+'"')
    print('Pause for review before running S1.do.')

if HERE.parent.name=='testing' and SETTINGS.exists():
    configure(json.loads(SETTINGS.read_text(encoding='utf-8')))
    safe()

if __name__=='__main__':
    try:main()
    except Stop as e:sys.exit('STOP: '+str(e))
