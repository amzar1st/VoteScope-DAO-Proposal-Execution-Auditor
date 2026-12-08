export function classify(tx) {
  const status=String(tx?.status||'').toUpperCase();
  const result=tx?.execution_result ?? tx?.consensus_data?.leader_receipt?.execution_result;
  const text=typeof result==='object'?JSON.stringify(result):String(result||'');
  if(/REVERT|ERROR|FAIL|UNDETERMINED|CANCELED|CANCELLED/.test(status)||/ERROR|REVERT|FAIL/.test(text.toUpperCase())) return 'failed';
  if(status==='FINALIZED') return 'finalized';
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
