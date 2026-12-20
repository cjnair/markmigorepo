// Equations are data, never user-provided HTML. Use native MathML for print and review.
const Equations=(()=>{
 const structures={
  frac:['Fraction','Numerator','Denominator'],
  root:['Square root','Under the root'],cube:['Cube root','Under the cube root'],
  pow:['Power','Base','Exponent'],sub:['Subscript','Base','Subscript']
 }
 const tags={frac:'mfrac',root:'msqrt',cube:'mroot',pow:'msup',sub:'msub'}
 function math(row){
  let html='<mrow>'
  for(const item of row){
   if(typeof item==='string'){
    for(const token of item.match(/\d+(?:\.\d+)?|sin|cos|tan|log|[\s]+|./gu)||[]){
     const tag=/^\d/.test(token)?'mn':/^[a-zA-Zα-ω]/.test(token)?'mi':'mo'
     html+=token.trim()?'<'+tag+'>'+esc(token)+'</'+tag+'>':'<mspace width="0.25em"></mspace>'
    }
   }else{
    const [type,...args]=item,tag=tags[type]
    html+='<'+tag+'>'+args.map(math).join('')+(type==='cube'?'<mn>3</mn>':'')+'</'+tag+'>'
   }
  }
  return html+'</mrow>'
 }
 const filled=row=>row.some(t=>typeof t==='string'?t.trim():t.slice(1).some(filled))
 // Keep prose in ordinary text runs. Only structural expressions need MathML.
 function formatted(row){
  return row.map(t=>typeof t==='string'?esc(t):'<math display="inline"><mstyle displaystyle="true">'+math([t])+'</mstyle></math>').join('')
 }
 function review(lines,finalLine){
  return (lines||[]).map((row,n)=>filled(row)?'<div class="work-result'+(n===finalLine?' final-line':'')+'">'+formatted(row)+(n===finalLine?'<small>Final answer</small>':'')+'</div>':'').join('')
 }
 const buttons=[
  ['frac','Fraction','<span class="mini-frac"><i>a</i><i>b</i></span>'],
  ['root','Square root','√<span class="over">x</span>'],['square','Square','x<sup>2</sup>'],
  ['pow','Power','x<sup>n</sup>'],...['π','±','×','÷'].map(v=>[v,v,v]),
  ['cube','Cube root','∛<span class="over">x</span>'],['sub','Subscript','x<sub>n</sub>'],
  ...['+','−','=','θ','°','∠','≤','≥','∞','(',')'].map(v=>[v,v,v])
 ]
 function mount(host,initial,change){
  const copy=value=>JSON.parse(JSON.stringify(value))
  const legacy=initial.text?initial.text.split(/\r?\n/).map(text=>[text]):[]
  let lines=[...legacy,...copy(initial.equations||[])]
  let edit=initial.editLine??-1,final=initial.finalLine??-1
  if(edit<0||edit>=lines.length){edit=lines.length;lines.push([''])}
  let active=null,undo=[],redo=[],menu=-1
  const fieldInfo=new WeakMap()
  const tool=(key,title,html)=>'<button type="button" data-eq="'+key+'" aria-label="'+title+'" title="'+title+'">'+html+'</button>'
  host.innerHTML='<div class="eq-head"><strong>Your working</strong><div class="history-tools">'+tool('undo','Undo','↶')+tool('redo','Redo','↷')+'</div></div>'+
   '<div class="work-page" aria-label="Completed steps"></div>'+
   '<div class="composer"><div class="eq-tools">'+buttons.slice(0,8).map(b=>tool(...b)).join('')+tool('more','More symbols','More ▾')+'</div>'+
   '<div class="eq-tools extra" hidden>'+buttons.slice(8).map(b=>tool(...b)).join('')+'</div>'+
   '<div class="eq-line"><div class="eq-scroll"></div></div>'+
   '<div class="composer-foot"><small class="eq-help" role="status"></small>'+tool('next','Next box','Next box →')+tool('add','Add line','Add line ↵')+'</div></div>'
  const get=s=>host.querySelector(s),rows=get('.eq-scroll'),page=get('.work-page')
  const list=()=>[...rows.querySelectorAll('input')]
  const snap=()=>JSON.stringify({lines,edit,final})
  function restore(snapshot){({lines,edit,final}=JSON.parse(snapshot))}
  function emit(){
   if(lines.length>512||JSON.stringify(lines).length>60000){
    restore(undo.pop());draw()
    get('.eq-help').textContent='Notebook full. Shorten a step or attach a page.'
    return
   }
   // The active draft stays in sequence so expiry and autosave include it.
   change({text:'',equations:copy(lines),editLine:edit,finalLine:final})
   refresh()
  }
  function checkpoint(){
   undo.push(snap());if(undo.length>70)undo.shift();redo=[]
  }
  function refresh(){
   get('[data-eq=undo]').disabled=!undo.length
   get('[data-eq=redo]').disabled=!redo.length
   const add=get('[data-eq=add]')
   add.disabled=!filled(lines[edit])
   add.textContent=edit===lines.length-1?'Add line ↵':'Save line ↵'
   add.setAttribute('aria-label',edit===lines.length-1?'Add line':'Save line')
   const boxes=lines[edit].length>1
   get('[data-eq=next]').hidden=!boxes
   get('.eq-help').textContent=boxes?'Tab moves between boxes.':'Press Enter to finish the line.'
  }
  function showPage(){
   page.innerHTML=lines.map((line,n)=>{
    if(n===edit&&edit===lines.length-1)return ''
    const label='line '+(n+1)
    const controls=menu===n?'<div class="step-menu">'+[
     ['edit','Edit'],['copy','Duplicate'],['above','Insert above'],['below','Insert below'],
     ['final',n===final?'Unmark final':'Mark final'],['delete','Delete']
    ].map(([key,title])=>tool(key,title+' '+label,title)).join('')+'</div>':''
    return '<div data-index="'+n+'" class="work-step'+(n===final?' final-line':'')+'"><span class="step-no">'+(n+1)+'</span>'+
     '<button type="button" class="step-content" data-eq="edit" aria-label="Edit '+label+'">'+
     (n===edit?'<em>Editing below</em>':formatted(line))+(n===final?'<small>Final answer</small>':'')+'</button>'+
     tool('menu','Options for '+label,'•••')+controls+'</div>'
   }).join('')||'<div class="empty-work">Your completed steps will appear here.</div>'
  }
  function focus(input,pos){
   if(!input)return
   active=input;input.focus({preventScroll:true})
   const at=pos??input.value.length
   input.setSelectionRange(at,at)
   input.scrollIntoView({block:'nearest',inline:'nearest'})
  }
  function step(offset){
   const all=list(),n=all.indexOf(active)
   focus(all[n+offset],offset===1?0:undefined)
  }
  function render(row,label,depth){
   const container=document.createElement('span')
   container.className='eq-row'
   row.forEach((node,i)=>{
    if(typeof node==='string'){
     const input=document.createElement('input')
     input.type='text';input.value=node;input.spellcheck=false;input.autocomplete='off'
     input.setAttribute('autocapitalize','off');input.setAttribute('aria-label',row.length===1?label:label+' position '+(i/2+1))
     input.className='eq-slot'+(row.length>1?' gap':'')
     const resize=()=>input.style.width=(Array.from(input.value).reduce((n,ch)=>n+(/[il1.]/.test(ch)?.38:/[MWπθ=+−]/.test(ch)?.95:.65),0)+.55)+'em'
     resize()
     fieldInfo.set(input,{row,i,depth})
     input.onfocus=()=>{active=input}
     input.oninput=()=>{
      checkpoint();row[i]=input.value;resize();emit()
     }
     input.onkeydown=e=>{
      if(e.isComposing)return
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'){e.preventDefault();act(e.shiftKey?'redo':'undo');return}
      if(e.key==='Enter'){e.preventDefault();act('add');return}
      if(e.key==='/'||e.key==='^'){e.preventDefault();act(e.key==='/'?'frac':'pow');return}
      if(input.selectionStart!==input.selectionEnd)return
      if(e.key==='Backspace'&&!input.selectionStart&&i>0){
       e.preventDefault();checkpoint()
       const pos=row[i-2].length
       row.splice(i-2,3,row[i-2]+row[i]);draw(row,i-2,pos);emit();return
      }
      if(e.key==='ArrowRight'&&input.selectionStart===input.value.length){e.preventDefault();step(1)}
      if(e.key==='ArrowLeft'&&!input.selectionStart){e.preventDefault();step(-1)}
     }
     container.append(input)
    }else{
     const [type,...args]=node,box=document.createElement('span')
     box.className='eq-struct eq-'+type
     if(type==='root'||type==='cube'){
      box.innerHTML=(type==='cube'?'<sup>3</sup>':'')+'<svg aria-hidden="true" viewBox="0 0 20 40" preserveAspectRatio="none"><path d="M0 24L5 22 10 37 19 1H20" fill="none" stroke="currentColor" stroke-width="1.7" vector-effect="non-scaling-stroke"/></svg>'
     }
     args.forEach((arg,j)=>box.append(render(arg,structures[type][j+1],depth+1)))
     container.append(box)
    }
   })
   return container
  }
  function draw(target,index=0,pos){
   active=null
   rows.replaceChildren(render(lines[edit],'Current line',0))
   if(lines[edit].length===1){
    const el=list()[0]
    el.placeholder='Write a step or choose a symbol…'
    el.classList.add('single-step')
   }
   showPage();refresh()
   if(target)focus(list().find(el=>fieldInfo.get(el).row===target&&fieldInfo.get(el).i===index),pos)
  }
  function insertAt(n,row){
   if(final>=n)final++
   lines.splice(n,0,row);edit=n
  }
  function removeAt(n){
   lines.splice(n,1)
   if(final===n)final=-1
   else if(final>n)final--
   if(edit>n)edit--
  }
  function act(key,n){
   if(key==='more'){
    const extra=get('.extra')
    extra.hidden=!extra.hidden
    get('[data-eq=more]').textContent=extra.hidden?'More ▾':'Less ▴'
    return
   }
   if(key==='menu'){
    menu=menu===n?-1:n;showPage()
    get('.step-menu')?.scrollIntoView({block:'nearest'})
    return
   }
   menu=-1
   if(key==='undo'||key==='redo'){
    const [from,to]=key==='undo'?[undo,redo]:[redo,undo]
    if(!from.length)return
    const cursor=list().indexOf(active)
    to.push(snap());restore(from.pop());draw()
    focus(list()[cursor]||list().at(-1));emit();return
   }
   if(key==='next'){step(1);return}
   if(key==='add'){
    if(!filled(lines[edit]))return
    checkpoint()
    const previous=edit
    insertAt(lines.length,[''])
    draw(lines[edit]);emit()
    const stepNode=page.querySelector('[data-index="'+previous+'"]')
    if(stepNode)page.scrollTop=Math.max(0,stepNode.offsetTop+stepNode.offsetHeight-page.clientHeight)
    return
   }
   if(key==='delete'||key==='final'){
    checkpoint()
    if(key==='delete'){
     const current=n===edit
     removeAt(n)
     if(current)insertAt(lines.length,[''])
    }else final=final===n?-1:n
    draw();emit();return
   }
   if(['edit','copy','above','below'].includes(key)){
    if(n===edit&&key==='edit'){focus(list().at(-1));return}
    checkpoint()
    // Finish a non-empty draft before switching to a different step.
    if(n!==edit&&!filled(lines[edit])){
     if(edit<n)n--
     removeAt(edit)
    }
    if(key==='edit')edit=n
    else insertAt(key==='above'?n:n+1,key==='copy'?copy(lines[n]):[''])
    draw();focus(list().at(-1));emit()
    return
   }
   const el=active||list().at(-1)
   const {row,i,depth}=fieldInfo.get(el)
   let start=el.selectionStart,end=el.selectionEnd
   const type=key==='square'?'pow':key
   if(!structures[type]){
    el.setRangeText(key,start,end,'end');el.dispatchEvent(new Event('input'));focus(el,el.selectionEnd);return
   }
   if(depth>=10){get('.eq-help').textContent='This expression is ten levels deep. Add another equation to continue.';return}
   if(start===end&&['pow','sub','frac'].includes(type)){
    const prior=el.value.slice(0,start).match(/(?:\([^()]*\)|\d*\.?\d+|[a-zA-Zα-ω])$/u)
    if(prior)start-=prior[0].length
   }
   checkpoint()
   const base=[el.value.slice(start,end)],extra=[key==='square'?'2':'']
   const node=structures[type].length===3?[type,base,extra]:[type,base]
   const left=el.value.slice(0,start),right=el.value.slice(end)
   if(!left&&!base[0]&&i>0&&['pow','sub','frac'].includes(type)){
    base.splice(0,1,'',row[i-1],'')
    row.splice(i-1,2,node,right)
   }else{
    row.splice(i,1,left,node,right)
   }
   if(!filled(base))draw(base)
   else if(node.length===3&&key!=='square')draw(extra)
   else draw(row,row.indexOf(node)+1,0)
   emit()
  }
  host.onpointerdown=e=>{if(e.target.closest('button'))e.preventDefault()}
  host.onclick=e=>{
   const button=e.target.closest('button[data-eq]')
   if(button)act(button.dataset.eq,Number(button.closest('[data-index]')?.dataset.index))
  }
  draw()
 }
 return {mount,review,filled}
})()
