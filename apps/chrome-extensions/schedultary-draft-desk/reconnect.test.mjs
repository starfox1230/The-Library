import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readDraftTab} from './extension/reconnect.js';
test('reconnects only a disconnected draft, with no tab navigation',async()=>{
 const old=globalThis.chrome;
 let connected=false,injections=0;
 globalThis.chrome={tabs:{async sendMessage(){
 if(!connected)throw Error('Could not establish connection. Receiving end does not exist.');
 return {confirmed:18};
 }},scripting:{async executeScript(opts){
 assert.deepEqual(opts,{target:{tabId:7},files:['reader.js']});injections++;connected=true;
 }}};
 try{
 await assert.rejects(readDraftTab({id:1,url:'https://schedultary.com/other'},{}));
 const tab={id:7,url:'https://schedultary.com/drafts?round=example'};
 assert.equal((await readDraftTab(tab,{})).confirmed,18);
 await readDraftTab(tab,{});
 assert.equal(injections,1);
 }finally{globalThis.chrome=old}
});
