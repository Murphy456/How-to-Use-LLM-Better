'use strict';
const filterButtons=[...document.querySelectorAll('[data-filter]')];
for(const button of filterButtons){
  button.addEventListener('click',()=>{
    const topic=button.dataset.filter;
    let shown=0;
    for(const card of document.querySelectorAll('.course-card')){
      const matches=!topic||JSON.parse(card.dataset.topics).includes(topic);
      card.hidden=!matches;if(matches)shown++;
    }
    for(const item of filterButtons)item.setAttribute('aria-pressed',String(item===button));
    const result=document.getElementById('filter-result');
    if(result)result.textContent=topic?`${topic} · ${shown} 门课程`:`共 ${shown} 门课程`;
  });
}
const mobile=window.matchMedia('(max-width: 768px)');
function adaptDirectories(){for(const directory of document.querySelectorAll('.chapters details,.toc details'))directory.open=!mobile.matches;}
adaptDirectories();mobile.addEventListener('change',adaptDirectories);
const slides=[...document.querySelectorAll('.slide')];
if(slides.length){
  let current=0;
  const previous=document.getElementById('previous'),next=document.getElementById('next'),counter=document.getElementById('counter');
  function show(number){
    current=Math.max(0,Math.min(slides.length-1,number));
    slides.forEach((slide,index)=>slide.hidden=index!==current);
    counter.textContent=`${current+1} / ${slides.length}`;
    previous.disabled=current===0;next.disabled=current===slides.length-1;
    history.replaceState(null,'',`#slide-${current+1}`);window.scrollTo(0,0);
  }
  previous.addEventListener('click',()=>show(current-1));next.addEventListener('click',()=>show(current+1));
  document.addEventListener('keydown',event=>{
    if(event.target.closest('input,textarea,select,[contenteditable="true"],.term-ref,.term-popover'))return;
    if(event.key==='ArrowRight'){event.preventDefault();show(current+1);}
    if(event.key==='ArrowLeft'){event.preventDefault();show(current-1);}
  });
  const fragment=location.hash.match(/^#slide-(\d+)$/);show(fragment?Number(fragment[1])-1:0);
}

// Search progressively enhances an already readable, linked terminology index.
{
  const query=document.getElementById('term-query');
  if(query){
    const entries=[...document.querySelectorAll('.term-entry')];
    const controls=document.querySelector('.glossary-controls');
    const buttons=[...document.querySelectorAll('[data-term-category]')];
    const status=document.getElementById('term-result');
    let category='';
    const normalize=value=>value.normalize('NFKC').toLocaleLowerCase().trim();
    function apply(){
      const text=normalize(query.value);let shown=0;
      for(const entry of entries){entry.hidden=Boolean((category&&entry.dataset.category!==category)||(text&&!normalize(entry.dataset.search).includes(text)));if(!entry.hidden)shown++;}
      for(const group of document.querySelectorAll('.term-group'))group.hidden=!group.querySelector('.term-entry:not([hidden])');
      for(const button of buttons)button.setAttribute('aria-pressed',String(button.dataset.termCategory===category));
      status.textContent=shown?`显示 ${shown} / ${entries.length} 个词条`:'没有找到匹配词条，可以换个名称或清空查找。';
    }
    function revealFragment(fragment=location.hash){
      let id;try{id=decodeURIComponent(fragment.slice(1));}catch{return;}
      const target=document.getElementById(id);
      if(target&&(target.hidden||target.closest('.term-entry')?.hidden||target.closest('.term-group')?.hidden)){
        query.value='';category='';apply();target.scrollIntoView();
      }
    }
    query.addEventListener('input',apply);
    for(const button of buttons)button.addEventListener('click',()=>{category=button.dataset.termCategory;apply();});
    document.getElementById('clear-terms').addEventListener('click',()=>{query.value='';category='';apply();query.focus();});
    window.addEventListener('hashchange',()=>revealFragment());
    document.addEventListener('click',event=>{
      if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
      const anchor=event.target.closest('a[href^="#"]');
      if(anchor)revealFragment(anchor.getAttribute('href'));
    });
    controls.hidden=false;revealFragment();
  }
}

// Ordinary term links remain usable without scripts. The short explanation is
// shared by mouse, keyboard and touch, with a real link to the complete entry.
{
  const links=[...document.querySelectorAll('.term-ref')];
  if(links.length){
    const popup=document.createElement('span');
    popup.id='term-explanation';popup.className='term-popover';popup.hidden=true;
    popup.setAttribute('role','dialog');popup.setAttribute('aria-label','术语简释');
    popup.innerHTML='<strong class="term-popover-title"></strong><span class="term-popover-brief"></span><a class="term-popover-link">查看完整词条 →</a><button type="button" class="term-popover-close" aria-label="关闭术语释义">关闭</button>';
    let active=null,pinned=false,dismissed=null,closing;
    function position(){
      if(!active||popup.hidden)return;
      const rect=active.getBoundingClientRect();
      const width=Math.min(340,window.innerWidth-24);popup.style.width=width+'px';
      const left=Math.max(12,Math.min(rect.left,window.innerWidth-width-12));
      const height=popup.getBoundingClientRect().height;
      const preferred=rect.bottom+height+12<=window.innerHeight?rect.bottom+6:rect.top-height-6;
      const top=Math.max(12,Math.min(preferred,window.innerHeight-height-12));
      popup.style.left=left+'px';popup.style.top=top+'px';
    }
    function close(restore=false,remember=false){
      clearTimeout(closing);const previous=active;
      if(!previous)return;
      if(remember)dismissed=previous;
      previous.setAttribute('aria-expanded','false');popup.hidden=true;active=null;pinned=false;
      if(restore)previous.focus();
    }
    function show(link,pin=false){
      if(dismissed===link&&!pin)return;
      clearTimeout(closing);
      if(active!==link){close();active=link;pinned=false;dismissed=null;link.after(popup);}
      pinned=pinned||pin;
      popup.querySelector('.term-popover-title').textContent=link.dataset.title;
      popup.querySelector('.term-popover-brief').textContent=link.dataset.brief;
      popup.querySelector('.term-popover-link').href=link.href;
      popup.hidden=false;link.setAttribute('aria-expanded','true');position();
    }
    const inside=node=>node&&(popup.contains(node)||active?.contains(node));
    function scheduleClose(){
      clearTimeout(closing);closing=setTimeout(()=>{if(!pinned&&!inside(document.activeElement)&&!popup.matches(':hover')&&!active?.matches(':hover'))close();},180);
    }
    for(const link of links){
      link.setAttribute('aria-haspopup','dialog');link.setAttribute('aria-controls',popup.id);link.setAttribute('aria-expanded','false');
      link.addEventListener('pointerenter',event=>{if(event.pointerType!=='touch')show(link);});
      link.addEventListener('pointerleave',()=>{if(dismissed===link)dismissed=null;scheduleClose();});
      link.addEventListener('focus',()=>show(link));
      link.addEventListener('blur',scheduleClose);
      link.addEventListener('click',event=>{
        if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
        event.preventDefault();
        if(active===link&&pinned)close(false,true);else show(link,true);
      });
    }
    popup.addEventListener('pointerenter',()=>clearTimeout(closing));popup.addEventListener('pointerleave',scheduleClose);
    popup.addEventListener('focusout',scheduleClose);
    popup.querySelector('button').addEventListener('click',()=>close(true,true));
    document.addEventListener('pointerdown',event=>{if(active&&!inside(event.target))close();});
    document.addEventListener('focusin',event=>{if(active&&!inside(event.target))close();if(dismissed&&!dismissed.contains(event.target))dismissed=null;});
    document.addEventListener('keydown',event=>{if(event.key==='Escape'&&active){event.preventDefault();close(popup.contains(document.activeElement),true);}});
    window.addEventListener('resize',position);window.addEventListener('scroll',position,true);
  }
}
