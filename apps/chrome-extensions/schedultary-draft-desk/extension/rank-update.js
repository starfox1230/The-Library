import {kinds} from './engine.js';

// Upgrade untouched defaults. For a hand-edited category, retain the user's
// relative order and parked dates; insert newly introduced favorites only.
export function revisedDesk(p,desk){
 if(!desk||!p.rankRevision||desk.rankRevision===p.rankRevision)return null;
 const rank={};
 for(const k of kinds){
 const prior=p.priorRank?.[k],next=p.rank[k],current=desk.rank?.[k];
 if(!current||JSON.stringify(current)===JSON.stringify(prior)){rank[k]=[...next];continue}
 const merged=[...current];
 for(const [index,d] of next.entries())if(prior&&!prior.includes(d)&&!merged.includes(d)){
 const anchor=next.slice(index+1).find(v=>merged.includes(v));merged.splice(anchor?merged.indexOf(anchor):merged.length,0,d);
 }
 rank[k]=merged;
 }
 return {...desk,rank,rankRevision:p.rankRevision};
}
