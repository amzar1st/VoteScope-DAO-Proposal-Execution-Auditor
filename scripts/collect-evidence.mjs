import {createClient} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
import {classify} from '../frontend/lifecycle.js';
import {deployment} from '../frontend/config.js';
import fs from 'node:fs';
const c=createClient({chain:studionet});
const hashes=JSON.parse(fs.readFileSync('docs/transaction-hashes.json'));
const transactions=[];
for(const generation of ['current','legacy'])for(const hash of hashes[generation]){
 const t=await c.getTransaction({hash});transactions.push({generation,hash,from:t.from_address,to:t.to_address,status:t.status,status_name:t.statusName,execution:t.txExecutionResultName,consensus_result:t.result_name,decision:t.consensus_history?.latestDecision?.status,lifecycle:t.lifecycle,classification:classify(t),execution_mode:t.execution_mode,leader_only:t.leader_only,created_at:t.created_at,votes:t.consensus_data?.votes});
}
const records=JSON.parse(await c.readContract({address:deployment.address,functionName:'list_proposals',args:[]}));
fs.writeFileSync('docs/verified-transactions.json',JSON.stringify({checked_at:new Date().toISOString(),chain_id:61999,address:deployment.address,transactions},null,2));
fs.writeFileSync('docs/onchain-state.json',JSON.stringify(records,null,2));
console.log(JSON.stringify(records.map(p=>({id:p.id,outcome:p.revisions.at(-1)?.outcome,rows:p.revisions.at(-1)?.findings,challenges:p.challenges.length,finalized:p.finalized})),null,2));
