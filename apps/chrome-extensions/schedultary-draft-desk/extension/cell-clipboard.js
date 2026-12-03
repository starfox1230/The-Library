// Start from the click handler and finish copying before Sheets takes focus.
export async function copyAssignee(name){
 try{
 await navigator.clipboard.writeText(name);
 return true;
 }catch{return false}
}

export function bindCellLink(link,name,open){
 link.onclick=e=>{
 if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey){void copyAssignee(name);return}
 e.preventDefault();return open();
 };
 link.onauxclick=e=>{if(e.button===1)void copyAssignee(name)};
}
