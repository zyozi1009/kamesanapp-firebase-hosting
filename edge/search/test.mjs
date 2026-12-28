import { lookup } from './lookup.mjs';
import worker from './worker.mjs';
import { readFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
const live=process.argv.includes('--live');
const base=live?'https://holiday-alarm-places.ike147359.workers.dev':'https://test.invalid';
const read=async file=>new Uint8Array(await readFile('assets/'+file));
const env={INDEX:{fetch:async u=>new Response(await read(new URL(u).pathname.slice(1)))}};
async function send(req){
 return live?fetch(req,{redirect:'error',signal:AbortSignal.timeout(12000)}):worker.fetch(req,env);
}
function request(cc,q){
 const body=JSON.stringify({cc,q});
 return new Request(base+'/v1/places',{method:'POST',body,headers:{'content-type':'application/json','content-length':String(Buffer.byteLength(body))}});
}
const tests=[
 ['JP','ディズニー','東京ディズニーランド','東京ディズニーシー'],
 ['JP','でぃずにー','東京ディズニーランド','東京ディズニーシー'],
 ['JP','Disney','東京ディズニーランド','東京ディズニーシー'],
 ['JP','ＵＳＪ','ユニバーサル・スタジオ・ジャパン'],
 ['JP','東京スカイ','東京スカイツリー'],['JP','イオンモール幕張','イオンモール幕張新都心'],
 ['JP','東京','東京都'],['TW','Taipei 101','Taipei 101'],['JP','서울','서울특별시'],
 ['JP','Sydney Opera','Sydney Opera House'],['FR','Eiffel'],['JP','Big Ben','Big Ben'],
 ['US','New York City','New York City'],['BR','São Paulo','São Paulo'],['JP','Sydney','Sydney'],
 ['TH','Bangkok','Bangkok'],['DE','Berlin','Berlin'],['JP','テスト存在しない12345'],['JP','あ']
];
async function verify(){
 assert.equal((await send(new Request(base+'/0000.idx'))).status,404);
 assert.equal((await send(request('..','bad'))).status,400);
 for(const [cc,q,...names] of tests){
  const response=await send(request(cc,q));
  assert.equal(response.status,200,q);
  const {results,credit}=await response.json();
  assert.match(credit,/GeoNames.*Wikidata/);
  assert.ok(results.length<=10);
  const list=results.map(p=>p.name);
  console.log(cc,q,list.slice(0,3).join(' / '));
  for(const name of names) assert.ok(list.includes(name),q+': '+list.join(', '));
  if(q==='Eiffel')assert.equal(results.filter(p=>Math.abs(p.lat-48.8583)<.0002 && Math.abs(p.lon-2.2945)<.0002).length,1);
  if(q==='ディズニー')assert.ok(results.some(p=>p.name==='東京ディズニーランド'&&Math.abs(p.lat-35.63)<.01&&Math.abs(p.lon-139.88)<.02));
  if(q==='あ'||q==='テスト存在しない12345')assert.equal(list.length,0);
  if(!live)assert.deepEqual(results,await lookup(cc,q,read));
 }
}
for(const delay of (live?[0,8000,20000,35000]:[0])){
 if(delay)await new Promise(resolve=>setTimeout(resolve,delay));
 try{await verify();break;}catch(e){if(!live||delay===35000)throw e;console.warn('Retrying deployed version');}
}
