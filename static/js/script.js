'use strict';
const $ = id => document.getElementById(id);
const base = 'http://127.0.0.1:5000/demo';
const samples = {
  get:['GET','/get','none','','{"name":"Cubans"}','{"X-Test":"Cubans"}'],
  post:['POST','/items','json','{"name":"Cubans"}'], form:['POST','/items','form','{"name":"Cubans"}'],
  put:['PUT','/items/1','json','{"name":"Cubans updated"}'], patch:['PATCH','/items/1','json','{"name":"Cubans updated"}'],
  delete:['DELETE','/items/1'], head:['HEAD','/get'], options:['OPTIONS','/get'],
  bad:['POST','/items','json','{}'], missing:['GET','/missing'], method:['POST','/get'],
  error:['GET','/error'], slow:['GET','/slow'], text:['GET','/text'], binary:['GET','/binary'],
  redirect:['GET','/redirect'], large:['GET','/large']
};
let lastResult = null;
function updateBody(){ $('body').disabled = $('body-mode').value === 'none'; }
$('body-mode').addEventListener('change',updateBody);
$('method').addEventListener('change',()=>{if(['GET','HEAD','OPTIONS'].includes($('method').value)){$('body-mode').value='none';updateBody();}});
$('example').addEventListener('change',()=>{
  const key=$('example').value, sample=samples[key]; if(!sample)return;
  const [method,path,mode='none',body='',params='',headers='']=sample;
  $('method').value=method; $('url').value=base+path; $('body-mode').value=mode;
  $('body').value=body; $('params').value=params; $('headers').value=headers;
  $('timeout').value=key==='slow'?1:5; updateBody();
});
function showRows(id,rows){
  const tbody=$(id); tbody.replaceChildren();
  for(const values of rows){ const tr=document.createElement('tr');
    for(const value of values){const td=document.createElement('td');td.textContent=String(value);tr.append(td);} tbody.append(tr);
  }
}
function selectTab(tab){
  for(const name of ['body','headers','security']) $('tab-'+name).hidden=name!==tab;
  for(const button of document.querySelectorAll('[data-tab]'))button.classList.toggle('active',button.dataset.tab===tab);
}
for(const button of document.querySelectorAll('[data-tab]'))button.addEventListener('click',()=>selectTab(button.dataset.tab));
$('request-form').addEventListener('submit',async event=>{
  event.preventDefault(); $('error').hidden=true; $('result').hidden=true; lastResult=null;
  $('send-button').disabled=true; $('send-button').textContent='Đang gửi...';
  const payload={method:$('method').value,url:$('url').value,timeout:Number($('timeout').value),params:$('params').value,headers:$('headers').value,body_mode:$('body-mode').value,body:$('body').value};
  try{
    const response=await fetch('/api/send',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const data=await response.json(); if(!response.ok)throw new Error(data.error||'Lỗi xử lý yêu cầu');
    lastResult=data; $('status').textContent=`${data.status} ${data.reason}`; $('status').className=data.status<400?'ok':'bad';
    $('duration').textContent=`${data.elapsed_ms} ms`; $('size').textContent=`${data.size_bytes} B${data.truncated?' +':''}`;
    $('final-url').textContent=`${data.method} ${data.url}`; $('response-body').textContent=data.body;
    $('warning').textContent=[data.truncated?'Nội dung bị giới hạn ở 256 KiB.':'',data.warning||''].filter(Boolean).join(' ');
    showRows('response-headers',Object.entries(data.headers));
    showRows('security-headers',data.security.map(item=>[item.name,item.state,(item.value?item.value+' — ':'')+item.description]));
    selectTab('body'); $('result').hidden=false;
  }catch(error){$('error').textContent=error.message;$('error').hidden=false;}
  finally{$('send-button').disabled=false;$('send-button').textContent='Gửi yêu cầu';}
});
$('export').addEventListener('click',()=>{
  if(!lastResult||!confirm('Tệp có thể chứa dữ liệu nhạy cảm trong URL, headers hoặc body. Bạn có muốn xuất không?'))return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(lastResult,null,2)],{type:'application/json'}));
  const link=document.createElement('a');link.href=url;link.download='http-response.json';link.click();URL.revokeObjectURL(url);
});
