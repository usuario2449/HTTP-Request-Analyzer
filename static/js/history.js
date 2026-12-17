'use strict';
document.getElementById('clear').addEventListener('click',async()=>{
  if(!confirm('Bạn có muốn xóa toàn bộ lịch sử không?'))return;
  try{const response=await fetch('/api/history/clear',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});if(!response.ok)throw new Error('Không thể xóa lịch sử.');location.reload();}
  catch(error){const box=document.getElementById('history-error');box.textContent=error.message;box.hidden=false;}
});
