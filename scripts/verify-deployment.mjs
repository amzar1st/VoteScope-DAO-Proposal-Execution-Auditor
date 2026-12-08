import {createClient} from 'genlayer-js';import {studionet} from 'genlayer-js/chains';import {deployment} from '../frontend/config.js';import {classify} from '../frontend/lifecycle.js';import fs from 'node:fs';import crypto from 'node:crypto';
const c=createClient({chain:studionet});const hash=JSON.parse(fs.readFileSync('docs/transaction-hashes.json')).current[0];
const tx=await c.getTransaction({hash});
if(classify(tx)!=='finalized')throw Error('Deployment has not finalized successfully');
const onchain=await c.getContractCode(deployment.address);const local=fs.readFileSync('contracts/votescope.py','utf8');
if(onchain!==local)throw Error('Deployed code differs from local source');
const result={address:deployment.address,chainId:61999,network:'Studionet',transaction_hash:hash,source_sha256:crypto.createHash('sha256').update(local).digest('hex'),source_matches_chain:true,classification:classify(tx),checked_at:new Date().toISOString()};
fs.writeFileSync('docs/deployment.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
