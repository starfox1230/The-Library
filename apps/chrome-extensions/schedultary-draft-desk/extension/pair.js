import {sameDayConflict,holidayLimitBlocks} from './engine.js';
export function canPair(p,rule,held,x){
 if(held.some(a=>a.date===x.date&&(a.kind===x.kind||sameDayConflict(p,x.date,a.kind,x.kind))))return false;
 return !holidayLimitBlocks(p,rule,held,x);
}
