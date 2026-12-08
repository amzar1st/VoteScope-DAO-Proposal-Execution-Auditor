import {createClient} from 'genlayer-js';
import {studionet} from 'genlayer-js/chains';
import fs from 'node:fs';
const c=createClient({chain:studionet});
try{console.log(JSON.stringify(await c.getContractSchemaForCode(fs.readFileSync('contracts/votescope.py','utf8'))));}catch(e){console.log(e.message);}
