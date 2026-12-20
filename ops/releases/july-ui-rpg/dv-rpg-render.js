/* DV visual layer. Does not change collisions, quests, save format or music playback. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const tileCache=new Map(), spriteCache=new Map();
  const mk=(w,h)=>{const e=document.createElement('canvas');e.width=w;e.height=h;return e;};
  const shape=(x,f,pts,stroke,o=1)=>{
    x.beginPath();pts.forEach(([u,v],i)=>i?x.lineTo(u,v):x.moveTo(u,v));x.closePath();
    if(f){x.fillStyle=f;x.fill()} if(stroke){x.strokeStyle=stroke;x.lineWidth=o;x.stroke()}
  };
  const ink=(x,style,pts,wide=1)=>{
    x.beginPath();pts.forEach(([u,v],i)=>i?x.lineTo(u,v):x.moveTo(u,v));x.strokeStyle=style;x.lineWidth=wide;x.stroke();
  };
  const ell=(x,c,u,v,rx,ry)=>{
    x.fillStyle=c;x.beginPath();x.ellipse(u,v,rx,ry,0,0,6.29);x.fill();
  };
  function memo(map,k,cap,build){if(map.has(k))return map.get(k);if(map.size>=cap)map.delete(map.keys().next().value);const v=build();map.set(k,v);return v;}
  const tileLooks={
    water:['#123348','#174c5a','#42b8b5','#a1f2da'],
    sand:['#866745','#a67d53','#d3a46c','#efd591'],
    grass:['#294a3c','#385b46','#599a6f','#acd691'],
    dirt:['#493842','#604651','#987064','#d69f7b'],
    stone:['#384153','#495568','#7387a6','#c2bbd6'],
  };
  function tileArt(tile,k,dim){
    const c=mk(40,40),x=c.getContext('2d');
    const pal=tileLooks[tile.biome]||tileLooks.grass;
    let s=((k+1)*1229)>>>0;const rn=()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296);
    const g=x.createLinearGradient(0,0,40,42);
    g.addColorStop(0,pal[1]);g.addColorStop(1,pal[0]);x.fillStyle=g;x.fillRect(0,0,40,40);
    x.globalAlpha= dim==='prime'? .10:.22;
    x.fillStyle=tile.colors.top;x.fillRect(0,0,40,40);x.globalAlpha=1;
    if(tile.biome==='water'){
      for(let i=0;i<5;i++){let u=rn()*39,v=rn()*40;ink(x,i%2?'#286777':'#1f5667',[[u,v],[u+5,v-1],[u+10,v]],1);}
    }else{
      for(let i=0;i<24;i++){
        const u=Math.floor(rn()*40),v=Math.floor(rn()*40);
        x.globalAlpha=.16+rn()*.26;x.fillStyle=i%3===0?pal[2]:pal[0];x.fillRect(u,v,1+Math.floor(rn()*4),1+Math.floor(rn()*3));
      }x.globalAlpha=1;
      if(tile.biome==='grass'&&k%2===0){
        const u=8+rn()*22,v=18+rn()*13;
        for(let i=0;i<3;i++){
          ink(x,'#986a57',[[u+i*2,v+3],[u+i*2-1,v-2]],1.1);
          ink(x,pal[2],[[u+i*2-1,v-1],[u+i*2-3,v-6-i]],1.2);
        }
        if(k%4===0)ell(x,'#caaeff',u-6,v+3,1.3,1.2);
      }
      if(tile.biome==='stone'||tile.biome==='dirt'){
        let u=8+rn()*23,v=9+rn()*22;
        shape(x,pal[0],[[u-5,v+3],[u-3,v-3],[u+2,v-4],[u+5,v],[u+1,v+5]]);
        ink(x,pal[2],[[u-4,v],[u-3,v-3],[u+2,v-4]],.7);
      }
      if(tile.biome==='sand')ink(x,pal[0],[[7,29],[12,28],[20,29],[27,28]],.8);
    }
    return c;
  }
  function ground(x,tile,sx,sy,c,r,clock,dim,edges){
    const k=((Math.imul(c+1,73856093)^Math.imul(r+1,19349663))>>>0)%8;
    const key=[dim,tile.biome,k,tile.colors.top].join('|');
    x.drawImage(memo(tileCache,key,256,()=>tileArt(tile,k,dim)), sx,sy);
    if(tile.biome==='water'){
      const time=reduce.matches?0:clock;
      x.strokeStyle=k%2?'rgba(127,234,214,.26)':'rgba(111,169,226,.22)';
      x.lineWidth=1.2;x.beginPath();
      for(let p=0;p<2;p++){
        const y=sy+10+p*15+2*Math.sin(time*.002+c*.79+r*.6+p);
        x.moveTo(sx+3+k*2,y);x.quadraticCurveTo(sx+12+k*2,y-3,sx+21+k*2,y);
      }x.stroke();
      if(edges)x.fillStyle='rgba(136,230,187,.23)';
      if(edges&1)x.fillRect(sx,sy,40,2);if(edges&2)x.fillRect(sx+38,sy,2,40);
      if(edges&4)x.fillRect(sx,sy+38,40,2);if(edges&8)x.fillRect(sx,sy,2,40);
    }
  }
  const roles={
    aether:['#4e63bf','#25305b','#96ecff','cowl'],onyx:['#a33869','#3a1735','#ffb4e4','plate'],
    ember:['#c7783b','#402436','#ffd18a','hood'],veil:['#327f5e','#152a31','#92f3af','mask'],
    aurora:['#bb9772','#4a4561','#ffedbe','crown'],valerius:['#67398c','#281746','#ef9aff','hood'],
    silas:['#506d59','#172b32','#b4ed9b','cowl'],titan:['#a36145','#44323c','#ffc098','plate'],
    zephyr:['#76a9aa','#315063','#c7f8e7','crown'],nyx:['#a24ba1','#321e48','#ffafe8','mask'],
    quill:['#367995','#173349','#80fff0','goggles']
  };
  function buildSprite(def,face,step,atk){
    const sheet=mk(112,124),x=sheet.getContext('2d'), black='#110e26';
    const f=roles[def.id]||[def.primary||'#657283',def.secondary||'#1b2437',def.aura||'#aaf2ec','goggles'];
    const [body,base,aura,style]=f;
    const hand=def.skin||'#c7a88a', right=face!==1, pivot=right?1:-1;
    const gait=Math.sin(step*Math.PI/4)*5, bob=Math.abs(gait)*.32;
    ell(x,'rgba(3,6,18,.62)',55,105,24,7);
    x.translate(0,-bob);
    const leg=(cx,yy,zz)=>{
      shape(x,base,[[cx-6,yy],[cx+6,yy],[cx+7+zz,99],[cx-5+zz,100]],black,2);
      shape(x,'#262945',[[cx-6+zz,96],[cx+6+zz,96],[cx+10+zz,103],[cx-8+zz,104]],black,2);
      ink(x,aura,[[cx-3+zz,98],[cx+5+zz,98]],.7);
    };
    shape(x,base,[[30,49],[79,50],[87+gait,90],[72,101],[55,90],[41,96],[22-gait,88]],black,3);
    shape(x,body,[[32,55],[40,52],[34,79],[26-gait,88],[39,93],[46,80],[47,56]]);
    shape(x,body,[[64,53],[76,59],[78+gait,84],[84+gait,88],[72,94],[66,78]]);
    leg(44,78,gait*.53);leg(65,78,-gait*.53);
    shape(x,body,[[34,51],[74,50],[79,72],[68,83],[43,83],[32,76]],black,3);
    shape(x,base,[[37,57],[48,62],[55,73],[45,79],[38,72]]);
    shape(x,base,[[68,56],[62,64],[57,73],[70,74],[75,66]]);
    ink(x,'rgba(245,235,255,.49)',[[35,55],[43,53],[48,55]],1.6);
    ink(x,aura,[[44,73],[55,76],[69,72]],1.5);
    shape(x,aura,[[50,59],[57,56],[63,61],[61,67],[55,70],[50,66]],black,1.2);
    shape(x,'#f7f8e9',[[55,59],[59,62],[55,65],[52,62]]);
    for(let a=-1;a<=1;a+=2){
      const px=55+a*(style==='plate'?23:20),vy=63+a*gait*.34+(a===pivot&&atk?-7:0);
      shape(x,style==='plate'?aura:body,[[px-7,vy-10],[px+7,vy-10],[px+8,vy-2],[px+4,vy+6],[px-6,vy+6],[px-9,vy]],black,2);
      ell(x,hand,px,vy+7,5,5);
    }
    // A full portrait-sized face with directional eyes and role-specific headwear.
    shape(x,base,[[34,30],[38,17],[57,12],[74,20],[78,31],[72,52],[41,53],[33,41]],black,3);
    if(face!==2){
      shape(x,hand,[[42,29],[60,22],[69,29],[70,43],[62,52],[49,51],[40,43]],black,1.7);
      ink(x,'rgba(255,244,227,.62)',[[45,31],[51,27],[58,25]],1.5);
      ell(x,black,48+pivot*2,38,3,2.7);ell(x,black,61+pivot*3,38,3,2.7);
      ell(x,aura,49+pivot*2,37.5,1.4,1.4);ell(x,aura,62+pivot*3,37.5,1.4,1.4);
      ink(x,'#724650',[[53,46],[59,46]],1.1);
    }
    if(style==='mask'){
      shape(x,body,[[35,34],[41,17],[59,15],[72,22],[75,35],[66,30],[44,32]],black,2);
      shape(x,base,[[42,42],[66,42],[70,51],[57,55],[45,51]],black,1.3);
      ink(x,aura,[[45,46],[52,49],[63,46]],.9);
    }else if(style==='plate'||style==='crown'){
      shape(x,body,[[34,31],[35,20],[45,14],[52,18],[56,11],[61,18],[69,15],[76,22],[77,34],[66,29],[58,34],[45,29]],black,2);
      ink(x,aura,[[36,23],[45,17],[52,22],[57,17],[67,22],[74,25]],2);
      if(style==='plate')shape(x,base,[[43,45],[52,44],[56,46],[67,44],[66,54],[47,54]],black,1);
    }else if(style==='goggles'){
      panelGoggles(x,aura,black);
    }else{
      shape(x,body,[[33,33],[39,20],[56,10],[74,23],[78,38],[70,36],[66,28],[56,22],[45,31],[40,45],[36,49]],black,2.2);
      ink(x,aura,[[38,33],[44,23],[55,16],[68,26]],1.4);
    }
    x.save();
    x.translate(55+pivot*29,64+(atk?-9:0));x.scale(pivot,1);x.rotate(atk?-.58:.16);
    if(def.weapon==='Staff'){
      shape(x,'#68515f',[[-2,-27],[2,-27],[3,26],[-2,28]],black,1.6);
      shape(x,aura,[[0,-43],[8,-36],[5,-27],[-5,-27],[-8,-36]],black,2);
      shape(x,'#edfff7',[[0,-41],[3,-35],[0,-30],[-3,-35]]);
    }else if(def.weapon==='Bow'){
      x.beginPath();x.moveTo(-4,-26);x.quadraticCurveTo(20,0,-4,26);x.strokeStyle='#1a132b';x.lineWidth=7;x.stroke();x.strokeStyle=aura;x.lineWidth=3;x.stroke();
      ink(x,'#ecedeb',[[-4,-26],[-7-(atk?7:0),0],[-4,26]],1.6);
    }else if(def.weapon==='Hammer'){
      shape(x,base,[[-2,-22],[2,-22],[3,22],[-3,22]],black,1.4);
      shape(x,aura,[[-10,-31],[12,-31],[14,-17],[-11,-17]],black,2);
      ink(x,whiteMetal,[[-7,-26],[11,-26]],1.7);
    }else if(def.weapon==='Fists'){
      ell(x,black,0,0,9,9);ell(x,aura,0,-2,6,6);
    }else{
      const h=def.weapon==='Daggers'?22:39;
      shape(x,'#c8d9eb',[[-4,-3],[-4,-h+5],[0,-h],[5,-h+3],[5,-3]],black,1.7);
      ink(x,whiteMetal,[[0,-h+4],[0,-5]],1.7);
      ink(x,aura,[[-7,-3],[8,-3]],2.7);
    }
    x.restore();return sheet;
  }
  const whiteMetal='#fff1e4';
  function panelGoggles(x,aura,black){
    shape(x,'#28324e',[[40,31],[68,31],[70,42],[40,43]],black,2);
    for(const i of [47,62]){ell(x,aura,i,36,5,4);ell(x,'#183d4e',i+1,36,2.8,2.8);ell(x,'#eaffff',i-1,35,1.3,1.1);}
  }
  function sprite(x,cx,cy,def,phase,face,atk,scale,dash){
    const step=reduce.matches?0:Math.round((phase%8+8)%8);
    const key=[def.id,def.primary,def.weapon,face,step,!!atk].join('|');
    const img=memo(spriteCache,key,256,()=>buildSprite(def,face,step,atk));
    const d=(scale||3)*.31*1.08;
    if(dash&&!reduce.matches){
      x.save();x.globalAlpha=.20;
      const dir=face===1?1:-1;
      x.drawImage(img,Math.round(cx-55*d+dir*13),Math.round(cy-74*d),112*d,124*d);
      x.restore();
    }
    x.drawImage(img,Math.round(cx-55*d),Math.round(cy-74*d),112*d,124*d);
    if(atk&&!reduce.matches){
      x.save();x.strokeStyle=(def.aura||'#85e7df')+'88';x.lineWidth=2;
      x.beginPath();const aa=[-1.57,3.14,1.57,0][face]||0;
      x.ellipse(cx,cy,42*d,34*d,0,aa-.62,aa+.59);x.stroke();x.restore();
    }
  }
  function structure(x,b,sy,sx){
    const w=b.w,h=b.h,a=b.glow||'#92ece6';
    x.fillStyle='rgba(5,10,22,.48)';x.fillRect(sx-5,sy+12,w+15,h);
    const g=x.createLinearGradient(sx,sy,sx+w,sy+h);g.addColorStop(0,'#5b6279');g.addColorStop(1,'#20263c');
    shape(x,g,[[sx,sy+10],[sx+w,sy+10],[sx+w,sy+h],[sx,sy+h]],'#161a31',3);
    shape(x,'#3b4863',[[sx-5,sy+15],[sx+w*.50,sy-7],[sx+w+5,sy+15],[sx+w*.52,sy+25]],'#162038',2.5);
    shape(x,'#63788b',[[sx-2,sy+15],[sx+w*.5,sy-6],[sx+w*.52,sy+4],[sx+8,sy+17]]);
    ink(x,a,[[sx+7,sy+18],[sx+w*.51,sy+26],[sx+w-7,sy+18]],1.75);
    const d=w*.16;
    x.fillStyle='#181c35';x.fillRect(sx+w*.5-d,sy+h-22,2*d,22);
    x.fillStyle=a;x.fillRect(sx+w*.5+d-3,sy+h-14,2,2);
    for(let i of [.18,.79]){
      x.fillStyle='#222c44';x.fillRect(sx+w*i-5,sy+32,10,12);
      x.fillStyle=a;x.globalAlpha=.68;x.fillRect(sx+w*i-3,sy+35,6,5);
      x.globalAlpha=1;
    }
  }
  window.DVRpgPolish={ground,sprite,structure,reduce};
})();
