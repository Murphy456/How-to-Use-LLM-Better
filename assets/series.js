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
    if(event.target.closest('input,textarea,select,[contenteditable="true"]'))return;
    if(event.key==='ArrowRight'){event.preventDefault();show(current+1);}
    if(event.key==='ArrowLeft'){event.preventDefault();show(current-1);}
  });
  const fragment=location.hash.match(/^#slide-(\d+)$/);show(fragment?Number(fragment[1])-1:0);
}
