"""Research-only A/B synthesis: exact source replay, not producer admission."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as Q
from math import comb

BASE = '48222d6c40b15ad42cc36d56e6d25f3b284e7fc9'
ROOT = 'research/experimental/'
PINS = {
    'A1': ('fe0dada7c430053c4c387f17a062909da9aab8bc', ROOT+'analytic-events/isolator/'),
    'A2': ('d9cb56e74e876efb203e04003aadcf8bd368a369', ROOT+'analytic-events/jets/'),
    'B1': ('cc67313f07be855f600a8f507af4203d73b92206', ROOT+'certificate-algebra/core/'),
    'B5': ('20c55ebb3a804939cbc23aef42c262c171513e59', ROOT+'ab-campaign/integration/'),
}
POLICY = 'research-synthesis-v1'
CORE_BLOBS = {
    'A1': {'algebraic_zero.py':'5a8e52898725aa10b427de4e5736cb1cf5578d68','receipt_integrity.py':'77f0ba7700002b7a376dfcc2c29b820ea4def485'},
    'A2': {'cyclotomic_moments.py':'649b6dc6d5f74766ae285115dfd7600f2b6f6036'},
    'B1': {'certificate_algebra.py':'1f257d29dc4d1faa85beb7af867594a391014d42','receipt_integrity.py':'cb139bd858329bcdf7958474b012bae870eae83b'},
    'B5': {'toy_dependency_oracle.py':'aaf7c29360533a4d6d80a9ecd30b577b84e7591e'},
}

class Refusal(ValueError):
    pass

def need(ok, reason):
    if not ok:
        raise Refusal(reason)

def rational(x):
    need(type(x) is str and len(x) <= 40 and re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?',x) is not None, 'RATIONAL_INPUT_REQUIRED')
    try:
        q = Q(x)
    except (ValueError, ZeroDivisionError):
        raise Refusal('INVALID_RATIONAL') from None
    need(q.numerator.bit_length() <= 32 and q.denominator.bit_length() <= 32, 'INPUT_BIT_CAP')
    need(str(q)==x,'NONCANONICAL_RATIONAL')
    return q

def plain(x):
    return json.loads(json.dumps(x, default=str, sort_keys=True))

def digest(x):
    return hashlib.sha256(json.dumps(plain(x), sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def bounded_json(raw, cap):
    need(len(raw)<=cap,'JSON_RESOURCE_CAP')
    def unique(pairs):
        result={}
        for k,v in pairs:
            need(k not in result,'DUPLICATE_JSON_KEY'); result[k]=v
        return result
    def nonfinite(value):
        raise Refusal('NONFINITE_JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=nonfinite)


def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return tuple(p)

def shift(p, a, b):
    return trim(sum(Q(p[k])*comb(k,j)*a**(k-j)*b**j for k in range(j,len(p))) for j in range(len(p)))

def evaluate(p,t):
    return sum(c*t**i for i,c in enumerate(p))

def bezier_power(c):
    n = len(c)-1
    return trim(sum(Q(c[i])*comb(n,k)*comb(k,i)*(-1)**(k-i) for i in range(k+1)) for k in range(n+1))

def rational_sqrt(q):
    if q < 0:
        return None
    a,b = math.isqrt(q.numerator),math.isqrt(q.denominator)
    need(a*a == q.numerator and b*b == q.denominator, 'IRRATIONAL_ROOT_PARTITION_UNSUPPORTED')
    return Q(a,b)

def geometry(req):
    """Exact scalar residual and independently derived rational event partition."""
    case = req.get('case')
    if case == 'circle':
        c,r,y = [rational(req[k]) for k in ('center','radius','height')]
        need(0 <= c <= 1 and 0 < r <= 2 and abs(y) <= 2,'CIRCLE_DOMAIN')
        p = (c*c+y*y-r*r,-2*c,Q(1))
        d = rational_sqrt(r*r-y*y)
        roots = [] if d is None else sorted(set(x for x in (c-d,c+d) if 0 <= x <= 1))
        cuts = sorted(set([Q(0),Q(1),c]+roots))
        order = 2 if d == 0 else 1
        return p,cuts,roots,order
    if case == 'curve':
        r = rational(req['root']); n = req['order']
        need(type(n) is int and 1 <= n <= 3 and 0 <= r <= 1,'CURVE_DOMAIN')
        p = shift((Q(0),)*n+(Q(1),),-r,Q(1))
        return p,sorted(set([Q(0),r,Q(1)])),[r],n
    raise Refusal('UNSUPPORTED_GEOMETRY')

def spline_spec(req):
    s = rational(req['scale'])
    need(0 < s <= 16,'SPLINE_SCALE')
    c = [s,s/3,Q(0),Q(0),Q(0),Q(0),Q(-1)]
    return 3,[0]*4+[1]*3+[2]*4,c

def self_test():
    count = 0
    for n in range(1,4):
        for j in range(17):
            r = Q(j,16)
            p,cuts,roots,order = geometry({'case':'curve','root':str(r),'order':n})
            for k in range(17):
                t = Q(k,16)
                need(evaluate(p,t)==(t-r)**n,'POLYNOMIAL_ORACLE'); count += 1
    for j in range(1,17):
        _,_,c = spline_spec({'scale':str(Q(j,4))})
        for half,controls in enumerate((c[:4],c[3:])):
            p = bezier_power(controls)
            for k in range(17):
                u=Q(k,16)
                expected=sum(comb(3,i)*controls[i]*u**i*(1-u)**(3-i) for i in range(4))
                need(evaluate(p,u)==expected,'BEZIER_ORACLE'); count += 1
    p,_,roots,order = geometry({'case':'circle','center':'1/2','radius':'1/6','height':'0'})
    need(roots==[Q(1,3),Q(2,3)] and order==1 and all(evaluate(p,t)==0 for t in roots),'CIRCLE_ORACLE'); count+=1
    for req in ({'case':'circle','center':'1/2','radius':'1/2','height':'1/3'}, {'case':'curve','root':'1/2','order':4}):
        try:
            geometry(req)
        except Refusal:
            count+=1
        else:
            raise AssertionError('EXPECTED_REFUSAL')
    for value in ('1e999999999','2/4','-0','0.5'):
        try: rational(value)
        except Refusal: count+=1
        else: raise AssertionError('EXPECTED_RATIONAL_REFUSAL')
    try: bounded_json('{"x":1,"x":2}',100)
    except Refusal: count+=1
    else: raise AssertionError('EXPECTED_DUPLICATE_REFUSAL')
    need(not semantic_equal({'verified':True},{'verified':1}),'BOOLEAN_INTEGER_ALIAS'); count+=1
    return {'checks':count,'class':'DETERMINISTIC_MODEL','donor_execution':False}

class Sources:
    def __init__(self, repo, directory):
        self.repo=Path(repo).resolve(); self.dirs={}; self.manifest={}
        for lane,(sha,prefix) in PINS.items():
            need(self.git('rev-parse',sha+'^{commit}').decode().strip()==sha,'COMMIT_PIN_MISMATCH')
            dest=Path(directory)/lane; dest.mkdir(); self.dirs[lane]=dest
            rows=self.git('ls-tree','-r','-z',sha,'--',prefix).split(b'\0')
            blobs={}
            for row in rows:
                if not row: continue
                meta,path=row.split(b'\t',1); mode,kind,blob=meta.decode().split(); path=path.decode()
                if not path.endswith('.py'): continue
                name=path[len(prefix):]
                need(kind=='blob' and mode in ('100644','100755') and '/' not in name and name not in ('','.','..'),'UNEXPECTED_DONOR_PATH')
                data=self.git('cat-file','blob',blob)
                actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
                need(actual==blob,'GIT_BLOB_MISMATCH'); (dest/name).write_bytes(data); blobs[name]=blob
            need(bool(blobs),'EMPTY_DONOR'); self.manifest[lane]={'commit':sha,'blobs':blobs}
    def git(self,*args):
        return subprocess.check_output(['git','--no-replace-objects','-C',str(self.repo),*args],stderr=subprocess.PIPE,timeout=30)
    def run(self,lane,req):
        cmd=[sys.executable,'-I','-B',str(Path(__file__).resolve()),'--worker',lane,str(self.dirs[lane])]
        p=subprocess.run(cmd,input=json.dumps(plain(req)),capture_output=True,text=True,timeout=60,cwd=self.dirs[lane])
        if p.returncode: raise RuntimeError(lane+' worker failed: '+p.stderr[-2000:])
        result=json.loads(p.stdout); need(result.get('status')=='OK',lane+': '+str(result.get('reason')))
        return result['data']


class CoreSources(Sources):
    """Portable six-blob subset. Full donor discovery remains unavailable here."""
    def __init__(self, core_dir, directory):
        self.dirs={}; self.manifest={}; root=Path(core_dir).resolve()
        for lane,pins in CORE_BLOBS.items():
            dest=Path(directory)/lane; dest.mkdir(); self.dirs[lane]=dest
            for name,blob in pins.items():
                path=root/lane/name; need(path.stat().st_size<=100_000,'CORE_BLOB_CAP')
                data=path.read_bytes(); actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
                need(actual==blob,'CORE_BLOB_MISMATCH'); (dest/name).write_bytes(data)
            self.manifest[lane]={'commit':PINS[lane][0],'blobs':pins}


def worker(lane,req):
    if req.get('mode')=='suite':
        import io
        import unittest
        suite=unittest.defaultTestLoader.discover('.',pattern='test_*.py')
        stream=io.StringIO(); r=unittest.TextTestRunner(stream=stream).run(suite)
        return {'tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skips':len(r.skipped),'report':stream.getvalue(),'passed':r.wasSuccessful()}
    if lane=='A1':
        import algebraic_zero as m
        if req.get('mode')=='quadratic':
            s=m.source([-2,0,1]); r=m.quadratic_event(s,1,0,-2)
            need(m.verify_quadratic_event(s,r),'A1_QUADRATIC_REPLAY')
            need(r['result_at_both_roots']=='EXACT_ZERO' and r['multiplicity_at_both']==1 and r['crosses_at_each'],'A1_QUADRATIC_ORACLE')
            need(not m.verify_quadratic_event(s,dict(r,multiplicity_at_both=99)),'A1_FORGERY_ACCEPTED')
            return {'receipt':r,'verified':True}
        p=tuple(map(Q,req['p'])); t=Q(req['t'])
        s=m.source(p) if req.get('mode')!='phase' else m.source([-1],cos=([],),sin=([1],))
        r=m.rational_event(s,t); need(m.verify_rational_event(s,r),'A1_REPLAY')
        need(not m.verify_rational_event(s,dict(r,result='FORGED')),'A1_FORGERY_ACCEPTED')
        return {'receipt':r,'source_hash':m.source_sha(s),'verified':True}
    if lane=='A2':
        import cyclotomic_moments as m
        if req.get('mode')=='spline':
            n,knots,c=spline_spec(req); args=(n,knots,{0:(c,[0]*len(c))},0,Q(1,4))
            a,b,k,h=m.clamped_two_span_bezier(*args); r=m.knot_germ(*args)
            need(m.verify_knot_receipt(*args,r),'A2_KNOT_REPLAY')
            try: m.verify_knot_receipt(*args,dict(r,spline_sha256='0'*64))
            except m.Refusal: pass
            else: raise Refusal('A2_FORGERY_ACCEPTED')
            return {'receipt':r,'span_sources':[m.source_dict(a),m.source_dict(b)],'verified':True}
        p=tuple(map(Q,req['p'])); t=Q(req['t']); phase=req.get('mode')=='phase'
        s=m.source(0,1,0,Q(1,2),{0:([-1],[0]),1:([0],[1])} if phase else {0:(p,[0])})
        r=m.point_germ(s,t); need(m.verify_receipt(s,t,r),'A2_REPLAY')
        try: m.verify_receipt(s,t,dict(r,source_sha256='0'*64))
        except m.Refusal: pass
        else: raise Refusal('A2_FORGERY_ACCEPTED')
        return {'receipt':r,'source':m.source_dict(s),'verified':True}
    if lane=='B1':
        import certificate_algebra as m
        def strict(ps,cs):
            record=plain({'pieces':[p.source() for p in ps],'receipts':[c.record() for c in cs]})
            return m.verify_base(record['pieces'],record['receipts'],m.EvidenceMeter()),record
        def fresh(ps):
            meter=m.EvidenceMeter(); cs=tuple(m.prove(p,meter) for p in ps)
            return strict(ps,cs)
        if req.get('mode')=='benchmark':
            def arm(incremental,count,degree,edits,bits):
                ps=tuple(m.Piece(Q(i),Q(i+1),(Q(1),)) for i in range(count)); state,_=fresh(ps); trace=[]; costs=[0,0,0]
                start=time.perf_counter_ns()
                for k in range(edits):
                    i=k%count; a=Q(k+1,2**bits); coeff=(Q(1),)+(Q(0),)*(degree-2)+(a,-a)
                    t=time.perf_counter_ns(); meter=m.EvidenceMeter()
                    if incremental:
                        changed=m.replace(state,i,coeff,meter); ps,cs=changed.pieces,changed.certs
                    else:
                        ps=list(state.pieces); old=ps[i]; ps[i]=m.Piece(old.left,old.right,coeff); ps=tuple(ps); cs=tuple(m.prove(p,meter) for p in ps)
                    costs[0]+=time.perf_counter_ns()-t; t=time.perf_counter_ns()
                    state,record=strict(ps,cs); costs[1]+=time.perf_counter_ns()-t; t=time.perf_counter_ns()
                    trace.append(digest({'record':record,'events':m.events(state),'epoch':POLICY,'revision':k+1,'parent':trace[-1] if trace else 'initial'})); costs[2]+=time.perf_counter_ns()-t
                return {'total_ms':(time.perf_counter_ns()-start)/1e6,'produce_ms':costs[0]/1e6,'strict_ms':costs[1]/1e6,'provenance_ms':costs[2]/1e6,'trace':trace[-1]}
            rows=[]
            for count,degree,edits,bits in ((8,2,16,4),(32,2,64,8),(16,4,32,12)):
                a=[]; b=[]
                for order in ((False,True),(True,False),(False,True)):
                    for inc in order: (b if inc else a).append(arm(inc,count,degree,edits,bits))
                need(len({x['trace'] for x in a+b})==1,'BENCHMARK_TRACE_MISMATCH')
                rows.append({'pieces':count,'degree':degree,'edits':edits,'denominator_bits':bits,'full':a,'incremental':b,'full_median_ms':statistics.median(x['total_ms'] for x in a),'incremental_median_ms':statistics.median(x['total_ms'] for x in b)})
            return rows
        ps=tuple(m.Piece(Q(x['left']),Q(x['right']),tuple(map(Q,x['coeff']))) for x in req['pieces'])
        state,record=fresh(ps); result=m.events(state)
        for p in ps:
            for i in range(9):
                u=Q(i,8); need(p.at(p.left+(p.right-p.left)*u)==evaluate(p.coeff,u),'B1_VALUE_ORACLE')
        bad=plain(record); bad['receipts'][0]['source_hash']='0'*64
        try: m.verify_base(bad['pieces'],bad['receipts'],m.EvidenceMeter())
        except ValueError: pass
        else: raise Refusal('B1_FORGERY_ACCEPTED')
        out={'events':result,'record':record,'verified':True}
        meter=m.EvidenceMeter(); first=ps[0]; cut=(first.left+first.right)/2
        divided=m.split(state,0,cut,meter); divided,dr=strict(divided.pieces,divided.certs)
        need(m.events(divided)==result,'SPLIT_EVENT_DIVERGENCE')
        reversed_state=m.affine(divided,Q(2),Q(-1),meter); reversed_state,rr=strict(reversed_state.pieces,reversed_state.certs)
        reversed_events=m.events(reversed_state)
        expected=[{'time':str(2-Q(x['time'])),'kind':x['kind'],'left':x['right'],'right':x['left']} for x in reversed(result['isolated_points'])]
        expected_intervals=[[str(2-Q(b)),str(2-Q(a))] for a,b in reversed(result['identity_intervals'])]
        need(reversed_events=={'identity_intervals':expected_intervals,'isolated_points':expected},'AFFINE_EVENT_DIVERGENCE')
        for p in ps:
            for i in range(9):
                t=p.left+(p.right-p.left)*Q(i,8); value=p.at(t)
                d=next(x for x in divided.pieces if x.left<=t<=x.right); r=next(x for x in reversed_state.pieces if x.left<=2-t<=x.right)
                need(d.at(t)==value and r.at(2-t)==value,'TRANSFORM_VALUE_DIVERGENCE')
        out['transforms']={'split_at':str(cut),'split_record':dr,'affine':{'offset':'2','rate':'-1'},'reversed_record':rr,'reversed_events':reversed_events,'transform_checks':meter.transform_checks}
        if 'edit' in req:
            t=time.perf_counter_ns(); i=0; coeff=tuple(map(Q,req['edit'])); meter=m.EvidenceMeter()
            changed=m.replace(state,i,coeff,meter); inc,ir=strict(changed.pieces,changed.certs); inc_ms=(time.perf_counter_ns()-t)/1e6
            t=time.perf_counter_ns(); full,fr=fresh(changed.pieces); full_ms=(time.perf_counter_ns()-t)/1e6
            need(ir==fr and m.events(inc)==m.events(full),'INCREMENTAL_DIVERGENCE')
            out['edit']={'events':m.events(inc),'record':ir,'leaf_checks':meter.full_leaf_checks,'seam_checks':meter.seam_checks,'full_ms':full_ms,'incremental_ms':inc_ms,'reused':len(ps)-1}
        return out
    if lane=='B5':
        import unittest
        import toy_dependency_oracle as m
        import io
        suite=unittest.defaultTestLoader.loadTestsFromModule(m); stream=io.StringIO(); r=unittest.TextTestRunner(stream=stream).run(suite)
        need(r.wasSuccessful(),'B5_FALSIFIER_FAILED')
        return {'tests':r.testsRun,'report':stream.getvalue()}
    raise Refusal('UNKNOWN_LANE')


def synthesis(sources,req):
    t0=time.perf_counter_ns(); need(type(req) is dict,'EXACT_REQUEST_OBJECT_REQUIRED'); case=req.get('case'); evidence={}; pieces=[]
    keys={'circle':{'case','center','radius','height'},'curve':{'case','root','order'},'spline':{'case','scale'}}
    need(type(case) is str and case in keys and set(req)==keys[case],'UNSUPPORTED_REQUEST_GRAMMAR')
    if case=='spline':
        n,knots,c=spline_spec(req); need(c[0]<=8,'SPLINE_EDIT_SCALE_CAP'); evidence['A2']=sources.run('A2',dict(req,mode='spline'))
        spans=evidence['A2']['span_sources']; polys=[bezier_power(c[:4]),bezier_power(c[3:])]
        for i,p in enumerate(polys):
            global_p=tuple(map(Q,spans[i]['terms']['0'][0])); need(shift(global_p,Q(i),Q(1))==p,'SPLINE_COEFFICIENT_LINEAGE')
            need(spans[i]['interval']==[str(i),str(i+1)],'SPLINE_WINDOW_LINEAGE')
            pieces.append({'left':str(i),'right':str(i+1),'coeff':list(map(str,p))})
        a=evidence['A2']['receipt']; need((a['left']['order'],a['right']['order'])==(2,3) and (a['left']['left_sign'],a['right']['right_sign'])==(1,-1),'SPLINE_SIDED_ORACLE')
        new_req=dict(req,scale=str(2*c[0]))
        evidence['A2_edited']=sources.run('A2',dict(new_req,mode='spline'))
        # Only controls 0 and 1 vary; shared knot control 3 remains zero.
        changed=evidence['A2_edited']['span_sources']; new_p=bezier_power([2*x for x in c[:4]])
        need(shift(tuple(map(Q,changed[0]['terms']['0'][0])),Q(0),Q(1))==new_p and changed[1]==spans[1],'SPLINE_EDIT_LINEAGE')
        evidence['dependency_contract']={'left_controls':[0,1,2,3],'right_controls':[3,4,5,6],'changed_controls':[0,1],'global_dependencies':['degree','knots','phase','policy','donor_manifest'],'policy':POLICY,'source_before':digest(req),'source_after':digest(new_req),'scope':'fixed two-span scalar polynomial; full strict readmission after reuse'}
        b_req={'pieces':pieces,'edit':list(map(str,new_p))}
        expected=[('1','CROSS')]
    else:
        p,cuts,roots,order=geometry(req)
        pieces=[{'left':str(a),'right':str(b),'coeff':list(map(str,shift(p,a,b-a)))} for a,b in zip(cuts,cuts[1:])]
        evidence['point_checks']=[]
        for t in roots:
            msg={'p':list(map(str,p)),'t':str(t)}; a=sources.run('A1',msg); b=sources.run('A2',msg)
            need(a['receipt']['result']=='EXACT_ZERO' and b['receipt']['status']=='EXACT_POINT_ZERO' and b['receipt']['order']==order,'POINT_ORACLE_MISMATCH')
            evidence['point_checks'].append({'t':str(t),'A1':a,'A2':b})
        b_req={'pieces':pieces}; expected=[(str(t),'BOUNDARY' if t in (0,1) else 'CROSS' if order%2 else 'TOUCH') for t in roots]
    evidence['B1']=sources.run('B1',b_req); ev=evidence['B1']['events']
    need(not ev['identity_intervals'] and [(x['time'],x['kind']) for x in ev['isolated_points']]==expected,'EVENT_ORACLE_MISMATCH')
    return plain({'schema':POLICY,'classification':'DETERMINISTIC_MODEL','source':req,'source_sha256':digest(req),'donors':sources.manifest,'pieces':pieces,'evidence':evidence,'elapsed_ms':(time.perf_counter_ns()-t0)/1e6,'production_authorized':False,'original_source_certified':False,'producer_admission':'HOLD'})


def semantic_record(record):
    # Lazy import: isolated donor workers do not import the parent-side gate.
    from qualification_gate import semantic_record as project
    return project(record)


def semantic_equal(a,b):
    from qualification_gate import semantic_equal as compare
    return compare(a,b)


def main():
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        lane,path=sys.argv[2:4]; sys.path.insert(0,path)
        try: out={'status':'OK','data':worker(lane,json.load(sys.stdin))}
        except ValueError as e: out={'status':'REFUSED','reason':str(e)}
        print(json.dumps(plain(out))); return
    p=argparse.ArgumentParser(); p.add_argument('--repo',default='.'); p.add_argument('--core-dir'); p.add_argument('--self-test',action='store_true'); p.add_argument('--qualify',action='store_true'); p.add_argument('--serve',action='store_true'); p.add_argument('--case-json',default='{"case":"circle","center":"1/2","radius":"1/6","height":"0"}'); p.add_argument('--out'); p.add_argument('--replay'); p.add_argument('--expected-source'); args=p.parse_args()
    if args.self_test: print(json.dumps(self_test(),indent=2)); return
    with tempfile.TemporaryDirectory(prefix='radi-synthesis-') as d:
        sources=CoreSources(args.core_dir,d) if args.core_dir else Sources(args.repo,d)
        if args.serve:
            from http.server import BaseHTTPRequestHandler, HTTPServer
            from urllib.parse import urlsplit,parse_qs
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    url=urlsplit(self.path)
                    if url.path=='/': body=Path(__file__).with_name('evaluator.html').read_bytes(); ct='text/html; charset=utf-8'
                    elif url.path=='/compute':
                        try:
                            raw=parse_qs(url.query).get('q',[''])[0]; result=synthesis(sources,bounded_json(raw,2048))
                        except (ValueError,TypeError,AttributeError,KeyError,RuntimeError,subprocess.SubprocessError) as e: result={'status':'REFUSED','reason':str(e)}
                        body=json.dumps(result).encode(); ct='application/json'
                    else: self.send_error(404); return
                    self.send_response(200); self.send_header('Content-Type',ct); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
            print('Research evaluator: http://127.0.0.1:8765',flush=True); HTTPServer(('127.0.0.1',8765),Handler).serve_forever(); return
        if args.replay:
            path=Path(args.replay); need(path.stat().st_size<=2_000_000,'REPLAY_FILE_CAP'); old=bounded_json(path.read_text(encoding='utf-8'),2_000_000)
            need(args.expected_source is not None and args.expected_source==old['source_sha256']==digest(old['source']),'EXTERNAL_SOURCE_PIN_REQUIRED')
            result=synthesis(sources,old['source']); need(semantic_equal(old,result),'STALE_OR_FORGED_EXPERIMENT')
            result={'replay':'PASS','source_sha256':args.expected_source,'production_authorized':False}
        elif args.qualify:
            cases=[{'case':'circle','center':'1/2','radius':'1/6','height':y} for y in ('0','1/6','1/3')]+[{'case':'curve','root':r,'order':n} for r in ('0','1/2','1') for n in (1,2,3)]+[{'case':'spline','scale':'1'}]
            results=[synthesis(sources,c) for c in cases]
            for old in results:
                need(semantic_equal(old,synthesis(sources,old['source'])),'QUALIFICATION_SEMANTIC_REPLAY_MISMATCH')
            phase={'mode':'phase','p':['0'],'t':'1/2'}; a=sources.run('A1',phase); b=sources.run('A2',phase)
            need(a['receipt']['result']=='EXACT_ZERO' and b['receipt']['order']==2,'PHASE_SCALE_ORACLE')
            result={'self_test':self_test(),'cases':results,'phase':{'A1':a,'A2':b,'basis_conversion':'A1 pi rate 1 = A2 2pi rate 1/2'},'quadratic':sources.run('A1',{'mode':'quadratic'}),'B5':sources.run('B5',{}),'benchmark':sources.run('B1',{'mode':'benchmark'}),'donor_suites':{'status':'NOT_RUN_CORE_SUBSET'} if args.core_dir else {lane:sources.run(lane,{'mode':'suite'}) for lane in ('A1','A2','B1','B5')},'production_authorized':False}
            from qualification_gate import suite_gate
            result['semantic_replays']={'passed':len(results),'total':len(cases)}
            result['qualification']=suite_gate(result['donor_suites'],core_subset=bool(args.core_dir))
        else: result=synthesis(sources,bounded_json(args.case_json,2048))
        out=json.dumps(plain(result),indent=2)
        if args.out: Path(args.out).write_text(out+'\n',encoding='utf-8')
        else: print(out)
        # Preserve the failing report before signalling failure to callers/CI.
        if args.qualify and result['qualification']['status']=='FAIL':
            raise SystemExit(1)

if __name__=='__main__':
    main()
