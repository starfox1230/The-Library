// Viewport only: preserve the current Google account/document URL and leave cell values untouched.
(()=>{
 const workbook=location.pathname.match(/^\/spreadsheets\/(?:u\/\d+\/)?d\/([\w-]+)(?:\/u\/\d+)?\/edit\/?$/)?.[1];
 if(!workbook)return;
 let pending=0;
 const selected=()=>document.getElementById('t-name-box')?.value?.trim().toUpperCase();
 function align(hash,cell){
 const run=++pending,until=performance.now()+2000;
 let seenAt;
 function frame(now){
 if(run!==pending||now>=until||location.hash!==hash)return;
 if(selected()===cell){
 const bar=[...document.querySelectorAll('.grid-container .native-scrollbar-x')].find(n=>n.getClientRects().length&&n.clientWidth>0);
 if(bar){bar.scrollLeft=0;seenAt??=now}
 if(seenAt!=null&&now-seenAt>180)return;
 }
 requestAnimationFrame(frame);
 }
 requestAnimationFrame(frame);
 }
 chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(s.id!==chrome.runtime.id||m?.workbook!==workbook)return;
 if(m.type==='sheet-nav-find'){reply(true);return}
 if(!['sheet-nav-go','sheet-nav-align'].includes(m.type)||!/^\d+$/.test(m.gid)||!/^D[1-9]\d{0,2}$/.test(m.cell))return;
 const hash='#gid='+m.gid+'&range='+m.cell;
 if(m.type==='sheet-nav-align'){if(location.hash===hash)align(hash,m.cell);reply(true);return}
 if(location.hash===hash&&selected()!==m.cell){
 // Re-trigger Sheets if it kept the same fragment after the user moved the selection.
 history.replaceState(history.state,'','#gid='+m.gid);
 }
 if(location.hash!==hash)location.hash=hash;
 align(hash,m.cell);
 reply(true);
 });
})();
