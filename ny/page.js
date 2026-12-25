// помощники страницы для новогоднего фильма: eval после __helpers, __helpers2, __wrap
(()=>{const W=window;
W.__mp=images=>({aspect_ratio:'16:9',resolution:'2K',images});
W.__sd=(refs,prompt)=>({model_id:'bytedance-seedream-5.5',model_parameters:W.__mp(refs),prompt});
W.__run=jobs=>{W.__QS=[];(async()=>{for(const [tag,q] of jobs){try{W.__QS.push(await W.__go(tag,q));}catch(e){W.__QS.push({tag,err:String(e)});break;}await new Promise(r=>setTimeout(r,2500));}W.__QS.push('DONE');})();};
W.__e=(k,n,N)=>{const L=Math.ceil(W[k].length/N);return 'K_'+k+'_'+n+'|'+W[k].slice(n*L,(n+1)*L)+'|END';};
W.__LA=JSON.parse(localStorage.__NYLA||'{}');W.__VER=JSON.parse(localStorage.__NYVER||'{}');
W.__tg=id=>'S_'+id+(W.__VER[id]||'');W.__sv=()=>{localStorage.__NYVER=JSON.stringify(W.__VER);localStorage.__NYLA=JSON.stringify(W.__LA);};
W.__bump=id=>{W.__VER[id]=String.fromCharCode((W.__VER[id]||'a').charCodeAt(0)+1);W.__sv();};
W.__req=id=>{const j=W.__J.find(q=>q.id===id);const refs=j.refs.map(r=>{const[a,b]=r.split(':');if(a==='L'){if(!W.__LA[b])throw 'нет раскладки '+b;return W.__aref(W.__LA[b]);}const g=W.__idOf(a==='S'?W.__tg(b):b);if(!g)throw 'нет образца '+r;return W.__ref(g);});return W.__sd(refs,j.prompt);};
W.__go2=ids=>{const jobs=[];W.__BAD='';for(const i of ids){try{jobs.push([W.__tg(i),W.__req(i)]);}catch(e){W.__BAD+=i+':'+e+' ';}}W.__run(jobs);return jobs.length;};
W.__redo=ids=>{ids.forEach(W.__bump);return W.__go2(ids);};
W.__ed2=(id,text,refs=[])=>{const src=W.__idOf(W.__tg(id));W.__bump(id);return [W.__tg(id),W.__sd([W.__ref(src),...refs.map(r=>W.__ref(W.__idOf(r)))],'Edit Image 1. Keep absolutely everything else in it exactly the same: camera, room, light, every person, pose, object and colour. Change only this: '+text+' Real photograph, no lettering.')];};
W.__sheet=async(name,tags,cols=2,w=1000,q=.72)=>{const ims=await Promise.all(tags.map(async t=>{for(let i=0;i<9;i++){const id=W.__idOf(t);if(id){const g=await W.__api('/v1/content/generations/'+id);if(g.content_url)return createImageBitmap(await W.__of(g.content_url).then(r=>r.blob()));if(g.error_message||g.failure_reason)return String(g.error_message||g.failure_reason);}await new Promise(r=>setTimeout(r,3500));}return 'нет';}));const h=Math.round(w*9/16),rows=Math.ceil(tags.length/cols);const c=document.createElement('canvas');c.width=cols*w;c.height=rows*h;const k=c.getContext('2d');k.font='22px sans-serif';ims.forEach((im,i)=>{const x=(i%cols)*w,y=Math.floor(i/cols)*h;if(typeof im==='string'){k.fillStyle='#fff';k.fillText(tags[i]+': '+im.slice(0,80),x+10,y+40);}else k.drawImage(im,x,y,w,h);k.fillStyle='#000';k.fillRect(x,y,90,26);k.fillStyle='#ff0';k.fillText(tags[i],x+4,y+20);});W.__P1=name+'#'+c.toDataURL('image/jpeg',q).split(',')[1];return [W.__P1.length,ims.map(i=>typeof i==='string'?i:'ok').join()];};
W.__done=async(s=40)=>{for(let i=0;i<s&&W.__QS&&W.__QS[W.__QS.length-1]!=='DONE';i++)await new Promise(r=>setTimeout(r,1000));return [W.__QS.length,W.__QS[W.__QS.length-1]==='DONE',W.__QS.filter(q=>q!=='DONE'&&!q.id).map(q=>JSON.stringify(q)).join()];};
})();
