import {createClient} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
const client=createClient({chain:studionet});
for(const method of ['eth_chainId','eth_accounts']) {try {console.log(method,await client.request({method}));}catch(e){console.log(method,e.shortMessage||e.message)}}
