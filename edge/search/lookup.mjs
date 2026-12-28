// Global, bounded UTF-8 lookup. Only the chosen shard is read.
// All underlying records: GeoNames CC BY 4.0 and Wikidata CC0.
const enc = new TextEncoder(), dec = new TextDecoder();
function hash(bytes) {
  let h = 2166136261;
  for (const v of bytes) h = Math.imul(h ^ v, 16777619);
  return (h >>> 0) % 4096;
}
function cmp(b, start, key) {
  for (let i=0; i<key.length; i++) {
    const d = (b[start+i] ?? -1) - key[i];
    if (d!==0) return d;
  }
  return 0;
}
function lower(b,key) {
  let a=0,z=b.length;
  while (a<z) {
    const mid=(a+z)>>>1;
    const start=mid===0?0:b.lastIndexOf(10,mid-1)+1;
    if (cmp(b,start,key)<0) a=b.indexOf(10,mid)+1;
    else z=start;
  }
  return a;
}
const fold = text => text.normalize("NFKC").toLowerCase().replace(/[ァ-ヶ]/g, c=>String.fromCharCode(c.charCodeAt(0)-96)).replace(/[^\p{L}\p{N}\p{M}]/gu,"");
export async function lookup(cc, q, read) {
  const word=fold(q), chars=Array.from(word);
  if (!/^[A-Z]{2}$/.test(cc) || chars.length<2 || chars.length>64) return [];
  const shard=hash(enc.encode(chars.slice(0,4).join('')));
  const b=await read(String(shard).padStart(4,'0')+'.idx');
  const byteLength=enc.encode(word).length;
  const key=enc.encode(word+(chars.length<4?'\t':''));
  const out=[];
  let pos=lower(b,key);
  for (let n=0; n<128 && pos<b.length && cmp(b,pos,key)===0; n++) {
    const tab=b.indexOf(9,pos), end=b.indexOf(10,tab);
    if (tab<0 || end<=tab+3) throw Error('Invalid index');
    const [name,country,area,lat,lon]=JSON.parse(dec.decode(b.subarray(tab+3,end)));
    const exact=tab-pos===byteLength && b[tab+1]===48;
    const rank=(exact?0:b[tab+1]===50?18:12)+(b[tab+2]-48)+(country===cc?0:exact?4:11);
    out.push({name,country,area,lat,lon,rank});
    pos=end+1;
  }
  const results=[];
  out.sort((a,b)=>a.rank-b.rank || a.name.length-b.name.length);
  for(const {rank,...item} of out) {
    if (results.some(p=>{
      const d=p.name===item.name ? .005 : .00015;
      return Math.abs(p.lat-item.lat)<d && Math.abs(p.lon-item.lon)<d;
    }))continue;
    results.push(item);
    if(results.length===10)break;
  }
  return results;
}
