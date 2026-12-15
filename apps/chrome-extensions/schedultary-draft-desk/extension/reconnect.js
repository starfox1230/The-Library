// A reloaded MV3 extension can leave an already-open /drafts page without
// its content script. Reattach only to that page, without navigating it.
const attempts=new Map();
export async function readDraftTab(tab,config){
 const read=()=>chrome.tabs.sendMessage(tab.id,{type:'scan',config},{frameId:0});
 try{return await read()}catch(error){
 if(!/^https:\/\/schedultary\.com\/drafts(?:[/?#]|$)/.test(tab.url||'')||
 !/receiving end does not exist|could not establish connection/i.test(error.message))throw error;
 if(Date.now()-(attempts.get(tab.id)||0)<15000)throw error;
 attempts.set(tab.id,Date.now());
 await chrome.scripting.executeScript({target:{tabId:tab.id},files:['reader.js']});
 return read();
 }
}
