const $=s=>document.querySelector(s), main=$('main'), dialog=$('dialog')
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const glyphs={
...Object.fromEntries(Object.entries(navigationIcons).map(([key,d])=>[key,`<path transform="scale(1.333)" stroke-width="1.8" d="${d}"/>`])),
'041':'<path d="M4 16 8 25 15 5H31M18 14l9 11m0-11-9 11"/>',
'241':'<rect x="6" y="3" width="20" height="26" rx="4"/><path d="M11 9h10M11 15h1m4 0h1m4 0h1m-11 5h1m4 0h1m4 0v5m-11 0h1m4 0h1"/>',
'086':'<path d="M12 4h8m-6 1v8L5 25q-2 4 4 4h15q5 0 3-4l-9-12V5M10 19q4-3 7 0t6 0M14 23h.4"/>',
'087':'<circle cx="16" cy="16" r="13"/><ellipse cx="16" cy="16" rx="6" ry="13"/><path d="M4 12h24M4 20h24"/>',
'184':'<path d="M16 9Q10 4 3 6v19q7-2 13 2 6-4 13-2V6Q22 4 16 9v18"/>',
'402':'<rect x="4" y="5" width="24" height="18" rx="3"/><path d="M2 27h28M13 11l-3 3 3 3m6-6 3 3-3 3"/>',
arrow:'<path d="M5 16h21m-9-9 9 9-9 9"/>',chart:'<path d="M6 26V15m10 11V6m10 20v-9"/>',clock:'<circle cx="16" cy="16" r="12"/><path d="M16 9v8l5 3"/>',book:'<path d="M16 9Q10 4 3 6v19q7-2 13 2 6-4 13-2V6Q22 4 16 9v18"/>',check:'<path d="m6 16 7 7L27 8"/>',layers:'<path d="m3 10 13-7 13 7-13 7zM3 16l13 7 13-7M3 22l13 7 13-7"/>'}
const icon=k=>`<svg aria-hidden="true" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">${glyphs[k]}</svg>`
const btn=(label,action,cls='primary')=>`<button type="button" class="${cls}" data-go="${action}">${label}</button>`
const sym=c=>`<span class="sym s${c}">${icon(c)}</span>`
let S, test, idx, timer, tick, skew, timeout, currentCode, changed=new Set(),saving=false,whole=false,deadlineSent=false,clockStart,saveTimer
const name=c=>S.subjects[c].name, chapter=(c,id)=>S.subjects[c].chapters[id]||id.split('/').pop().replaceAll('-',' ')
const student=()=>['admin','student'].includes(S.user.role)
function notify(msg){$('#toast').textContent=msg;clearTimeout(timeout);timeout=setTimeout(()=>$('#toast').textContent='',4800)}
async function api(route,data={}){
 const r=await fetch('/api/'+route,{method:'POST',headers:{'Content-Type':'application/json','X-MarkMigo':'1'},body:JSON.stringify(data),cache:'no-store'})
 const res=await r.json();if(!r.ok)throw Error(res.error);return res
}
const logo=`<a class="logo" href="#home"><img src="/brand.svg" alt="">Mark<span>Migo</span></a>`
function modal(html){
 dialog.innerHTML=btn('×','close','close')+html
 if(!dialog.open)dialog.showModal()
}
function auth(mode){
 const reg=mode==='register',ad=mode==='adminlogin',verify=mode==='verify'
 if(!S.demoLogin&&!ad&&!verify){
  modal(`<div class="auth-brand">${logo}</div><h2>${reg?'Create your student account':'Sign in to MarkMigo'}</h2>
  <p>Continue with Google to create or access your student account. Your account will start with the free registered-user access.</p>
  <button type="button" class="primary wide" data-go="google">Continue with Google</button>
  <p id="info">Your Google email will be used to create or link your student account.</p>`)
  return
 }
 modal(`<div class="auth-brand">${logo}</div><h2>${reg?'Create your account':ad?'Admin sign in':verify?'Enter your code':'Welcome back'}</h2>
 ${!ad&&!verify?'<button type="button" class="primary wide" data-go="google">Continue with Google</button><p class="auth-divider">or</p>':''}<form id="auth" data-mode="${mode}">
 ${ad?'<label>Username<input name="username" required autocomplete="username"></label><label>Password<input type="password" name="password" required autocomplete="current-password"></label>':verify?'<label>Six-digit code<input name="pin" required autocomplete="one-time-code"></label>':`${reg?'<label>First name<input name="name" required maxlength="60"></label><label>Phone (optional)<input name="phone" type="tel"></label>':''}<label>Email<input type="email" name="email" required></label>`}
 <p id="info">${ad?'Sign in with your administrator credentials.':verify?'':reg?'Enter the verification code to start practising immediately. Use test details only.':'Local demo · Sign in as student@example.test to try the student dashboard.'}</p>
 <button class="primary wide">${ad||verify?'Sign in':reg?'Get verification code':'Get sign-in code'}</button></form>
 ${mode==='login'?btn('Use sample student','sample','plain wide'):''}`)
}
const back=(dest,label)=>btn('← '+label,dest,'back')
function paperCard(p){
 const info=`<span><strong>${esc(p.title)}</strong><small>${paperSize(p)} · ${p.total} marks · ${p.duration} min</small></span>`
 if(!p.requires)return btn(info+icon('arrow'),'instructions/'+p.id,'card')
 if(S.user.role==='guest'){
  const action='register'
  const label='Register with Google to unlock'
  return `<button type="button" class="card locked guest-preview" data-go="${action}" aria-label="${esc(p.title)} · Locked · ${label}" title="${label}">${info}<span class="guest-lock">${icon('lock')}</span></button>`
 }
 return btn(info+`<span class="tier">${icon('lock')}${p.requires==='pro'?'Pro':'Free account'}</span>`,'upgrade','card locked')
}
function choices(c){
 let sub=S.subjects[c]
 return `<label>Format<select name="mode"><option value="quick">Quick · up to 10 MCQs · 15 min</option>${c==='041'?'<option value="mixed">Practice Set B pattern · 30 marks · 60 min</option><option value="board">Full mock · 80 marks · 180 min</option>':''}</select></label>
 <label>Chapter group<select id="group"><option value="">All chapters or choose below</option>${sub.groups.map((g,i)=>`<option value="${i}">${esc(g.name)}</option>`).join('')}</select></label>
 <div class="checklist">${Object.entries(sub.chapters).map(([id,l])=>`<label><input type="checkbox" name="chapters" value="${id}">${esc(l)}</label>`).join('')}</div>`
}
function custom(c,admin=false,chapterId){
 currentCode=c
 modal(`<h2>${admin?'Create a paper':name(c)}</h2><form id="custom" data-mode="${admin?'create':'start'}">
 ${admin?'<label>Paper title<input name="title" maxlength="80" required></label>':''}${choices(c)}
 <p>${admin?'Review your draft before publishing.':'The timer starts immediately. Answers save as you go. Shorter MCQ sets are used when fewer questions are available.'}</p>
 <button class="primary wide">${admin?'Generate draft':'Start test'}</button></form>`)
 if(chapterId) dialog.querySelectorAll('[name=chapters]').forEach(el=>el.checked=el.value===chapterId)
}
function progress(){
 const complete=S.history.filter(r=>r.finished)
 const ongoing=S.history.filter(r=>!r.finished)
 const options=entries=>entries.map(([id,label])=>`<option value="${esc(id)}">${esc(label)}</option>`).join('')
 main.innerHTML=topLine('My progress',pro()?'Explore your results across subjects, modules and chapters.':`Based on your last ${S.limits.history} completed tests across all subjects.`,btn('View results','results','soft'))+
 ongoing.map(r=>`<aside>${name(r.code)} · ${esc(r.title)} · ${r.done}/${r.required} answered ${btn('Resume','exam/'+r.id)}</aside>`).join('')+
 `<section class="analytics"><div class="dl-head"><h2>Analytics</h2><button class="plain" id="reset-analysis">Reset filters</button></div>
 <div class="filters">
 <label>Subject<select id="analysis-subject"><option value="">All subjects</option>${options(order.map(c=>[c,name(c)]))}</select></label>
 ${pro()?'<label>Module<select id="analysis-module"></select></label><label>Chapter<select id="analysis-chapter"></select></label>':''}
 <label>Period<select id="analysis-period"><option value="">All time</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="90">Last 90 days</option></select></label>
 </div><div id="analysis-output"></div></section>${accessPrompt()}`
 const subject=$('#analysis-subject'),period=$('#analysis-period'),group=$('#analysis-module'),topic=$('#analysis-chapter')
 const moduleChapters=()=>S.subjects[subject.value]?.groups.find(g=>g.id===group.value)?.chapters
 function selectSubject(){
  if(pro()){
   const groups=S.subjects[subject.value]?.groups||[]
   group.innerHTML='<option value="">All modules</option>'+options(groups.map(g=>[g.id,g.name]))
   group.disabled=!groups.length
  }
  selectModule()
 }
 function selectModule(){
  if(pro()){
   const code=subject.value,ids=moduleChapters()
   const chapters=new Set(complete.filter(r=>r.code===code).flatMap(r=>Object.keys(r.stats)))
   topic.innerHTML='<option value="">All chapters</option>'+options([...chapters].filter(id=>!ids||ids.includes(id)).map(id=>[id,chapter(code,id)]).sort((a,b)=>a[1].localeCompare(b[1])))
   topic.disabled=topic.options.length===1
  }
  draw()
 }
 function draw(){
  const code=subject.value,ids=pro()?moduleChapters():null,ch=topic?.value
  const since=new Date()
  since.setHours(0,0,0,0)
  since.setDate(since.getDate()-Number(period.value)+1)
  const results=[],parts=new Map()
  let earned=0,total=0
  function add(id,a,b){
   const row=parts.get(id)||{id,a:0,b:0}
   row.a+=a;row.b+=b;parts.set(id,row)
  }
  for(const r of complete){
   if((code&&r.code!==code)||(period.value&&r.finished*1000<since))continue
   let a=r.score,b=r.total-r.pending
   if(code&&pro()){
    a=b=0
    for(const [id,[x,y]] of Object.entries(r.stats)){
     if((ch&&id!==ch)||(ids&&!ids.includes(id))||!y)continue
     add(id,x,y);a+=x;b+=y
    }
   }else if(b>0)add(r.code,a,b)
   if(b<=0)continue
   results.push({r,a,b,pct:Math.round(100*a/b)})
   earned+=a;total+=b
  }
  const output=$('#analysis-output')
  if(!results.length){
   output.innerHTML=`<section class="surface empty">${icon('chart')}<h3>${complete.length?'No graded marks match these filters':'Your first test will start your chart'}</h3><p>${complete.length?'Try another subject or a longer period. Written answers awaiting review are excluded.':'Complete a test to see your scores and areas to practise.'}</p>${btn('Choose a test','papers/'+(code||'041'))}</section>`
   return
  }
  const byChapter=code&&pro()
  const rows=[...parts.values()].sort((x,y)=>x.a/x.b-y.a/y.b)
  const label=id=>byChapter?chapter(code,id):name(id)
  const metric=(title,value)=>`<div><small>${title}</small><strong>${value}</strong></div>`
  const trend=results.slice(0,10).reverse()
  const weakest=rows[0]
  const practice=byChapter&&S.subjects[code].chapters[weakest.id]
  output.innerHTML=`<div class="metric-strip" aria-live="polite">
  ${metric('Overall score',Math.round(100*earned/total)+'%')}${metric('Marks earned',earned+' / '+total)}
  ${metric('Tests scored',results.length)}${metric('Latest score',results[0].pct+'%')}</div>
  <div class="analysis-grid"><section class="surface"><h3>Score trend</h3>
  <small>Latest ${trend.length} · Select a bar to review the test</small>
  <div class="trend">${trend.map(({r,a,b,pct})=>{
   const date=displayDate(new Date(r.finished*1000),{day:'numeric',month:'short'})
   const description=esc(`${name(r.code)} · ${r.title} · ${date} · ${a}/${b} marks`)
   return `<button data-go="exam/${r.id}" aria-label="${description}" title="${description}"><b>${pct}%</b><i style="height:${pct*1.34}px"></i><span>${date}</span></button>`
  }).join('')}</div></section>
  <section class="surface"><h3>${byChapter?'Chapter':'Subject'} scores</h3><small>Lowest score first · earned / graded marks</small>
  <div class="score-list">${rows.map(({id,a,b})=>`<div><div><strong>${esc(label(id))}</strong><span>${a}/${b} · ${Math.round(100*a/b)}%</span></div><progress aria-label="${esc(label(id))}" value="${a}" max="${b}"></progress></div>`).join('')}</div></section></div>
  <small>Scores use graded marks only. Pending answers, optional questions you skipped and ungraded practice are excluded.</small>
  ${weakest.a<weakest.b?`<div class="surface next-study"><div><small>Practise next</small><h3>${esc(label(weakest.id))}</h3></div>
  ${practice?btn('Practise chapter','focus/'+code+'/'+weakest.id):!code&&pro()?'<button class="soft" id="explore-subject">Explore chapters</button>':btn('Choose a test','papers/'+(code||weakest.id))}</div>`:''}`
  if($('#explore-subject'))$('#explore-subject').onclick=()=>{subject.value=weakest.id;selectSubject();subject.focus()}
  const chart=output.querySelector('.trend')
  chart.scrollLeft=chart.scrollWidth
 }
 subject.onchange=selectSubject
 period.onchange=draw
 if(pro()){group.onchange=selectModule;topic.onchange=draw}
 $('#reset-analysis').onclick=()=>{subject.value=period.value='';selectSubject()}
 selectSubject()
}
function summary(r,admin=false){
 return `<div class="line"><div><strong>${admin?esc(r.name)+' · ':''}${name(r.code)} · ${esc(r.title)}</strong><small>${new Date(r.started*1000).toLocaleDateString('en-IN')} · ${scoreText(r)} ${r.pending?'so far · '+r.pending+' marks pending':''}</small></div>${btn(admin?'Evaluate':'Review','exam/'+r.id,'soft')}</div>`
}
function reportCard(r){
 return `<article class="panel"><strong>${esc(name(r.code))} · ${esc(r.title)} · Item ${r.position+1}</strong>
 <p>${esc(r.category)}</p><div class="prompt">${esc(r.comment)}</div>
 <small>${esc(r.question_id)} · v${r.question_version} · ${new Date(r.created*1000).toLocaleDateString()}</small>
 <div class="row">${btn('View question','reported/'+r.id,'plain')}
 ${r.resolved?'Resolved':btn('Mark resolved','resolve/'+r.id,'soft')}</div></article>`
}
function reportDialog(i){
 const num=test.items[i].examSlot?.number||i+1
 modal(`<h2>Report question ${esc(num)}</h2>
 <p role="status">Your answer and marks won’t change. ${test.finished?'':'The timer keeps running.'}</p>
 <form id="question-report" data-position="${i}" data-attempt="${test.id}">
 <label>What’s wrong?<select name="category" required><option value="">Select a reason</option>
 ${S.reportCategories.map(reason=>`<option>${esc(reason)}</option>`).join('')}</select></label>
 <label>Details (required for Other)<textarea name="comment" maxlength="1000" rows="4" placeholder="Which part needs checking? Leave out personal details."></textarea></label>
 <div class="row"><button type="submit" class="primary">Send report</button><button type="button" data-go="close" class="plain">Cancel</button></div></form>`)
}
function filterMembers(){
 const query=$('#student-email').value.trim().toLowerCase()
 const people=S.users.filter(u=>u.email.toLowerCase().includes(query))
 $('#student-count').textContent=query?people.length+' of '+S.users.length:S.users.length
 $('#student-list').innerHTML=people.map(u=>`<div class="line"><span><strong>${esc(u.name)}</strong><small>${esc(u.email)}</small></span>
 <span>${u.role==='suspended'?'Suspended':planLabel(u.access)}</span>${btn('Manage','manage/'+u.id,'soft')}</div>`).join('')||
 (query?'<p>No students match this email.</p>':'<p>Registered students will appear here.</p>')
}
function members(){
 const previous=$('#student-email')?.value||''
 return `<section class="members"><h3>Student access · <span id="student-count" aria-live="polite"></span></h3>
 <input id="student-email" type="search" aria-label="Search students by email" placeholder="Search by email address" autocomplete="off" autocapitalize="none" spellcheck="false" value="${esc(previous)}">
 <div id="student-list"></div>
 <details><summary>Free tests per subject</summary><form id="limits">
 <label>Quick tests<input type="number" required min="3" max="100" name="quick" value="${S.freeLimits.quick}"></label>
 <label>Practice sets<input type="number" required min="0" max="100" name="mixed" value="${S.freeLimits.mixed}"></label>
 <button class="primary">Save limits</button></form></details>
 <details><summary>Access history · ${S.events.length}</summary>
 ${S.events.map(e=>`<div class="line"><span>${esc(e.email||'Free plan')} · ${esc(e.action)} ${e.expires?'until '+dateIST(e.expires):''}
 ${esc(e.detail)}<small>${new Date(e.created*1000).toLocaleString('en-IN')} · by ${esc(e.actor)}</small></span></div>`).join('')||'<p>No changes yet.</p>'}</details></section>`
}
function manage(id){
 const u=S.users.find(u=>u.id===id),a=u.access
 const active=a.plan==='pro',suspended=u.role==='suspended'
 const choices=suspended?{restore:'Restore account'}:active?{extend:'Extend Pro',disable:'Disable Pro',suspend:'Suspend account'}:
 {grant:'Enable Pro',complimentary:'Complimentary Pro',...(a.status==='free'?{trial:'Start 7-day trial'}:{}),suspend:'Suspend account'}
 const until=new Date(Math.max(Date.now(),(a.expires||0)*1000)+30*86400000).toISOString().slice(0,10)
 modal(`<h2>Manage access</h2><p>${esc(u.name)} · ${esc(u.email)}<br>${suspended?'Suspended':planLabel(a)}</p>
 <form id="membership"><input type="hidden" name="user" value="${id}">
 <label>Action<select name="action">${Object.entries(choices).map(([val,label])=>`<option value="${val}">${label}</option>`).join('')}</select></label>
 <label id="expiry">Last day of Pro (India time)<input type="date" required name="until" value="${until}"></label>
 <small>Changes apply on the next request. Saved work stays on the account.</small>
 <button class="primary wide">Confirm change</button></form>`)
 const select=$('#membership select')
 select.onchange=()=>{$('#expiry').hidden=$('#expiry input').disabled=!['grant','extend','complimentary'].includes(select.value)}
 select.onchange()
}
function adminSummary(){
 const attempts=S.adminAttempts||[]
 main.innerHTML=topLine('Summary Report','All-student performance with student, subject and date filters.')+
 `<section class="surface"><div class="filters">
 <label>Search student by name<input id="report-student-search" type="search" placeholder="Type student name..." autocomplete="off"></label>
 <label>Student<select id="report-student"><option value="">All students</option>${S.users.map(u=>`<option value="${esc(u.id)}">${esc(u.name)} · ${esc(u.email)}</option>`).join('')}</select></label>
 <label>Subject<select id="report-subject"><option value="">All subjects</option>${Object.keys(S.subjects).map(c=>`<option value="${c}">${esc(name(c))}</option>`).join('')}</select></label>
 <label>Date range<select id="report-period"><option value="">All time</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="90">Last 90 days</option></select></label>
 </div><div id="admin-report-output"></div></section>`
 const student=$('#report-student'),studentSearch=$('#report-student-search'),subject=$('#report-subject'),period=$('#report-period'),out=$('#admin-report-output')
 function draw(){
  const since=period.value?Date.now()/1000-Number(period.value)*86400:0
  const query=studentSearch.value.trim().toLocaleLowerCase()\n  const rows=attempts.filter(a=>(!student.value||a.uid===student.value)&&(!query||(a.name||'').toLocaleLowerCase().includes(query))&&(!subject.value||a.code===subject.value)&&Math.max(a.finished||0,a.started||0)>=since)
  const completed=rows.filter(a=>a.finished),graded=completed.filter(a=>a.total>a.pending)
  const earned=graded.reduce((n,a)=>n+a.score,0),possible=graded.reduce((n,a)=>n+a.total-a.pending,0)
  const pct=possible?Math.round(100*earned/possible):0
  const metric=(label,value)=>`<div><small>${label}</small><strong>${value}</strong></div>`
  const subjectRows=Object.keys(S.subjects).filter(c=>!subject.value||c===subject.value).map(c=>{
   const group=completed.filter(a=>a.code===c),scored=group.filter(a=>a.total>a.pending),e=scored.reduce((n,a)=>n+a.score,0),t=scored.reduce((n,a)=>n+a.total-a.pending,0)
   return `<div class="line"><strong>${esc(name(c))}</strong><span>${group.length} completed · ${t?Math.round(100*e/t)+'% average':'No graded marks'}</span></div>`
  }).join('')
  out.innerHTML=`<div class="metric-strip">${metric('Users',student.value?'1':S.users.length)}${metric('Attempts',rows.length)}${metric('Completed',completed.length)}${metric('Average score',possible?pct+'%':'—')}</div>
  <div class="metric-strip">${metric('Marks earned',possible?earned+' / '+possible:'—')}${metric('Pending evaluation',rows.filter(a=>a.pending>0).length)}${metric('In progress',rows.filter(a=>!a.finished).length)}</div>
  <section><h3>Subject-wise summary</h3>${subjectRows}</section>
  <section><h3>Test history (${rows.length})</h3>${rows.map(a=>`<div class="line"><div><strong>${esc(a.name||'Student')} · ${esc(name(a.code))} · ${esc(a.title)}</strong><small>${new Date((a.finished||a.started)*1000).toLocaleString('en-IN')} · ${a.finished?(a.total>a.pending?a.score+'/'+(a.total-a.pending)+' marks':'Awaiting review'):'In progress'}</small></div>${a.finished?btn('View answers','exam/'+a.id,'soft'):'<span>In progress</span>'}</div>`).join('')||'<p>No tests match these filters.</p>'}`
 }
 student.onchange=draw;studentSearch.oninput=draw;subject.onchange=draw;period.onchange=draw;draw()
}
function adminPage(tab){
 const sections=[['requests','All Users',S.users.length],['summary','Summary Report',S.adminAttempts?.length||0],['papers','Test Papers & Answers',S.papers.length],['reports','Question Reports',S.reports.filter(r=>!r.resolved).length],['grading','Written Evaluation',S.queue.filter(r=>r.pending).length]]
 const selected=sections.some(([key])=>key===tab)?tab:'requests'
 main.innerHTML=topLine('Administration','Users, performance reports, test papers and answer evaluation.')+
 `<div class="tabs">${sections.map(([key,label,count])=>`<a href="#admin/${key}" ${key===selected?'aria-current="page"':''}>${label} · ${count}</a>`).join('')}</div>
 <section class="surface" ${selected==='requests'?'':'hidden'}>${members()}</section>
 <section class="surface" ${selected==='summary'?'':'hidden'}><div id="summary-host"></div></section>
 <section class="surface" ${selected==='papers'?'':'hidden'}><h3>Test papers and answers</h3><p>Preview a paper to inspect its questions and answer key, or publish/unpublish it.</p><div class="row"><select id="codes">${Object.keys(S.subjects).map(c=>`<option value="${c}">${name(c)}</option>`).join('')}</select>${btn('Create paper','create')}</div><div id="papers"></div></section>
 <section class="surface" ${selected==='reports'?'':'hidden'}><h3>Question reports (${S.reports.filter(r=>!r.resolved).length} open)</h3>${S.reports.filter(r=>!r.resolved).map(reportCard).join('')||'<p>No open reports.</p>'}<details><summary>Resolved reports</summary>${S.reports.filter(r=>r.resolved).map(reportCard).join('')}</details></section>
 <section class="surface" ${selected==='grading'?'':'hidden'}><h3>Written evaluation</h3>${S.queue.filter(r=>r.pending).map(r=>summary(r,true)).join('')||'<p>All caught up.</p>'}<details><summary>All submissions (${S.queue.length})</summary>${S.queue.map(r=>summary(r,true)).join('')}</details></section>`
 if(selected==='requests'){$('#student-email').oninput=filterMembers;filterMembers()}
 if(selected==='summary')adminSummary()
 if(selected==='papers'){$('#codes').value=currentCode||'041';adminList()}
}
function adminList(){
 currentCode=$('#codes').value
 $('#papers').innerHTML=S.papers.filter(p=>p.code===currentCode).reverse().map(p=>`<div class="line"><div>${esc(p.title)}<small>${p.total} marks · ${p.duration} min ${p.trial?' · Free':''}</small></div><div class="row">${btn('Preview','preview/'+p.id,'plain') }${btn(p.published?'Unpublish':'Publish','publish/'+p.id,'soft')}</div></div>`).join('')
}
function paperSize(p){
 return p.required===p.count?p.count+' questions':(p.mode==='board'?'21 questions · ':'')+p.required+' of '+p.count+' responses'
}
function atLimit(q){
 const s=q.examSlot
 return s?.limit && !answered(idx) && test.items.filter((item,i)=>item.examSlot?.label===s.label && answered(i)).length>=s.limit
}
function scoreText(r){
 return r.mcqOnly&&!r.total?'Practice only':r.total===r.pending?'Awaiting review':r.score+'/'+(r.total-r.pending)
}
function promptHTML(q,c){
 const s=q.examSlot
 const note=s?.limit?`<p><b>Answer any ${s.limit} of ${s.size}</b> in ${esc(s.label)}.</p>`:''
 if(q.promptFormat==='source-images')return note+'<small>Original paper · Tap to enlarge. Follow the on-screen question number.</small>'+ (q.context||q).images.map((im,i)=>{
  const src='/image/'+c+'/'+esc(im.path), v=im.viewport
  const img=`<img style="display:block;width:100%;height:auto" alt="Question scan ${i+1}" src="${src}">`
  if(v)return `<div style="overflow:auto;margin:12px 0"><button type="button" data-go="zoomscan" aria-pressed="false" aria-label="Toggle question scan zoom" style="display:block;padding:0;border:0;border-radius:0;width:100%;overflow:hidden;aspect-ratio:${v.width}/${v.visible};cursor:zoom-in">${img}</button></div>`
  return `<a style="display:block;margin:12px 0" target="_blank" rel="noopener" href="${src}">${img}</a>`
 }).join('')
 let b=q.context||q
 return note+`<div class="prompt">${esc(b.text||b.question)}</div>
 ${(b.images||[]).map(im=>`<a target="_blank" rel="noopener" href="/image/${c}/${esc(im.path)}"><img class="figure" alt="${esc(im.alt)}" src="/image/${c}/${esc(im.path)}"></a>`).join('')}
 ${(b.tables||[]).map(t=>`<div class="table"><table>${[t.columns,...t.rows].map(r=>'<tr>'+r.map(cell=>'<td>'+esc(cell)+'</td>').join('')+'</tr>').join('')}</table></div>`).join('')}
 ${(q.parts||[]).map((p,i)=>`<div class="part"><b>(${i+1}) · ${p.marks} mark(s)</b>${promptHTML(p,c)}</div>`).join('')}
 ${(q.alternatives||[]).map(a=>'<h4>OR</h4>'+promptHTML(a,c)).join('')}`
}
function answer(i){return test.answers[i]??={text:'',photos:[],seconds:0,flag:false}}
function answered(i){let a=answer(i);return a.text.trim()||a.photos.length||a.equations?.some(Equations.filled)}
function review(r){
 const admin=S.user.role==='admin'
 main.innerHTML=`${back(admin?'admin/grading':'results',admin?'Admin':'Results')}<section class="panel result"><small>${name(r.code)} · ${esc(r.title)}</small><h2>${scoreText(r)} ${r.total===r.pending?'':r.pending?'so far':'marks'}</h2>
 <p>${r.items.some(q=>q.practiceOnly)?'MCQ score only. Written answers are for practice.':r.pending?r.pending+' written marks pending teacher review.':'All answers graded.'} · ${Math.ceil((r.finished-r.started)/60)} min</p>
 ${!student()?'<p>Sample explanations are shown for the first two questions.</p>'+accessPrompt():''}
 ${btn('Another test','subject/'+r.code)} ${pro()?btn('Print review','print','soft'):''}</section>
 <div class="review-tools"><h3>Answer review</h3>
 <select id="review-jump" aria-label="Jump to a question"><option value="">Jump to question</option>
 ${r.items.map((q,i)=>`<option value="${i}">Q${esc(q.examSlot?.number||i+1)} · ${q.skipped?'Skipped':q.practiceOnly?'Practice only':q.earned===null?'Pending':q.earned+' / '+q.marks}${r.answers[i]?.flag?' · Flagged':''}</option>`).join('')}</select></div>
 <form id="grading">${r.items.map((q,i)=>{
 const a=answer(i)
 return `<article class="panel"><div class="line"><strong>Q${q.examSlot?.number||i+1} · ${esc(chapter(r.code,q.chapter))}</strong><b>${q.skipped?'Optional · skipped':q.practiceOnly?'Practice only':q.earned===null?'Pending':q.earned+' / '+q.marks}</b></div>
 ${promptHTML(q,r.code)}
 ${(q.options||[]).map(o=>`<p class="${q.answer===o.key?'correct':o.key===a.text?'incorrect':''}">${o.key}. ${esc(o.text)} ${q.answer===o.key?'✓ Correct':''}${o.key===a.text?' · Your answer':''}</p>`).join('')}
 ${q.skipped?'':!answered(i)?'<p>Unanswered</p>':q.options?'':`<p class="prompt">Your answer · ${esc(a.text)}</p>${Equations.review(a.equations,a.finalLine)}${photos(i,false)}`}
 <small>${a.seconds}s on this question</small>
 ${admin?'':'<div class="row">'+ (student()?btn(saveText(r.id,i),'bookmark/'+i,'plain'):'')+btn('Report question','report/'+i,'plain')+'</div>'}
 ${q.explanation?'<p>'+esc(q.explanation)+'</p>':''}
 ${q.feedback?'<p>Feedback · '+esc(q.feedback)+'</p>':''}
 ${admin&&!q.options&&answered(i)?`<label>Award marks out of ${q.marks}<input name="m${i}" type="number" min="0" step=".5" max="${q.marks}" value="${q.earned??''}"></label><label>Feedback<textarea name="f${i}">${esc(q.feedback)}</textarea></label>`:''}</article>`}).join('')}
 ${admin?'<button class="primary">Save evaluation</button>':''}</form>`
}
function photos(i,edit=true){
 return answer(i).photos.map((url,n)=>`<div><img class="figure" alt="Handwritten page ${n+1}" src="${esc(url)}">${edit?btn('Remove page','remove/'+n,'plain'):''}</div>`).join('')
}
// Keep only unsynced edits for the owning attempt. Discard them on submit.
const localDB=new Promise(resolve=>{
 const req=indexedDB.open('markmigo',1)
 req.onupgradeneeded=()=>req.result.createObjectStore('pending')
 req.onsuccess=()=>resolve(req.result)
 req.onerror=()=>resolve(null)
})
async function draft(id,op,entry){
 const db=await localDB
 if(!db)return
 return new Promise(resolve=>{
  const tx=db.transaction('pending','readwrite'),store=tx.objectStore('pending')
  const req=op==='put'?store.put(entry,id):store[op](id)
  tx.oncomplete=()=>resolve(req.result)
  tx.onabort=()=>{notify('Local copy unavailable. Keep this tab open until saved.');resolve()}
 })
}
function backup(){
 if(!test||test.finished)return
 draft(test.id,'put',{current:idx,answers:test.answers})
}
function markDirty(){
 changed.add(idx)
 backup()
 if($('#save'))$('#save').textContent='Saving…'
 clearTimeout(saveTimer);saveTimer=setTimeout(()=>flush().catch(()=>{}),350)
}
function track(){
 if(!test||test.finished)return
 let elapsed=Math.max(0,Math.floor((Date.now()-clockStart)/1000))
 answer(idx).seconds+=elapsed;clockStart+=elapsed*1000
}
async function flush(submit=false){
 clearTimeout(saveTimer)
 while(saving)await saving
 if(!test||test.finished||(!changed.size&&!submit))return
 track()
 let changes=Object.fromEntries([...changed].map(i=>[i,answer(i)])),id=test.id
 changed.clear()
 try{
  saving=api(submit?'submit':'save',{id,current:idx,changes})
  const res=await saving
  if(!changed.size||res.finished)draft(id,'delete')
  if(res.finished&&test?.id===id){test=res;changed.clear();clearInterval(timer);clearInterval(tick);$('.answer-drawer')?.close();dialog.close();shell('results');review(res);window.scrollTo(0,0)}
  else if($('#save')&&!changed.size)$('#save').textContent='Saved'
 }catch(e){
  for(let k in changes)changed.add(+k)
  if($('#save'))$('#save').textContent='Not saved · retrying'
  deadlineSent=false
  saveTimer=setTimeout(()=>flush(submit).catch(()=>{}),3500)
  throw e
 }finally{saving=false}
}
function countdown(){
 if(!test||test.finished||!$('#clock'))return
 const left=Math.max(0,Math.ceil(test.deadline-Date.now()/1000-skew))
 $('#clock').textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0')
 for(const node of document.querySelectorAll('.drawer-clock'))node.textContent=$('#clock').textContent
 if(left<=0&&!deadlineSent){deadlineSent=true;flush(true).catch(()=>notify('Reconnecting to check submission…'))}
}
function nav(){
 $('#numbers').innerHTML=test.items.map((q,i)=>btn(q.examSlot?.number||String(i+1),'jump/'+i,'num '+(answered(i)?'done ':'')+(answer(i).flag?'flag ':'')+(idx===i?'selected':''))).join('')
 $('#completed').textContent=test.items.filter((q,i)=>answered(i)).length+' of '+test.required+' answered'
}
function exam(){
 document.body.classList.add('taking')
 let q=test.items[idx],a=answer(idx),c=test.code
 $('footer').innerHTML=''
 $('header').innerHTML=`<div class="wrap nav">${btn('← Save & exit','home','plain')}<span id="save">Saved</span><b class="clock">${icon('clock')} <span id="clock"></span></b>${btn('Submit','confirm')}</div>`
 main.innerHTML=`<div class="examtitle"><strong>${name(c)} · ${esc(test.title)}</strong>${btn(whole?'Question view':'Paper view','whole','soft')}</div>
 <div class="exam"><div class="panel question">
 ${whole?test.items.map((o,i)=>`<article><h3>${esc(o.examSlot?.label||'')} Question ${o.examSlot?.number||i+1} · ${o.marks} mark(s)</h3>${promptHTML(o,c)}${(o.options||[]).map(p=>'<p>'+p.key+'. '+esc(p.text)+'</p>').join('')}${btn('Go to question','jump/'+i,'soft')}</article>`).join(''):`<div class="row"><span class="badge">${q.examSlot?.label||({MCQ:'A · Multiple choice',VSA:'B · Very short answer',SA:'C · Short answer',LA:'D · Long answer',CASE_STUDY:'E · Case study'})[q.type||q.containerType]}</span><b>${q.marks} mark${q.marks>1?'s':''}</b></div>
 <h3>Question ${q.examSlot?.number||idx+1} ${q.examSlot?.limit?'':'of '+test.count}</h3>${promptHTML(q,c)}
 ${atLimit(q)?'<aside>Group complete. To change your choice, clear an answer in this group first.</aside>':q.options?q.options.map(o=>btn(`<b>${o.key}</b> ${esc(o.text)}`,'pick/'+o.key,'option '+(a.text===o.key?'picked':''))).join(''):`<div class="answer-title"><strong>Your answer</strong>${btn("Expand answer ↗","expand","soft")}</div><div id="writingArea"><small>Label each part and any OR choice.</small><div id="answerMath" class="eq-editor"></div></div>${pro()?`<div class="row">${btn("Draw answer page","draw","soft")}</div>${photos(idx)}
 <label class="upload">Attach handwritten pages<input id="photo" type="file" accept="image/*" multiple></label>`:'<small>Written practice · Only MCQs are scored on Free.</small>'}`}
 <div class="row">${btn(a.flag?'★ Marked for review':'☆ Mark for review','flag','plain') }${btn('Clear answer','clear','plain') }${btn('Rough work','rough','plain')}${btn('Report question','report/'+idx,'plain')}</div>
 <div class="line">${idx?btn('Previous','jump/'+(idx-1),'soft'):'<span></span>'}${idx<test.count-1?btn('Next '+icon('arrow'),'jump/'+(idx+1)):btn('Finish test','confirm')}</div>`}
 </div><aside class="panel"><strong id="completed"></strong><div id="numbers"></div><small>Green · Answered</small><small>Gold · Marked for review</small></aside></div>`
 if($('#answerMath'))Equations.mount($('#answerMath'),a,value=>{Object.assign(a,value);markDirty();nav()})
 nav();countdown()
}
async function photo(file){
 const pic=await createImageBitmap(file),canvas=document.createElement('canvas')
 const ratio=Math.min(1,1440/Math.max(pic.width,pic.height))
 canvas.width=pic.width*ratio;canvas.height=pic.height*ratio
 const ctx=canvas.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width,canvas.height)
 ctx.drawImage(pic,0,0,canvas.width,canvas.height);pic.close()
 return canvas.toDataURL('image/jpeg',.77)
}
function expandAnswer(){
 const area=$('#writingArea'),parent=area.parentElement,next=area.nextSibling
 const drawer=document.createElement('dialog')
 drawer.className='answer-drawer'
 drawer.setAttribute('aria-label','Expanded answer')
 drawer.innerHTML=`<div class="drawer-top"><b>Question ${idx+1}</b><span class="clock">${icon('clock')}<span class="drawer-clock">${$('#clock').textContent}</span></span><button class="primary" type="button">Done</button></div>
 <div class="drawer-prompt">${promptHTML(test.items[idx],test.code)}</div>`
 document.body.append(drawer)
 // Move the actual controls so selection, formula history and autosave stay shared.
 drawer.append(area)
 drawer.querySelector('button').onclick=()=>drawer.close()
 drawer.onclose=()=>{
  if(parent.isConnected)parent.insertBefore(area,next)
  drawer.remove()
  if(test&&!test.finished&&changed.size)flush().catch(fail)
 }
 drawer.showModal()
 $('#answerMath input').focus({preventScroll:true})
}
function notebook(submitting=false){
 const key='pad-'+test.id+'-'+idx+(submitting?'-answer':'-rough')
 const qIndex=idx,attempt=test
 const title=submitting?'Answer notebook':'Rough work'
 const note=submitting?'Attach this page to include it in your written answer.':'Private to this tab. Nothing here is submitted.'
 const tools=['Pen','Eraser','Undo','Redo','Clear drawing']
 modal(`<section class="pad"><h2>${title} · Q${idx+1} <span class="drawer-clock">${$('#clock').textContent}</span></h2>
 <p id="padStatus" role="status">${note}</p>
 ${submitting?'':`<div id="roughMath" class="eq-editor"></div>`}
 <div class="inktools">${tools.map(t=>'<button type="button" class="soft" data-tool="'+t+'">'+t+'</button>').join('')}</div>
 <canvas width="1100" height="700" aria-label="Draw with your finger, stylus or mouse"></canvas>
 <div class="line"><small>${submitting?'Draw your solution above.':'Use the pen to draw below your notes.'}</small>
 ${submitting?btn('Attach page','attach'):btn('Done','close')}</div></section>`)
 const canvas=$('.pad canvas'),ctx=canvas.getContext('2d')
 // Grow the backing sheet, keeping the same coordinate scale in both axes.
 canvas.height=Math.max(700,Math.ceil(canvas.width*window.innerHeight*.52/Math.max(1,canvas.clientWidth)))
 const control=t=>dialog.querySelector('[data-tool="'+t+'"]')
 const status=msg=>$('#padStatus').textContent=msg
 let working={},strokes=[],redo=[],active=null,tool='Pen'
 try{
  const saved=JSON.parse(sessionStorage.getItem(key)||'{}')
  working=saved.working||{text:saved.text,equations:saved.equations};strokes=saved.strokes||[]
  canvas.height=Math.max(canvas.height,saved.height||700)
 }catch{status('This browser could not restore the last draft.')}
 function save(){
  try{sessionStorage.setItem(key,JSON.stringify({working,strokes,height:canvas.height}))}
  catch{status('Storage full. Keep this window open or copy your notes before closing.')}
 }
 if(!submitting){
  Equations.mount($('#roughMath'),working,value=>{working=value;save()})
 }
 function line(s,from,to){
  ctx.lineCap='round'
  ctx.lineWidth=s.erase?40:5
  ctx.globalCompositeOperation=s.erase?'destination-out':'source-over'
  ctx.strokeStyle='#132e65'
  ctx.beginPath();ctx.moveTo(...from);ctx.lineTo(...to);ctx.stroke()
 }
 function update(){
  control('Pen').setAttribute('aria-pressed',tool==='Pen')
  control('Eraser').setAttribute('aria-pressed',tool==='Eraser')
  control('Undo').disabled=!strokes.length
  control('Redo').disabled=!redo.length
  control('Clear drawing').disabled=!strokes.length||strokes.at(-1).clear
  canvas.style.cursor=tool==='Pen'?'crosshair':'cell'
 }
 function redraw(){
  ctx.clearRect(0,0,canvas.width,canvas.height)
  for(const s of strokes){
   if(s.clear){ctx.clearRect(0,0,canvas.width,canvas.height);continue}
   s.points.forEach((pt,i)=>line(s,s.points[Math.max(0,i-1)],pt))
  }
  update()
 }
 redraw()
 for(const t of tools)control(t).onclick=()=>{
  if(t==='Undo')redo.push(strokes.pop())
  else if(t==='Redo')strokes.push(redo.pop())
  else if(t==='Clear drawing'){strokes.push({clear:true});redo=[]}
  else tool=t
  redraw();save()
 }
 function point(e){
  const r=canvas.getBoundingClientRect()
  return [Math.round((e.clientX-r.left)*canvas.width/r.width),Math.round((e.clientY-r.top)*canvas.height/r.height)]
 }
 canvas.onpointerdown=e=>{
  if(active!==null||e.button!==0)return
  e.preventDefault();canvas.setPointerCapture(e.pointerId);active=e.pointerId
  const pt=point(e),s={erase:tool==='Eraser',points:[pt]}
  strokes.push(s);redo=[];line(s,pt,pt)
 }
 canvas.onpointermove=e=>{
  if(e.pointerId!==active)return
  const s=strokes.at(-1),pt=point(e)
  line(s,s.points.at(-1),pt);s.points.push(pt)
 }
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{
  if(e.pointerId!==active)return
  active=null;update();save()
 }
 if(submitting)dialog.querySelector('[data-go=attach]').onclick=e=>{
  e.stopPropagation()
  if(test!==attempt||test.finished||idx!==qIndex)return
  if(answer(idx).photos.length>=4)return status('Four pages attached. Remove a page before adding another.')
  if(!ctx.getImageData(0,0,canvas.width,canvas.height).data.some(x=>x))return status('Draw your answer before attaching the page.')
  const sheet=document.createElement('canvas')
  sheet.width=canvas.width;sheet.height=canvas.height
  const brush=sheet.getContext('2d')
  brush.fillStyle='white';brush.fillRect(0,0,sheet.width,sheet.height);brush.drawImage(canvas,0,0)
  answer(idx).photos.push(sheet.toDataURL('image/jpeg',.9))
  dialog.close();exam();markDirty();flush().catch(fail)
  try{sessionStorage.removeItem(key)}catch{}
 }
}
function contactPage(){
 main.innerHTML=topLine('Contact us','Send a message to the MarkMigo team. We’ll get back to you using the contact details you provide.')+
 `<section class="panel contact-panel"><form id="contact-form">
 <label>Sender name<input name="name" autocomplete="name" maxlength="100" required placeholder="Your name"></label>
 <label>Sender contact (email or phone number)<input name="contact" autocomplete="email" maxlength="200" required placeholder="name@example.com or phone number"></label>
 <label>Message<textarea name="message" rows="7" maxlength="5000" required placeholder="How can we help you?"></textarea></label>
 <button class="primary wide" type="submit">Send message</button><p id="contact-status" role="status" aria-live="polite"></p>
 </form></section>`
}
async function render(){
 if(test&&!test.finished){track();changed.add(idx);await flush()}
 clearInterval(timer);clearInterval(tick);test=null;$('.answer-drawer')?.close();dialog.close();window.scrollTo(0,0)
 S=await api('state')
 if(S.suspended){
  document.body.classList.remove('taking','menu-open');main.inert=false
  $('header').innerHTML=''
  main.innerHTML='<h2>Account suspended</h2><p>Contact your administrator for help.</p>'+btn('Sign out','logout')
  return
 }
 let [page,v,part]=location.hash.slice(1).split('/')
 shell(page||'home')
 if((page==='plan'&&!pro())||(!student()&&['profile','progress','results','saved'].includes(page))){
  main.innerHTML=topLine(({plan:'Study plan',progress:'Progress',results:'Results',saved:'Saved questions'})[page],page==='plan'?(student()?'Personal study plans are available with Pro.':'Register to explore study tools.'):'Register to save questions and track your results.')+accessPrompt()
  return
 }
 if(page==='profile')profilePage()
 else if(page==='subjects')main.innerHTML=cards()
 else if(page==='papers')papersPage(v,part)
 else if(page==='results')resultsPage()
 else if(page==='plan')planPage()
 else if(page==='saved')savedPage()
 else if(page==='subject'&&S.subjects[v])subject(v)
 else if(page==='progress')progress()
 else if(page==='admin'&&S.user.role==='admin')adminPage(v)
 else if(page==='contact')contactPage()
 else if(page==='exam'){
  test=await api('open',{id:v})
  if(test.finished){
   draft(v,'delete');review(test)
   if(part!=null)document.querySelectorAll('#grading > article')[Number(part)]?.scrollIntoView({block:'start'})
   return
  }
  const pending=await draft(v,'get')
  idx=test.current;whole=false;deadlineSent=false;clockStart=Date.now();skew=test.serverTime-clockStart/1000
  changed.clear()
  if(pending){
   Object.assign(test.answers,pending.answers);idx=pending.current
   Object.keys(pending.answers).forEach(i=>changed.add(+i))
   notify('Recovered unsaved answers on this device.')
  }
  exam();timer=setInterval(countdown,500)
  if(pending)flush().catch(fail)
  tick=setInterval(()=>{if(!saving){track();changed.add(idx);flush().catch(()=>{})}},15000)
 }else home()
}
function go(path){dialog.close();if(location.hash==='#'+path)return render();location.hash=path}
function fail(e){notify(e.message==='Failed to fetch'?'Connection lost. Keep this tab open while we reconnect.':e.message)}
window.onhashchange=()=>render().catch(e=>{fail(e);if(location.hash.startsWith('#exam/')&&!test)go('home')})
window.onbeforeunload=e=>{if(changed.size||saving){e.preventDefault();e.returnValue=''}}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&test&&!test.finished){track();changed.add(idx);flush().catch(()=>{})}})
document.onchange=async e=>{
 let el=e.target
 if(el.id==='codes')adminList()
 if(el.id==='review-jump'&&el.value!==''){
  document.querySelectorAll('#grading > article')[Number(el.value)]?.scrollIntoView({block:'start'})
  el.value=''
 }
 if(el.id==='paper-filter')go('papers/'+el.value+'/'+(location.hash.split('/')[2]||'quick'))
 if(el.id==='group')dialog.querySelectorAll('[name=chapters]').forEach(b=>b.checked=S.subjects[currentCode].groups[el.value]?.chapters.includes(b.value)||false)
 if(el.id==='photo'){
  const i=idx,t=test
  try{
   if(answer(i).photos.length+el.files.length>4)throw Error('Attach up to four pages.')
   let images=await Promise.all([...el.files].map(photo))
   if(test!==t||t.finished)return
   answer(i).photos.push(...images);changed.add(i);backup();if(idx===i)exam();await flush()
  }catch(e){fail(e)}
 }
}
document.onsubmit=async e=>{
 e.preventDefault()
 const form=e.target,d=new FormData(form),values=Object.fromEntries(d),mode=form.dataset.mode
 const button=form.querySelector('button');button.disabled=true
 try{
 if(form.id==='membership'||form.id==='limits'){
  const change=form.id==='limits'?{action:'limits',quick:Number(values.quick),mixed:Number(values.mixed)}:
   {action:values.action,user:values.user,expires:values.until?Date.parse(values.until+'T23:59:59+05:30')/1000:null}
  await api('access',change);dialog.close();await render();notify('Access settings updated')
 }else if(form.id==='student-profile'){
  await api('update-profile',{name:values.name,phone:values.phone||'',class_grade:values.class_grade||'',school_name:values.school_name||'',guardian_name:values.guardian_name||'',guardian_phone:values.guardian_phone||''})
  await render();notify('Profile updated successfully')
 }else if(form.id==='study-plan'){
  await api('plan',{goal:Number(values.goal),days:d.getAll('day')})
  await render();notify('Study plan saved')
 }else if(form.id==='question-report'){
  const res=await api('report',{...values,id:form.dataset.attempt,position:Number(form.dataset.position)})
  if(form.isConnected)dialog.close()
  notify(res.duplicate?'You already reported this question.':'Thank you. Your report was sent for review.')
 }else if(form.id==='auth'){
  if(mode==='login'||mode==='register'){
   const res=await api('request',values);auth('verify');$('#info').textContent='Local demo code · '+res.localCode;return
  }
  if(mode==='adminlogin'){await api('admin-login',values);await go('admin')}else{await api('verify',values);await go('home')}
 }else if(form.id==='custom'){
  const res=await api(mode,{...values,chapters:d.getAll('chapters'),code:currentCode})
  await go(mode==='create'?'admin/papers':'exam/'+res.id)
 }else if(form.id==='contact-form'){
  const response=await api('contact',{name:values.name,contact:values.contact,message:values.message})
  form.reset()
  const status=$('#contact-status')
  if(status)status.textContent='Thank you. Your message has been sent to the MarkMigo team.'
 }else if(form.id==='grading'){
  let grades={}
  for(let [k,v] of d)if(k.startsWith('m')&&v!=='')grades[k.slice(1)]={marks:+v,feedback:d.get('f'+k.slice(1))}
  await api('mark',{id:test.id,grades});await render();notify('Evaluation saved')
 }
 }catch(e){if(form.id==='auth')$('#info').textContent=e.message;else if(dialog.open)dialog.querySelector('p').textContent=e.message;else fail(e)}finally{button.disabled=false}
}
document.onclick=async e=>{
 const b=e.target.closest('[data-go]');if(!b||b.disabled)return
 e.preventDefault()
 const path=b.dataset.go,[action,v,...rest]=path.split('/')
 b.disabled=true
 try{
 if(action==='menu'){toggleSidebar(true);return}
 if(action==='google'){const r=await fetch('/auth/google',{cache:'no-store'});const data=await r.json();if(!r.ok)throw Error(data.error||'Google sign-in is unavailable.');location.assign(data.url);return}
 if(document.body.classList.contains('menu-open'))toggleSidebar(false)
 if(action==='hide-menu'){$('#menu-toggle').focus();return}
 if(action==='unavailable'){modal(accessPrompt());return}
 if(action==='upgrade'){upgrade();return}
 if(action==='manage'){manage(v);return}
 if(action==='saveditem'){
  const position=Number(rest[0]),{item:q,code}=await api('saved-question',{id:v,position})
  modal('<h2>Saved question</h2>'+promptHTML(q,code)+(q.options||[]).map(o=>'<p>'+esc(o.key)+'. '+esc(o.text)+(q.answer===o.key?' ✓ Correct':'')+'</p>').join('')+'<p>'+esc(q.explanation)+'</p>'+btn('Remove bookmark','unsave/'+v+'/'+position,'soft'))
  return
 }
 if(action==='unsave'){
  await api('bookmark',{id:v,position:Number(rest[0]),save:false});await render();return
 }
 if(action==='themes'){themePicker();return}
 if(action==='theme'){selectTheme(v);return}
 if(action==='bookmark'){await bookmark(b,Number(v));return}
 if(action==='close')dialog.close()
 else if(action==='report')reportDialog(Number(v))
 else if(action==='reported'){
  const {question:q,code}=await api('report-question',{id:v})
  modal('<h2>Reported question</h2>'+promptHTML(q,code)+(q.options||[]).map(o=>'<p>'+esc(o.key)+'. '+esc(o.text)+(o.key===q.answer?' ✓':'')+'</p>').join('')+'<p>'+esc(q.explanation)+'</p>')
 }
 else if(action==='resolve'){
  await api('resolve-report',{id:v});await render();notify('Report resolved')
 }
 else if(action==='zoomscan'){
  const zoom=b.getAttribute('aria-pressed')!=='true'
  b.setAttribute('aria-pressed',String(zoom))
  b.style.width=zoom?'200%':'100%'
  b.style.cursor=zoom?'zoom-out':'zoom-in'
 }
 else if(action==='expand')expandAnswer()
 else if(['login','register','adminlogin'].includes(action))auth(action)
 else if(action==='sample'){$('input[name=email]').value='student@example.test';$('#auth').requestSubmit()}
 else if(action==='contact'){await go('contact')}
 else if(action==='how')modal(`<h2>How it works</h2><h3>1. Pick a subject</h3><p>Start with three free sets per subject. No account needed.</p><h3>2. Take a timed test</h3><p>Change answers or flag questions before submitting.</p><h3>3. Learn from your score</h3><p>${student()?'Free accounts get full MCQ explanations. Pro adds chapter practice and manual written review.':'Review your score and sample explanations. Register to save results and practise more.'}</p>${btn('Choose a subject','subjects')}`)
 else if(action==='choose')modal(`<h2>Pick a subject</h2><p>10 MCQs · 15 minutes · Free</p>${Object.keys(S.subjects).map(c=>btn(sym(c)+name(c)+icon('arrow'),'subject/'+c,'card wide')).join('')}`)
 else if(action==='instructions'||['fresh','wrong'].includes(action)){
  const p=action==='instructions'?S.papers.find(p=>p.id==v):null
  modal(`<h2>${p?esc(p.title):action==='wrong'?'Practise my mistakes':'Fresh practice'}</h2><p>${name(p?p.code:v)} · ${p?paperSize(p)+' · '+p.total+' marks · '+p.duration:'Up to 10 MCQs · 15'} min</p>
  <p>${p&&p.required<p.count?`Complete ${p.required} responses. Follow the choice limits shown for each group.`:"Attempt every question. Follow the printed choices within each question."} The clock keeps running if you leave. Saved answers submit automatically when time runs out.</p>
  ${p&&p.mode!=='quick'?`<p>${p.mode==='mixed'?'This is a shorter MarkMigo practice set. ':''}${['041','241'].includes(p.code)?'Show your working. Use π = 22/7 unless stated otherwise. ':''}Label subparts and choices. ${pro()?'Written answers can be reviewed by a teacher.':'Written answers are for practice. Only MCQs are scored.'} ${p.code==='041'?'':'Some scans are awaiting final review. Follow the on-screen numbering.'}</p>`:''}
  ${btn('Start test '+icon('arrow'),'begin/'+action+'/'+v,'primary wide')}`)
 }else if(action==='begin'){
  const res=await api('start',v==='instructions'?{paper:+rest[0]}:{code:rest[0],mode:'quick',mistakes:v==='wrong'})
  await go('exam/'+res.id)
 }else if(action==='custom'||action==='focus')custom(v,false,rest.join('/'))
 else if(action==='create')custom(currentCode,true)
 else if(action==='logout'){await api('logout');await go('home')}
 else if(action==='publish'){await api('publish',{id:v});await render()}
 else if(action==='preview'||action==='replace'){
  const r=await api(action,{id:v,index:rest[0]})
  const editable=!S.papers.find(p=>p.id==v).published
  const scroll=action==='replace'?dialog.scrollTop:0
  modal('<h2>Paper preview</h2><p>'+(editable?'Replace a question with another in the same chapter.':'Unpublish to edit this set.')+'</p>'+r.items.map((q,i)=>`<h3>${esc(q.examSlot?.label||"")} ${q.examSlot?.number||i+1} · ${q.marks} mark(s)</h3>${promptHTML(q,q.subject)}${(q.options||[]).map(o=>'<p>'+o.key+' · '+esc(o.text)+(q.answer===o.key?' ✓':'')+'</p>').join('')}${editable?btn('Replace question','replace/'+v+'/'+i,'soft'):''}`).join(''))
  dialog.scrollTop=scroll
 }else if(action==='print')window.print()
 else if(action==='rough'||action==='draw')notebook(action==='draw')
 else if(action==='confirm')modal(`<h2>Submit your test?</h2><p>${test.items.filter((q,i)=>answered(i)).length} of ${test.required} answered · ${Object.values(test.answers).filter(a=>a.flag).length} marked for review.</p><p>You won’t be able to edit answers after submission.</p><div class="row">${btn('Keep working','close','soft')}${btn('Submit test','submit')}</div>`)
 else if(action==='submit'){changed.add(idx);await flush(true)}
 else if(['flag','pick','clear','jump','whole','remove'].includes(action)){
  track();changed.add(idx)
  if(action==='jump'){idx=+v;whole=false;window.scrollTo(0,0)}
  if(action==='whole')whole=!whole
  if(action==='flag')answer(idx).flag=!answer(idx).flag
  if(action==='remove')answer(idx).photos.splice(+v,1)
  if(action==='pick')answer(idx).text=v
  if(action==='clear'){answer(idx).text='';answer(idx).equations=[];answer(idx).finalLine=-1;answer(idx).editLine=-1;answer(idx).photos=[]}
  exam();markDirty();if(action==='pick'||action==='jump')await flush()
 }else await go(path)
 }catch(e){if(dialog.open&&dialog.querySelector('p'))dialog.querySelector('p').textContent=e.message;else fail(e)}finally{b.disabled=false}
}
render().then(()=>{if(location.pathname==='/admin'||location.pathname==='/admin/'){if(S.user.role==='admin')go('admin');else auth('adminlogin')}}).catch(e=>{fail(e);if(location.hash.startsWith('#exam/'))go('home')})
