// Lumin reader mode — strip chrome, keep the article. Toggleable.
(function(){
  if (document.getElementById('__lumin_reader')){ document.getElementById('__lumin_reader').remove(); document.documentElement.style.overflow=''; return; }
  const pick = ()=>{let best=null,score=0;document.querySelectorAll('article,main,[role=main],.post,.article,#content').forEach(e=>{const s=e.innerText.length;if(s>score){score=s;best=e;}});return best||document.body;};
  const art=pick();
  const o=document.createElement('div');o.id='__lumin_reader';
  o.style.cssText='position:fixed;inset:0;z-index:2147483647;overflow:auto;background:#0c0c13;color:#f4f4fb;padding:6vh 0;';
  const col=document.createElement('div');
  col.style.cssText='max-width:720px;margin:0 auto;font:19px/1.7 -apple-system,Georgia,serif;padding:0 20px;';
  col.innerHTML='<h1 style="font:600 32px/1.2 -apple-system,sans-serif;letter-spacing:-.5px">'+(document.title||'')+'</h1>'+art.innerHTML;
  o.appendChild(col);document.documentElement.style.overflow='hidden';document.body.appendChild(o);
})();
