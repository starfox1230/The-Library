export function turnAction(feed,round){
 return feed?.activeTurn===round?{action:'finish',label:'Finish my turn'}:
 feed?.finishedTurn===round?{action:'next',label:'Start my next turn'}:{action:'start',label:'Start my turn'};
}
