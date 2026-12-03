// Viewport only: preserve the current Google account/document URL and leave cell values untouched.
(()=>{
 const workbook=location.pathname.match(/^\/spreadsheets\/(?:u\/\d+\/)?d\/([\w-]+)(?:\/u\/\d+)?\/edit\/?$/)?.[1];
 if(!workbook)return;
 const selected=()=>document.getElementById('t-name-box')?.value?.trim().toUpperCase();
 const visible=e=>e?.getClientRects().length&&getComputedStyle(e).visibility==='visible';
 const onSheet=m=>visible(document.getElementById(m.gid+'-grid-container'))&&
 (!m.tab||document.querySelector('.docs-sheet-active-tab .docs-sheet-tab-name')?.textContent.trim()===m.tab);
 const onCell=m=>onSheet(m)&&selected()===m.cell;
 const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 async function waitFor(test,maxMs){
 const until=performance.now()+maxMs;
 while(performance.now()<until){if(test())return true;await pause(50)}
 return !!test();
 }
 function align(m){
 const left=()=>{
 if(!onCell(m))return;
 const bar=document.getElementById(m.gid+'-grid-container')?.querySelector('.native-scrollbar-x');
 if(bar)bar.scrollLeft=0;
 };
 left();setTimeout(left,150);
 }
 async function jump(m){
 if(!onSheet(m)){
 const label=[...document.querySelectorAll('.docs-sheet-tab .docs-sheet-tab-name')].find(n=>n.textContent.trim()===m.tab&&visible(n));
 if(!label)return false;
 // Let Sheets perform its own switch, which keeps the query parameter and active grid in sync.
 label.click();
 if(!await waitFor(()=>onSheet(m),850))return false;
 }
 const hash='#gid='+m.gid+'&range='+m.cell;
 if(location.hash!==hash||!onCell(m)){
 if(location.hash===hash)history.replaceState(history.state,'','#gid='+m.gid);
 location.hash=hash;
 if(!await waitFor(()=>onCell(m),1000))return false;
 }
 align(m);return true;
 }
 chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(s.id!==chrome.runtime.id||m?.workbook!==workbook)return;
 if(m.type==='sheet-nav-find'){reply(location.href);return}
 if(!['sheet-nav-go','sheet-nav-confirm'].includes(m.type)||!/^\d+$/.test(m.gid)||!/^D[1-9]\d{0,2}$/.test(m.cell))return;
 if(m.type==='sheet-nav-confirm'){
 if(!onCell(m)){reply(false);return}
 align(m);reply(true);return;
 }
 jump(m).then(reply,()=>reply(false));return true;
 });
})();
