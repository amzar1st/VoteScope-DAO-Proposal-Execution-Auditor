import json
import pytest
from gltest.direct import VMContext, deploy_contract, create_address

SOURCE='https://raw.githubusercontent.com/dao/governance/'+'a'*40+'/proposal.json'
DOC='https://raw.githubusercontent.com/dao/governance/'+'b'*40+'/report.md'
QUOTE='Publish a public report covering the treasury working group.'
BODY='Approved mandate. '+QUOTE+' The group may also host an optional call.'
COMMITMENTS=[{'id':'report','text':'Publish the treasury report','kind':'REQUIRED','quote':QUOTE,'recipient':'','amount_wei':''}]

@pytest.fixture
def env():
    vm=VMContext()
    vm.sender=create_address('owner')
    vm.warp('2026-12-08T10:00:00Z')
    with vm.activate():
        c=deploy_contract('contracts/votescope.py',vm)
        vm.mock_web(SOURCE,{'status':200,'body':json.dumps({'schema':'votescope.proposal.v1','approved':True,'approval_url':'https://example.org/vote/1','body':BODY})})
        vm.mock_web(DOC,{'status':200,'body':'The public treasury working group report is now published.'})
        vm.mock_llm('You are a governance scope auditor',json.dumps({'valid':True}))
        yield vm,c

def register(c,**overrides):
    args=dict(proposal_id='proposal-1',title='Treasury report',source_url=SOURCE,commitments_json=json.dumps(COMMITMENTS),challenge_seconds=60)
    args.update(overrides)
    c.register_proposal(**args)

def audit(vm,c,status='FULFILLED',quote='The public treasury working group report'):
    vm.mock_llm('You audit DAO execution',json.dumps({'findings':[{'id':'report','status':status,'evidence_index':0,'quote':quote,'reason':'The report directly documents the required deliverable.'}]}))
    c.audit_execution('proposal-1',json.dumps([{'commitment_id':'report','url':DOC,'transaction_hash':''}]))

def test_register_freezes_source(env):
    vm,c=env; register(c)
    p=json.loads(c.get_proposal('proposal-1'))
    assert p['source_body']==BODY and len(p['source_sha256'])==64
    assert p['approval_status']=='PUBLISHER_ATTESTED'
    assert len(json.loads(c.list_proposals()))==1

def test_duplicate_proposal_rejected(env):
    vm,c=env; register(c)
    with pytest.raises(Exception,match='already registered'):register(c)

@pytest.mark.parametrize('url',['http://localhost/a','https://example.com/a','https://raw.githubusercontent.com/a/b/main/x','https://raw.githubusercontent.com/a/b/'+'a'*40+'/../x'])
def test_unpinned_or_private_source_rejected(env,url):
    _,c=env
    with pytest.raises(Exception):register(c,source_url=url)

def test_fabricated_source_quote_rejected(env):
    _,c=env
    rows=[dict(COMMITMENTS[0],quote='This obligation was invented.')]
    with pytest.raises(Exception,match='quote absent'):register(c,commitments_json=json.dumps(rows))

def test_invalid_window_rejected(env):
    _,c=env
    with pytest.raises(Exception,match='Challenge window'):register(c,challenge_seconds=0)

@pytest.mark.parametrize('status,result',[('FULFILLED','WITHIN_MANDATE'),('PARTIAL','PARTIAL_EXECUTION'),('DEVIATED','OUTSIDE_MANDATE'),('UNKNOWN','INSUFFICIENT_EVIDENCE')])
def test_audit_outcomes(env,status,result):
    vm,c=env;register(c);audit(vm,c,status)
    p=json.loads(c.get_proposal('proposal-1'))
    assert p['revisions'][0]['outcome']==result
    assert len(p['revisions'][0]['document_sha256'][0])==64

def test_nonowner_cannot_audit(env):
    vm,c=env;register(c);vm.sender=create_address('member')
    with pytest.raises(Exception,match='Only registrar'):audit(vm,c)

def test_ungrounded_citation_rejected(env):
    vm,c=env;register(c)
    with pytest.raises(Exception,match='Ungrounded'):audit(vm,c,quote='A fabricated quotation that is absent')
    assert json.loads(c.get_proposal('proposal-1'))['revisions']==[]

