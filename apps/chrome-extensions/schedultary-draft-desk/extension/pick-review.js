export function bindPickReview({container,toggle,frame}){
 let enabled=false;
 function show(open){
 if(open&&enabled&&!frame.hasAttribute('src'))frame.src='turn.html';
 frame.hidden=!open||!enabled;
 toggle.setAttribute('aria-expanded',String(!frame.hidden));
 toggle.textContent=frame.hidden?'Review my picks':'Hide pick review';
 }
 toggle.onclick=()=>show(frame.hidden);
 window.addEventListener('message',e=>{
 const height=e.data?.height;
 if(e.source===frame.contentWindow&&e.origin===location.origin&&e.data?.kind==='review-height'&&Number.isFinite(height)&&height>0&&height<=5000)frame.style.height=Math.ceil(height)+'px';
 });
 return {render(visible){enabled=visible;container.hidden=!visible;show(!frame.hidden)},open(){show(true);toggle.scrollIntoView({block:'nearest'})}};
}
