export function classify(tx) {
  const names=['UNINITIALIZED','PENDING','PROPOSING','COMMITTING','REVEALING','ACCEPTED','UNDETERMINED','FINALIZED','CANCELED','APPEAL_REVEALING','APPEAL_COMMITTING','VALIDATORS_TIMEOUT','LEADER_TIMEOUT','LEADER_REVEALING'];
  const decision=String(tx?.lifecycle?.outcome||tx?.consensus_history?.latestDecision?.status||tx?.result_name||'').toUpperCase();
  if(/UNDETERMINED|DISAGREE|CANCEL|TIMEOUT|VIOLATION/.test(decision)) return 'failed';
  if(typeof tx?.result==='number' && tx.result>1) return 'failed';
  const status=String(typeof tx?.status==='number'?names[tx.status]:tx?.status||'').toUpperCase();
  const result=tx?.txExecutionResultName ?? (typeof tx?.txExecutionResult==='number'?['NOT_VOTED','SUCCESS','ERROR','TIMEOUT','NONDET_DISAGREE','DETERMINISTIC_VIOLATION'][tx.txExecutionResult]:undefined) ?? tx?.execution_result ?? tx?.consensus_data?.leader_receipt?.execution_result;
  const text=typeof result==='object'?JSON.stringify(result):String(result||'');
  if(/REVERT|ERROR|FAIL|UNDETERMINED|CANCELED|CANCELLED/.test(status)||/ERROR|REVERT|FAIL/.test(text.toUpperCase())) return 'failed';
  if(status==='FINALIZED') {
    const accepted=tx?.result===1 || /ACCEPTED|SUCCESS/.test(decision);
    const executed=tx?.txExecutionResult===1 || /SUCCESS|FINISHED_WITH_RETURN/.test(text.toUpperCase());
    return accepted && executed ? 'finalized' : 'pending';
  }
  if(status==='ACCEPTED') return 'accepted';
  return 'pending';
}
export async function monitor(client,hash,onUpdate,{attempts=120,delay=2500,sleep=ms=>new Promise(r=>setTimeout(r,ms))}={}) {
  let last;
  for(let i=0;i<attempts;i++) {
    last=await client.getTransaction({hash});
    const state=classify(last);onUpdate(state,last);
    if(state==='failed') throw new Error('Transaction failed or was undetermined. Inspect the Studio receipt; no successful audit is assumed.');
    if(state==='finalized') return last;
    await sleep(delay);
  }
  throw new Error('Still awaiting finality. Transaction hash saved; resume tracking without resubmitting.');
}
export function pinned(url) {return /^https:\/\/raw\.githubusercontent\.com\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\/[a-f0-9]{40}\/[A-Za-z0-9_./-]+$/.test(url)&&!url.includes('/../');}
export const escapeHtml=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function reviewState(p,time=Math.floor(Date.now()/1000)){
 const r=p.revisions?.at(-1);
 const challenged=!!r && p.challenges.some(c=>c.revision===r.number);
 return {canAudit:!p.finalized&&(!r||time<r.challenge_deadline),canChallenge:!p.finalized&&!!r&&time<r.challenge_deadline,canFinalize:!p.finalized&&!!r&&time>=r.challenge_deadline&&!challenged,challenged};
}