def test_early_finalization_rejected(env):
    vm,c=env;register(c);audit(vm,c)
    with pytest.raises(Exception,match='still open'):c.finalize('proposal-1')

def test_finalize_after_deadline(env):
    vm,c=env;register(c);audit(vm,c)
    vm.warp('2026-12-08T10:01:01Z');c.finalize('proposal-1')
    assert json.loads(c.get_proposal('proposal-1'))['finalized']
    with pytest.raises(Exception,match='finalized'):audit(vm,c)

def test_challenge_blocks_finalization(env):
    vm,c=env;register(c);audit(vm,c)
    vm.sender=create_address('member');c.challenge('proposal-1',1,'The published report omits a required section.',DOC)
    vm.warp('2026-12-08T10:01:01Z')
    with pytest.raises(Exception,match='Challenged'):c.finalize('proposal-1')

def test_stale_challenge_rejected(env):
    vm,c=env;register(c);audit(vm,c)
    with pytest.raises(Exception,match='Stale'):c.challenge('proposal-1',2,'Wrong revision reference.',DOC)

def test_duplicate_challenge_rejected(env):
    vm,c=env;register(c);audit(vm,c)
    c.challenge('proposal-1',1,'Evidence contradicts this conclusion.',DOC)
    with pytest.raises(Exception,match='One challenge'):c.challenge('proposal-1',1,'Another objection on same revision.',DOC)

def test_independent_validator_accepts_agreeing_findings(env):
    vm,c=env;register(c);audit(vm,c)
    assert vm.run_validator() is True

def test_independent_validator_rejects_forged_fulfillment(env):
    vm,c=env;register(c);audit(vm,c,'UNKNOWN')
    forged=[{'id':'report','status':'FULFILLED','evidence_index':0,'quote':'The public treasury working group report','reason':'Forged leader status'}]
    assert vm.run_validator(leader_result=forged) is False

@pytest.mark.parametrize('to,value,receipt,expected',[
    ('0x'+'1'*40,'0xde0b6b3a7640000',{'status':'0x1','blockNumber':'0x123'},'WITHIN_MANDATE'),
    ('0x'+'2'*40,'0xde0b6b3a7640000',{'status':'0x1','blockNumber':'0x123'},'OUTSIDE_MANDATE'),
    ('0x'+'1'*40,'0x1',{'status':'0x1','blockNumber':'0x123'},'OUTSIDE_MANDATE'),
    ('0x'+'1'*40,'0xde0b6b3a7640000',{'status':'0x0','blockNumber':'0x123'},'INSUFFICIENT_EVIDENCE'),
    ('0x'+'1'*40,'0xde0b6b3a7640000',None,'INSUFFICIENT_EVIDENCE'),
])
def test_native_eth_checks_use_rpc_fields(env,monkeypatch,to,value,receipt,expected):
    from types import SimpleNamespace
    import genlayer.gl as gl
    vm,c=env
    source=SOURCE.replace('proposal.json','payment.json')
    quote='Pay exactly 1 ETH to 0x'+'1'*40+'.'
    vm.mock_web(source,{'status':200,'body':json.dumps({'schema':'votescope.proposal.v1','approved':True,'approval_url':'https://example.org/vote/2','body':quote})})
    rows=[dict(COMMITMENTS[0],quote=quote,recipient='0x'+'1'*40,amount_wei='1000000000000000000')]
    register(c,source_url=source,commitments_json=json.dumps(rows))
    vm.mock_llm('You audit DAO execution',json.dumps({'findings':[{'id':'report','status':'UNKNOWN','evidence_index':-1,'quote':'','reason':'Transaction-only evidence is checked deterministically.'}]}))
    def rpc(url,**kwargs):
        assert url=='https://ethereum-rpc.publicnode.com'
        method=json.loads(kwargs['body'])['method']
        result={'to':to,'value':value} if method=='eth_getTransactionByHash' else receipt
        return SimpleNamespace(body=json.dumps({'result':result}).encode())
    monkeypatch.setattr(gl.nondet.web,'request',rpc)
    c.audit_execution('proposal-1',json.dumps([{'commitment_id':'report','url':'','transaction_hash':'0x'+'a'*64}]))
    p=json.loads(c.get_proposal('proposal-1'))
    assert p['revisions'][-1]['outcome']==expected
