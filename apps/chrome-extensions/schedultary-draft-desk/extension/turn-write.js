import {sheetConfig,parseRows} from './sheet-feed.js';
import {fileScope,apiOrigin,checkTurn} from './turn-rules.js';
const kinds=['day','neuro','us'];
export function parseGrid(p,result){
 const c=sheetConfig(p);if(!/^[\p{L}][\p{L} .'-]{0,60}$/u.test(c.claimName||''))throw Error('No confirmed assignee spelling is configured.');
 const board={};
 for(const kind of kinds){
 const sheet=result.sheets?.find(x=>x.properties?.sheetId===c.tabs[kind]);
 if(!sheet||sheet.properties.title!==c.tabNames?.[kind])throw Error('A draft tab changed. Nothing was written.');
 const grid=sheet.data?.[0];if(!grid||grid.startRow||grid.startColumn)throw Error('Could not verify the draft grid.');
 const rows=grid.rowData||[], displayed=rows.map(r=>(r.values||[]).map(v=>v.formattedValue??''));
 const typed=parseRows(displayed,kind,c,p.ownerName);
 for(const [id,v] of Object.entries(typed)){
 const cell=rows[v.row-1]?.values?.[3];
 board[id]={...v,empty:v.empty&&!Object.keys(cell?.userEnteredValue||{}).length,validation:cell?.dataValidation};
 }}
 return board;
}

export function writeBatch(c,picks){
 return {requests:picks.map(x=>({updateCells:{
 range:{sheetId:c.tabs[x.kind],startRowIndex:x.row-1,endRowIndex:x.row,startColumnIndex:3,endColumnIndex:4},
 fields:'userEnteredValue',rows:[{values:[{userEnteredValue:{stringValue:c.claimName}}]}]
 }}))};
}
export async function googleSheetClient(p,token,fetcher=fetch){
 const c=sheetConfig(p),url='https://sheets.googleapis.com/v4/spreadsheets/'+c.id;
 const post=async(path,body)=>{
 let r;try{r=await fetcher(url+path,{method:'POST',credentials:'omit',redirect:'error',cache:'no-store',
 headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(9000)});}
 catch{throw Error('Could not reach Google Sheets.');}
 if(r.status===401||r.status===403)throw Error('Google did not grant this extension access to the configured workbook. Check the file grant and editing rights.');
 if(!r.ok)throw Error('Google Sheets returned HTTP '+r.status+'.');
 return r.json();
 };
 return {
 read:async()=>parseGrid(p,await post(':getByDataFilter?fields=sheets(properties(sheetId,title),data(startRow,startColumn,rowData(values(formattedValue,userEnteredValue,dataValidation))))',{includeGridData:true,
 dataFilters:kinds.map(k=>({gridRange:{sheetId:c.tabs[k],startRowIndex:0,endRowIndex:420,startColumnIndex:0,endColumnIndex:5}}))})),
 write:rows=>post(':batchUpdate',writeBatch(c,rows))
 };
}
export async function verifiedApply(p,rule,choices,client,record){
 // The read and write are separate API calls. Only use on your own draft turn.
 const selected=checkTurn(p,rule,await client.read(),choices);
 await record('sending',selected);
 try{
 await client.write(selected);
 const now=await client.read();
 if(selected.some(x=>now[x.id]?.status!=='mine'||now[x.id]?.row!==x.row))throw Error('Could not verify all edited cells.');
 await record('verified',selected);
 return {ok:true,count:selected.length};
 }catch{
 return {ok:false,message:'Could not verify the write. Check the linked cells in Google Sheets before doing anything else. Draft Desk will not retry this round.'};
 }
}

export function oauthConfigured(){
 const v=chrome.runtime.getManifest().oauth2;
 return !!v?.client_id&&v.scopes?.length===1&&v.scopes[0]===fileScope;
}
export async function getFileToken(interactive){
 if(!oauthConfigured())throw Error('A Google OAuth client with file-only access is not configured.');
 if(!chrome.identity)throw Error('Connect Google Sheets first.');
 const token=await chrome.identity.getAuthToken({interactive,enableGranularPermissions:true,scopes:[fileScope]});
 if(!token?.token||!token.grantedScopes?.includes(fileScope)||token.grantedScopes.some(x=>x!==fileScope))throw Error('Google did not return file-only authorization.');
 return token.token;
}
export {apiOrigin};
