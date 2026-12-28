import {lookup} from './lookup.mjs';

const credit='Derived from GeoNames (https://www.geonames.org, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/) and Wikidata (CC0). Filtered, normalized, coordinates rounded.';
const headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
const reject=status=>new Response(null,{status,headers});
export default {
  async fetch(request,env){
    const url=new URL(request.url);
    if(request.method!=='POST'||url.pathname!=='/v1/places'||url.search)return reject(404);
    const size=Number(request.headers.get('content-length'));
    if(!(size>0 && size<=1024))return reject(413);
    if(request.headers.get('content-type')?.split(';')[0]!=='application/json')return reject(415);
    const query=await request.json().catch(()=>null);
    if(!query || typeof query.cc!=='string' || !/^[A-Z]{2}$/.test(query.cc) ||
        typeof query.q!=='string' || query.q.length>128)return reject(400);
    try {
      const results=await lookup(query.cc,query.q,async name=>{
        const res=await env.INDEX.fetch(new URL('/'+name,url).href);
        if(!res.ok)throw Error('Index unavailable');
        return new Uint8Array(await res.arrayBuffer());
      });
      return Response.json({results,credit},{headers});
    } catch {
      return reject(503);
    }
  }
}
