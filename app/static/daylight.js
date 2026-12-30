const qDaylight=s=>document.querySelector(s)
 const navigationIcons={
  "lock":"M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 5v2",
  "unlock":"M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0m-4 8v2",
  "palette":"M12 3a9 9 0 1 0 0 18c3 0-1-5 3-5h2a5 5 0 0 0 4-5c0-4-4-8-9-8ZM7 12h.1M10 8h.1M15 8h.1M17 12h.1",
  "home": "M3 10 12 3l9 7v10H15v-7H9v7H3z",
  "book": "M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15",
  "file": "M8 4H4v17h16V4h-4M8 2h8v5H8zM8 12h8M8 16h5",
  "chart": "M4 20v-6m6 6V9m6 11V4M3 21h18",
  "calendar": "M3 5h18v16H3zM8 3v5m8-5v5M3 11h18M8 15h2m4 0h2",
  "bookmark": "M6 3h12v18l-6-4-6 4z",
  "history": "M4 10a8.5 8.5 0 1 1 1 7M4 4v6h6m2-3v6l4 2",
  "arrow": "M4 12h16m-6-6 6 6-6 6",
  "next": "m9 5 7 7-7 7",
  "back": "M20 12H4m6-6-6 6 6 6",
  "menu": "M3 6h18M3 12h18M3 18h18",
  "close": "m5 5 14 14M5 19 19 5",
  "check": "m5 12 5 5L20 6",
  "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  "clock": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2",
  "target": "M21 12a9 9 0 1 1-9-9m5 9a5 5 0 1 1-5-5m0 5 8-8m-3-2v5h5",
  "help": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M9 9a3 3 0 1 1 5 2l-2 2v1m0 3h.01",
  "math": "M3 13h3l3 6L14 4h8m-7 8 6 7m-6 0 6-7",
  "science": "M8 3h8m-6 0v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M8 13q4 3 8 0m-5 4h.1m3-1h.1",
  "globe": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M3 12h18M12 3q-8 9 0 18 8-9 0-18",
  "pc": "M3 4h18v13H3zM12 17v4m-5 0h10M9 8l-2 2 2 2m6-4 2 2-2 2",
  "basic": "M5 2h14v20H5zM8 6h8v3H8zM9 13h.1m3 0h.1m3 0h.1M9 17h.1m3 0h.1m3 0h.1",
  "flag": "M5 22V4q4-3 8 0t7 0v10q-3 3-7 0t-8 0",
  "spark": "M12 2q0 10 10 10-10 0-10 10 0-10-10-10 10 0 10-10",
  "play": "M6 4v16l14-8z",
  "plus": "M4 12h16M12 4v16",
  "logout": "M10 3H4v18h6m-1-9h12m-5-5 5 5-5 5"
}
const themeArt={
apex:`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 270">
<defs>
<linearGradient id="body" x2=".25" y2="1"><stop stop-color="#fff5a9"/><stop offset=".3" stop-color="#ffbc37"/><stop offset=".6" stop-color="#fc5820"/><stop offset=".95" stop-color="#be2a10"/></linearGradient>
<linearGradient id="glass" x2=".3" y2="1"><stop stop-color="#8dabbd"/><stop offset=".3" stop-color="#354458"/><stop offset="1" stop-color="#101721"/></linearGradient>
<pattern id="flag" width="32" height="32" patternUnits="userSpaceOnUse" patternTransform="skewX(-28)"><path fill="#fff" d="M0 0h16v16H0zM16 16h16v16H16z"/></pattern>
<g id="rim"><circle r="36" fill="#11141c" stroke="#090b12" stroke-width="5"/><circle r="29" fill="#303744" stroke="#5c6371" stroke-width="2"/><circle r="24" fill="#111720" stroke="#d5dce5" stroke-width="1.6"/><circle r="18" fill="#535b68"/><path d="M11-16Q24-3 16 13L9 9V-9Z" fill="#ff5d22"/>
<path transform="rotate(0)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(40)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(80)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(120)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(160)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(200)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(240)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(280)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/><path transform="rotate(320)" d="M-3-4-6-24H0L3-5Z" fill="#131920" stroke="#8793a2" stroke-width="1.3"/>
<circle r="6" stroke="#bac8d6" stroke-width="2" fill="#121721"/></g>
</defs>
<path d="m65 225 178-221h168L237 225z" fill="#ff5c1d" opacity=".12"/>
<path d="m130 209 161-204h8L138 209zM180 226 340 22h55L235 226z" fill="#ff6721" opacity=".4"/>
<path d="M231 10h159v110H135z" fill="url(#flag)" opacity=".17"/>
<g transform="rotate(-6 200 151)">
<ellipse cx="197" cy="207" rx="185" ry="12" fill="#090f1a" opacity=".7"/>
<path fill="#080e19" d="M20 182 76 142l252-21 35 37-12 29-55 6-128 6-105 2-42-7z"/>
<path d="M316 104V84h17l2 21M291 87V75l83-4v12z" fill="#10151c" stroke="#727a86" stroke-width="1.5"/>
<path fill="url(#body)" d="M18 175 40 143Q46 137 125 120L182 86Q205 74 261 80L314 99 353 108 364 132 360 166 337 178Q344 126 306 124 279 123 270 182L181 195Q183 140 151 139 117 136 112 201L22 192Z"/>
<path d="M132 122 184 90Q195 84 230 85L199 121Z" fill="url(#glass)"/>
<path d="M208 120 238 85 257 85 293 106Z" fill="#141c28"/><path d="m215 116 25-28h12l-4 23z" fill="url(#glass)"/>
<path d="M128 122 193 114 209 117 287 104 274 110 198 127 184 153Q167 126 132 135L39 150Z" fill="#ffa525"/>
<path d="M55 141 118 126 146 127 102 141Z" fill="#ffdf75"/><path d="M104 131 62 141 80 142 120 130Z" fill="#303747"/>
<path d="M17 171 40 147 125 147 110 195 18 188Z" fill="url(#body)"/>
<path d="M23 167 87 167 76 185 20 181Zm65 17 14-18h10l-5 20Z" fill="#10161e"/>
<path d="m25 158 27-1-13 6-18-1zm47 1 50-15-16 16-25 3z" fill="#1c2430"/>
<path d="m80 158 31-9-8 7-19 4m-58 0h17" stroke="#edffff" stroke-width="3"/>
<path d="m12 186 97 7 5 8-101-8zM182 185l80-32-10 21 18 2-93 18z" fill="#151b24"/>
<path d="m188 178 75-40 14-16-18 38z" fill="#a2200b"/><path d="m234 151 36-25-10 22-24 14z" fill="#351d20"/>
<path d="m186 181 66-11-75 18M288 115l59-6-26-7z" fill="#ffb431"/>
<path d="m196 122-10-7 1-6 19 1 5 9z" fill="#191f29"/>
<path d="M343 119h15l3 7-17-1z" fill="#ffdc90"/>
<use href="#rim" transform="translate(147 176) scale(.82 1)"/><use href="#rim" transform="translate(306 157) scale(.76 .92)"/>
<path d="m158 132 41-8m96-8 31 2" stroke="#ffe8af" stroke-width="2"/>
</g><path d="m182 239 197-20m-91 22 93-9" stroke="#ff8349" stroke-width="2" opacity=".8"/>
</svg>`,
bloom:`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 270">
<defs>
<linearGradient id="p" x2=".8" y2="1"><stop stop-color="#fff3ef"/><stop offset=".4" stop-color="#ffb1c4"/><stop offset=".78" stop-color="#e47899"/><stop offset="1" stop-color="#b74575"/></linearGradient>
<linearGradient id="t" x2="1" y2="1"><stop stop-color="#e778a3"/><stop offset=".5" stop-color="#a6396c"/><stop offset="1" stop-color="#ffb9ce"/></linearGradient>
<g id="fl"><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(0)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(51.42857142857143)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(102.85714285714286)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(154.28571428571428)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(205.71428571428572)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(257.14285714285717)"/><ellipse cy="-15" ry="15" rx="9" fill="currentColor" transform="rotate(308.57142857142856)"/><circle r="10" fill="#f6a634"/><circle r="6" fill="#ffdb65"/></g>
<g id="cup"><rect x="-24" y="-42" width="48" height="84" rx="23" fill="#943669"/><rect x="-21" y="-44" width="42" height="86" rx="20" fill="url(#t)"/><ellipse cx="-11" rx="28" ry="45" fill="url(#p)"/><ellipse cx="-16" rx="20" ry="33" stroke="#ffe8ed" stroke-width="2" fill="#ffd3dc"/><path d="M-16 12q-23-23-10-27 7-2 10 5 4-7 10-5 14 4-10 27" fill="#df6488"/></g>
</defs>
<path d="M57 82Q76 3 186 28T325 90Q378 179 283 220T102 239Q2 207 57 82" fill="#f6b5cc" opacity=".5"/>
<path d="M80 181Q27 86 86 51T197 39Q291 12 317 98T251 230Q118 265 80 181" fill="none" stroke="white" stroke-width="2"/>
<ellipse cx="188" cy="231" rx="117" ry="13" fill="#d48aa9" opacity=".28"/>
<use href="#fl" transform="translate(74 85) rotate(12) scale(1.2)" color="#fff9ec"/><use href="#fl" transform="translate(286 77) rotate(-18)" color="#f78baa"/>
<use href="#fl" transform="translate(317 160) scale(.82)" color="#fff"/><use href="#fl" transform="translate(91 199) rotate(24)" color="#ee7093"/>
<g transform="rotate(16 180 145)">
<path d="M105 164C66-5 294-5 266 165" fill="none" stroke="#a63c6c" stroke-width="27"/>
<path d="M102 155C66-12 294-12 266 159" fill="none" stroke="url(#p)" stroke-width="23"/>
<path d="M114 90C136 21 219 21 250 77" stroke="#fff5f4" stroke-width="5" stroke-linecap="round" fill="none"/>
<path d="m91 128 23-3m140-1 24 4" stroke="#ffdc74" stroke-width="12"/>
<use href="#cup" transform="translate(119 181) rotate(-16) scale(-1 1)"/>
<use href="#cup" transform="translate(247 178) rotate(16) scale(1.14)"/>
<path d="M115 146q-15 2-12 24t5 21m141-48q14 0 12 20t-6 26" fill="none" stroke="#fff2ef" stroke-width="6" stroke-linecap="round"/>
</g>
<g fill="#9e466f"><path d="M53 131v28a9 6-25 1 1-4-4v-24l23-7v23a9 6-25 1 1-4-4v-11z"/><path d="M186 117v32a10 7-25 1 1-5-5v-31q16 4 17 20-5-9-12-10"/></g>
<path d="M121 13q0 16 14 16-14 0-14 16 0-16-14-16 14 0 14-16m163 175q0 19 19 19-19 0-19 19 0-19-19-19 19 0 19-19" fill="#fff"/>
<use href="#fl" transform="translate(175 216) scale(.67)" color="#fff5e2"/>
</svg>`,
orbit:`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 370 270">
<defs>
<linearGradient id="planet" x2=".65" y2=".94"><stop stop-color="#befdf2"/><stop offset=".32" stop-color="#5ed8d7"/><stop offset=".72" stop-color="#228aa8"/><stop offset="1" stop-color="#244774"/></linearGradient>
<linearGradient id="ship" x2="1" y2="0"><stop stop-color="#89bfd8"/><stop offset=".42" stop-color="#fff"/><stop offset=".77" stop-color="#e3ecf6"/><stop offset="1" stop-color="#6394b2"/></linearGradient>
<clipPath id="world"><circle r="78"/></clipPath>
<path id="star" d="M0-11Q0 0 10 0 0 0 0 11 0 0-10 0 0 0 0-11" fill="#fff6be"/>
</defs>
<circle cx="12" cy="12" r="1" fill="#fff" opacity="0.3"/><circle cx="129" cy="19" r="1.45" fill="#fff" opacity="0.5"/><circle cx="246" cy="40" r="1.9" fill="#fff" opacity="0.7"/><circle cx="13" cy="75" r="1" fill="#fff" opacity="0.9000000000000001"/><circle cx="130" cy="124" r="1.45" fill="#fff" opacity="0.3"/><circle cx="247" cy="187" r="1.9" fill="#fff" opacity="0.5"/><circle cx="14" cy="21" r="1" fill="#fff" opacity="0.7"/><circle cx="131" cy="112" r="1.45" fill="#fff" opacity="0.9000000000000001"/><circle cx="248" cy="217" r="1.9" fill="#fff" opacity="0.3"/><circle cx="15" cy="93" r="1" fill="#fff" opacity="0.5"/><circle cx="132" cy="226" r="1.45" fill="#fff" opacity="0.7"/><circle cx="249" cy="130" r="1.9" fill="#fff" opacity="0.9000000000000001"/><circle cx="16" cy="48" r="1" fill="#fff" opacity="0.3"/><circle cx="133" cy="223" r="1.45" fill="#fff" opacity="0.5"/><circle cx="250" cy="169" r="1.9" fill="#fff" opacity="0.7"/><circle cx="17" cy="129" r="1" fill="#fff" opacity="0.9000000000000001"/><circle cx="134" cy="103" r="1.45" fill="#fff" opacity="0.3"/><circle cx="251" cy="91" r="1.9" fill="#fff" opacity="0.5"/><circle cx="18" cy="93" r="1" fill="#fff" opacity="0.7"/><circle cx="135" cy="109" r="1.45" fill="#fff" opacity="0.9000000000000001"/><circle cx="252" cy="139" r="1.9" fill="#fff" opacity="0.3"/><circle cx="19" cy="183" r="1" fill="#fff" opacity="0.5"/><circle cx="136" cy="241" r="1.45" fill="#fff" opacity="0.7"/><circle cx="253" cy="70" r="1.9" fill="#fff" opacity="0.9000000000000001"/><circle cx="20" cy="156" r="1" fill="#fff" opacity="0.3"/><circle cx="137" cy="13" r="1.45" fill="#fff" opacity="0.5"/><circle cx="254" cy="127" r="1.9" fill="#fff" opacity="0.7"/><circle cx="21" cy="12" r="1" fill="#fff" opacity="0.9000000000000001"/><circle cx="138" cy="154" r="1.45" fill="#fff" opacity="0.3"/><circle cx="255" cy="67" r="1.9" fill="#fff" opacity="0.5"/><circle cx="22" cy="237" r="1" fill="#fff" opacity="0.7"/><circle cx="139" cy="178" r="1.45" fill="#fff" opacity="0.9000000000000001"/><circle cx="256" cy="133" r="1.9" fill="#fff" opacity="0.3"/><circle cx="23" cy="102" r="1" fill="#fff" opacity="0.5"/><circle cx="140" cy="85" r="1.45" fill="#fff" opacity="0.7"/>
<use href="#star" x="113" y="38"/><use href="#star" x="307" y="213"/><use href="#star" x="38" y="159"/>
<g transform="translate(176 154) rotate(-21)">
<ellipse rx="142" ry="28" fill="none" stroke="#ffb66d" stroke-width="12"/>
<circle r="78" fill="url(#planet)"/>
<g clip-path="url(#world)" fill="none" stroke-linecap="round">
<path d="M-83-40Q-21-9 86-40M-100-15Q-17 8 79-12M-80 38Q-1 54 95 26" stroke="#c6f5ea" opacity=".33" stroke-width="9"/>
<path d="M-14-43q49 12 91-7M-80-19q30 16 74 10M25 50q34 0 50-10" stroke="#157f91" opacity=".5" stroke-width="8"/>
<path d="M-70-59Q1-24 62-52" stroke="#fff" opacity=".56" stroke-width="4"/>
</g>
<path d="M-142 0A142 28 0 0 0 142 0" stroke="#ffd08a" stroke-width="12" fill="none"/>
<path d="M-150 0A150 35 0 0 0 150 0" stroke="white" opacity=".65" stroke-width="2" fill="none"/></g>
<circle cx="59" cy="74" r="14" fill="#ffb563"/><path d="M50 64q0 18 21 14a14 14 0 0 1-21-14" fill="#e78550"/>
<g transform="translate(276 76) rotate(41)">
<path d="M-10 33Q-24 65 0 82 22 58 10 33" fill="#ff8053"/><path d="M-7 40Q-9 56 0 70 10 56 7 40" fill="#ffdf7a"/>
<path d="M-24 2Q-47 8-47 48L-14 32H14L47 48Q47 8 24 2" fill="#fe8154" stroke="#ff9f65" stroke-width="2"/>
<path d="M-18 28h36v14h-36z" fill="#44638b"/>
<path d="M0-72Q-44-32-21 32h42Q44-32 0-72" fill="url(#ship)"/>
<path d="M0-72Q-13-60-19-43H19Q13-60 0-72" fill="#fb7452"/>
<circle cy="-12" r="17" fill="#426285"/><circle cy="-12" r="13" fill="#49cbdf"/><path d="M-8-14Q-7-20 0-21" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
<path d="M0 8Q-8 23 0 51 8 23 0 8" fill="#fc7756"/></g>
</svg>`
}
const palettes={
 daylight:['Daylight','Lavender · Books and pencils'],
 apex:['Apex','Charcoal · Track racing'],
 bloom:['Bloom','Rose · Music and flowers'],
 orbit:['Orbit','Teal · Space exploration']
}
let chosenTheme='daylight'
function themeKey(){return 'markmigo.theme.'+(S.user.role==='guest'?'guest':S.user.id)}
function themeImage(id){
 return id==='daylight'?'/books.svg':'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(themeArt[id])
}
function showTheme(id){
 chosenTheme=Object.hasOwn(palettes,id)?id:'daylight'
 document.documentElement.dataset.theme=chosenTheme
 const picture=qDaylight('.dl-hero img')
 if(picture)picture.src=themeImage(chosenTheme)
}
function restoreTheme(){
 let id='daylight'
 if(student())try{id=localStorage.getItem(themeKey())}catch{}
 showTheme(id)
}
function themePicker(){
 modal(`<h2>Choose your theme</h2><p>Pick a look for this browser. Your tests and progress stay the same.</p>
 <div class="theme-list">${Object.entries(palettes).map(([id,[label,description]])=>
 `<button type="button" class="theme-option" data-go="theme/${id}" aria-pressed="${id===chosenTheme}">
 <span class="theme-swatch ${id}"><img alt="" src="${themeImage(id)}"></span>
 <span><strong>${label}</strong><small>${description}</small></span>${id===chosenTheme?icon('check'):''}</button>`).join('')}</div>`)
}
function selectTheme(id){
 showTheme(id)
 dialog.close()
 let saved=true
 try{localStorage.setItem(themeKey(),chosenTheme)}catch{saved=false}
 notify(palettes[chosenTheme][0]+(saved?' theme selected':' applied. Browser storage is unavailable.'))
}
const order=['041','086','087','184','241','402']
const formats={quick:'Quick tests',mixed:'Practice sets',board:'Full mocks'}
const weekdays=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
const narrow=window.matchMedia('(max-width:990px)')
const displayDate=(d,opts={day:'numeric',month:'short',weekday:'short'})=>d.toLocaleDateString('en-IN',opts)
function toggleSidebar(open){
 const sidebar=qDaylight('#sidebar')
 if(!sidebar)return
 document.body.classList.toggle('menu-open',open)
 sidebar.inert=narrow.matches&&!open
 main.inert=open
 qDaylight('.mobile-bar').inert=open
 qDaylight('#menu-toggle').setAttribute('aria-expanded',String(open))
 if(open)qDaylight('#menu-close').focus()
}
narrow.addEventListener('change',()=>toggleSidebar(false))
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&document.body.classList.contains('menu-open')){
  toggleSidebar(false);qDaylight('#menu-toggle').focus()
 }
})
function shell(page){
 restoreTheme()
 document.body.classList.remove('taking','menu-open')
 main.inert=false
 const guest=S.user.role==='guest',admin=S.user.role==='admin'
 const active=({subject:'subjects',exam:admin?'admin':'results'})[page]||page
 const initials=esc(S.user.name.trim().split(/\s+/).slice(0,2).map(s=>s[0]).join('').toUpperCase())
 const avatar=`<span class="avatar">${initials}</span>`
 const item=(path,key,label,count)=>`<a href="#${path}" ${active===path?'aria-current="page"':''}>${icon(key)}${label}${count?`<b>${count}</b>`:''}</a>`
 const signIn=guest
 qDaylight('header').innerHTML=`<div class="mobile-bar"><button id="menu-toggle" aria-controls="sidebar" aria-label="Open navigation" data-go="menu">${icon('menu')}</button>${logo}</div>
 <div class="scrim" data-go="hide-menu"></div>
 <div id="sidebar"><div class="sidebar-brand">${logo}<button id="menu-close" aria-label="Close navigation" data-go="hide-menu">${icon('close')}</button></div>
 <nav aria-label="Portal"><span class="kicker">Study</span>
 ${item('home','home','Dashboard')}${item('subjects','book','Subjects')}${item('papers','file','Mock tests')}${item('plan','calendar','Study plan')}
 <span class="kicker">My learning</span>${student()?item('profile','grid','My profile'):''}${item('progress','chart','Progress')}${item('results','history','Results')}${item('saved','bookmark','Saved questions',S.bookmarks.length)}
 ${admin?item('admin','grid','Administration',S.reports.filter(r=>!r.resolved).length):''}</nav>
 <div class="side-bottom">${student()?btn(icon('palette')+'Themes','themes','plain'):''}${btn(icon('help')+'Help','how','plain')}
 ${btn('Contact us','contact','plain')}
 <div class="profile">${avatar}<div><strong>${esc(S.user.name)}</strong><small>${admin?'Administrator':student()?planLabel(S.access):'CBSE · Class 10'}</small></div>
 ${guest?'':'<button title="Sign out" aria-label="Sign out" data-go="logout">'+icon('logout')+'</button>'}</div></div></div>`
 qDaylight('header').querySelectorAll('a').forEach(a=>a.onclick=()=>toggleSidebar(false))
 toggleSidebar(false)
 document.title='MarkMigo · '+(qDaylight('nav [aria-current]')?.firstChild?.nextSibling?.textContent||'Class 10')
}
const topLine=(title,description,action='')=>`<div class="dl-heading"><div><h1>${title}</h1><p>${description}</p></div>${action}</div>`
const panelHead=(label,path,text)=>`<div class="dl-head"><h2>${label}</h2>${path?btn(text+' '+icon('next'),path,'plain'):''}</div>`
const available=c=>[...S.papers,...S.locked].filter(p=>p.code===c&&p.published)
function subjectTiles(){
 return `<div class="subject-tiles">${order.map(c=>btn(`${sym(c)}<span><strong>${esc(name(c))}</strong><small>${available(c).filter(p=>!p.requires).length} unlocked · ${c}</small></span>${icon('next')}`,'subject/'+c,'dl-tile')).join('')}</div>`
}
function cards(){
 return topLine('Subjects','Choose a subject to practise chapters or start a paper.')+`<section class="surface all-subjects">${subjectTiles()}</section>`
}
function week(){
 const today=new Date()
 const days=weekdays.map((label,i)=>{const d=new Date(today);d.setDate(today.getDate()-(today.getDay()+6)%7+i);return d})
 const done=new Set(S.history.filter(r=>r.finished&&r.done).map(r=>new Date(r.finished*1000).toDateString()))
 const count=days.filter(d=>done.has(d.toDateString())).length,goal=S.plan.goal
 const left=goal-count
 return `<section class="surface weekly">${panelHead('Weekly goal','plan','Plan')}
 <div class="row"><div class="goal-ring" style="--percent:${Math.min(100,100*count/goal)}%"><strong>${count}/${goal}</strong></div><div><h3>${left<=0?'Goal reached!':left===1?'Almost there!':count?'Keep going!':'Start your week'}</h3><p>${left>0?`${left} more study ${left===1?'day':'days'} to hit your goal.`:'You reached your study goal this week.'}</p></div></div>
 <div class="daybar">${days.map((d,i)=>{const completed=done.has(d.toDateString());return `<span class="${completed?'achieved ':''}${d.toDateString()===today.toDateString()?'today':''}" aria-label="${weekdays[i]} ${completed?'completed':'incomplete'}">${weekdays[i][0]}<i>${completed?icon('check'):d.getDate()}</i></span>`}).join('')}</div></section>`
}
function startBoardCountdown(){
 const target=new Date('2027-02-16T10:30:00+05:30').getTime()
 const update=()=>{
  const el=qDaylight('#board-exam-countdown')
  if(!el){clearInterval(window.markmigoBoardTicker);window.markmigoBoardTicker=null;return}
  const remaining=target-Date.now()
  if(remaining<=0){el.innerHTML='<div class="board-countdown-done">CBSE Class 10 board examinations have started.</div>';clearInterval(window.markmigoBoardTicker);window.markmigoBoardTicker=null;return}
  el.querySelector('[data-days]').textContent=Math.floor(remaining/86400000)
  el.querySelector('[data-hours]').textContent=String(Math.floor(remaining%86400000/3600000)).padStart(2,'0')
  el.querySelector('[data-minutes]').textContent=String(Math.floor(remaining%3600000/60000)).padStart(2,'0')
  el.querySelector('[data-seconds]').textContent=String(Math.floor(remaining%60000/1000)).padStart(2,'0')
 }
 clearInterval(window.markmigoBoardTicker);update();window.markmigoBoardTicker=setInterval(update,1000)
}
function home(){
 const role=S.user.role,active=S.history.find(r=>!r.finished),guest=role==='guest',first=esc(S.user.name.trim().split(/\s+/)[0])
 const done=S.history.filter(r=>r.finished).sort((a,b)=>b.finished-a.finished)
 const scheduled=S.plan.days[(new Date().getDay()+6)%7]
 const pct=active?Math.min(100,Math.round(100*active.done/active.required)):0
 const welcome=guest?'Welcome to MarkMigo':`Welcome back, ${first}!`
 const subtitle=active?'Pick up where you left off or try a new subject.':guest?'CBSE Class 10 · Try a sample quick test in any subject.':'Choose a subject and start practising at your own pace.'
 const feature=active?`<span class="kicker">Continue learning</span><div><h2>${name(active.code)}</h2><p>${esc(active.title)} · Due ${new Date(active.deadline*1000).toLocaleTimeString('en-IN',{hour:'numeric',minute:'2-digit'})}</p></div>
 <div class="resume-meter"><div>${active.done} of ${active.required} answered <b>${pct}%</b></div><progress value="${pct}" max="100"></progress></div>${btn('Resume test '+icon('arrow'),'exam/'+active.id)}`:
 `<span class="kicker">${scheduled?'Today’s plan':'Quick practice'}</span><div><h2>${scheduled?name(scheduled):done.length?'Ready for another test?':'Start a quick test'}</h2><p>${scheduled?'Choose a paper to get started.':'10 questions · 15 minutes'}</p></div>${btn((scheduled?'Explore tests':'Choose subject')+icon('arrow'),scheduled?'subject/'+scheduled:'choose')}`
 main.innerHTML=topLine(welcome,subtitle,`<span class="date-chip">${icon('calendar')}${displayDate(new Date())}</span>`)+
 `<section class="board-countdown" id="board-exam-countdown" aria-label="Countdown to CBSE Class 10 board examinations">
  <div class="board-countdown-copy"><span class="kicker">CBSE BOARD EXAM 2027</span><h2>Your board exam journey is almost here</h2><p>First examination: 16 February 2027 · 10:30 AM (IST)</p></div>
  <div class="board-countdown-units" aria-live="off"><div><strong data-days>--</strong><span>Days</span></div><div><strong data-hours>--</strong><span>Hours</span></div><div><strong data-minutes>--</strong><span>Minutes</span></div><div><strong data-seconds>--</strong><span>Seconds</span></div></div>
 </section><div class="dashboard"><section class="dl-hero"><img src="${themeImage(chosenTheme)}" alt="">${feature}</section>
 <section class="surface my-subjects">${panelHead('My subjects','papers','All tests')}${subjectTiles()}</section>
 ${pro()?week():accessPrompt()}<section class="surface recent">${panelHead('Recent results','results','View all')}
 ${done.slice(0,3).map(r=>btn(`${sym(r.code)}<span><strong>${name(r.code)}</strong><small>${displayDate(new Date(r.finished*1000),{day:'numeric',month:'short'})} · ${esc(r.title)}</small></span><b>${scoreText(r)}${r.pending&&r.total!==r.pending?'*':''}</b>${icon('next')}`,'exam/'+r.id,'dl-result')).join('')||`<div class="empty">${icon('chart')}<h3>No results yet</h3><p>Finish a test to see your score and review each answer.</p></div>`}
 ${done.slice(0,3).some(r=>r.pending)?'<small>* Written marks pending</small>':''}</section></div>`
 startBoardCountdown()
}
const pro=()=>S.access.plan==='pro'
const availability=sets=>sets.some(p=>p.requires)?sets.filter(p=>!p.requires).length+' of '+sets.length:sets.length
const dateIST=t=>new Date(t*1000).toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'})
function planLabel(a){
 if(a.plan!=='pro')return a.status==='expired'?'Free · Pro expired':'Free'
 const expiry=Number(a.expires)
 return (a.status==='trial'?'Pro trial':'Pro')+(Number.isFinite(expiry)&&expiry>0?' · '+dateIST(expiry):' · Active')
}
function upgrade(){
 const l=S.freeLimits
 modal(`<h2>Choose your access</h2><h3>MarkMigo Free</h3>
 <p>Up to ${l.quick} quick tests and ${l.mixed} practice sets per subject. Get instant MCQ scores and explanations, save ${l.saved} questions and revisit your last ${l.history} results.</p>
 <h3>MarkMigo Pro</h3><p>Take all published papers, including full-length mocks. Build chapter tests, practise mistakes and see your complete progress. Teachers can review written answers manually.</p>
 <p>${student()?'Ask your administrator to activate Pro or check your eligibility for a seven-day trial. Refresh this page after activation.':'You need a registered student account before an administrator can activate Pro.'}</p>
 ${student()?btn('Back to practice','close','primary wide'):accessPrompt()}`)
}
function accessPrompt(){
 if(pro())return ''
 if(student())return `<section class="access-prompt"><div class="access-icon">${icon('unlock')}</div><div><h3>${S.access.status==='expired'?'Your Pro access has expired':'Go further with MarkMigo Pro'}</h3><p>Unlock full mocks, chapter practice and your complete results history.</p></div><div class="access-actions">${btn('Explore Pro','upgrade')}</div></section>`
 const guest=S.user.role==='guest'
 const title='Want more practice?'
 const message=guest
  ? 'Create a free account to save your results, track your progress and unlock more practice. You can keep trying sample tests as a guest.'
  : 'Create an account to save your results and track your progress.'
 const actions=guest?btn('Create free account','register','primary')+btn('Sign in','login','plain')
  : ''
 return `<section class="access-prompt"><div class="access-icon">${icon('unlock')}</div>
 <div><h3>${title}</h3><p>${message}</p></div>${actions?`<div class="access-actions">${actions}</div>`:''}</section>`
}
function papersPage(code,mode){
 const c=order.includes(code)?code:'041'
 const choices=Object.keys(formats).filter(k=>available(c).some(p=>p.mode===k))
 const selected=choices.includes(mode)?mode:choices[0]
 const tabs=choices.map(k=>`<a href="#papers/${c}/${k}" ${selected===k?'aria-current="page"':''}>${formats[k]} · ${availability(available(c).filter(p=>p.mode===k))}</a>`).join('')
 main.innerHTML=topLine('Mock Test',student()?'Choose a subject to see its available tests.':'Choose a subject and try a sample quick test.',`<label class="subject-picker" for="paper-filter"><span>Choose subject</span><select id="paper-filter" aria-label="Choose subject">${order.map(k=>`<option value="${k}" ${k===c?'selected':''}>${name(k)}</option>`).join('')}</select></label>`)+
 `<div class="tabs">${tabs}</div><div class="cards">${available(c).filter(p=>p.mode===selected).map(paperCard).join('')||'<p>No papers available for this subject yet.</p>'}</div>${accessPrompt()}`
}
function subject(c){
 currentCode=c
 const papers=available(c)
 main.innerHTML=back('subjects','Subjects')+topLine(name(c),`CBSE ${c} · ${S.subjects[c].count} eligible MCQs`,sym(c))+
 `<section class="surface">${panelHead('Choose a test')}${Object.entries(formats).map(([k,label])=>{const sets=papers.filter(p=>p.mode===k);return sets.length?btn(`${icon(k==='quick'?'clock':k==='mixed'?'file':'book')}<span><strong>${label}</strong><small>${availability(sets)} sets · ${sets[0].duration} minutes</small></span>${icon('next')}`,'papers/'+c+'/'+k,'dl-result'):''}).join('')}
 </section>${accessPrompt()}
 ${pro()?`<section class="panel"><h3>Make your own test</h3><div class="row">${btn('Choose chapters','custom/'+c)}${btn('Fresh questions','fresh/'+c,'soft')}${btn('Practise my mistakes','wrong/'+c,'soft')}</div></section>`:''}`
}
function planPage(){
 main.innerHTML=topLine('Study plan','Set a weekly goal and choose a subject for each day.')+
 `<div class="plan-layout"><form class="surface" id="study-plan"><label>Study days per week<select name="goal">${weekdays.map((_,i)=>`<option ${i+1===S.plan.goal?'selected':''}>${i+1}</option>`).join('')}</select></label>
 ${weekdays.map((day,i)=>`<label>${day}<select name="day"><option value="">Open day</option>${order.map(c=>`<option value="${c}" ${S.plan.days[i]===c?'selected':''}>${name(c)}</option>`).join('')}</select></label>`).join('')}
 <button class="primary">Save plan</button></form><div>${week()}<p>Finish a test with at least one answer to count a study day. Your plan repeats each week.${S.user.role==='guest'?' Guest plans last for this session.':''}</p></div></div>`
}
function profilePage(){
 const u=S.user
 main.innerHTML=topLine('My profile','View and update the information linked to your MarkMigo account.')+
 `<div class="profile-layout"><section class="surface"><h2>Personal information</h2>
 <form id="student-profile" class="profile-form">
 <label for="profile-name">Full name<input id="profile-name" name="name" type="text" maxlength="60" minlength="1" required value="${esc(u.name||'')}"></label>
 <label for="profile-email">Google email<input id="profile-email" type="email" value="${esc(u.email||'')}" readonly aria-describedby="email-note"></label>
 <small id="email-note">Your verified Google email is used to sign in and cannot be changed here.</small>
 <label for="profile-phone">Student phone number <span class="muted">(optional)</span><input id="profile-phone" name="phone" type="tel" maxlength="24" value="${esc(u.phone||'')}" placeholder="Add a contact number"></label>
 <label for="profile-grade">Class / Grade <span class="muted">(optional)</span><input id="profile-grade" name="class_grade" type="text" maxlength="30" value="${esc(u.class_grade||'')}" placeholder="e.g. Class 8"></label>
 <label for="profile-school">School name <span class="muted">(optional)</span><input id="profile-school" name="school_name" type="text" maxlength="120" value="${esc(u.school_name||'')}" placeholder="Enter school name"></label>
 <label for="profile-guardian">Parent / Guardian name <span class="muted">(optional)</span><input id="profile-guardian" name="guardian_name" type="text" maxlength="60" value="${esc(u.guardian_name||'')}" placeholder="Enter parent or guardian name"></label>
 <label for="profile-guardian-phone">Parent / Guardian contact number <span class="muted">(optional)</span><input id="profile-guardian-phone" name="guardian_phone" type="tel" maxlength="24" value="${esc(u.guardian_phone||'')}" placeholder="Enter contact number"></label>
 <button class="primary" type="submit">Save changes</button>
 </form></section>
 <section class="surface"><h2>Account</h2><p><strong>Account type</strong><br>Student</p><p><strong>Access plan</strong><br>${esc(planLabel(S.access))}</p><p class="muted">Your test history and saved questions are linked to this account.</p></section></div>`
}
function resultsPage(){
 const done=S.history.filter(r=>r.finished).sort((a,b)=>b.finished-a.finished)
 main.innerHTML=topLine('Results',pro()?'Review your answers, marks and teacher feedback.':`Your last ${S.limits.history} results · MCQ scores and practice answers.`)+`<section class="surface">${done.map(r=>summary(r)).join('')||'<p>Complete a test to see your results.</p>'}${btn('Choose a subject','subjects')}</section>${accessPrompt()}`
}
const isSaved=(id,i)=>S.bookmarks.some(b=>b.attempt_id===id&&b.position===i)
const saveText=(id,i)=>icon('bookmark')+(isSaved(id,i)?'Remove bookmark':'Save question')
async function bookmark(button,i){
 const id=test.id,save=!isSaved(id,i)
 await api('bookmark',{id,position:i,save})
 if(save)S.bookmarks.push({attempt_id:id,position:i})
 else S.bookmarks=S.bookmarks.filter(b=>b.attempt_id!==id||b.position!==i)
 button.innerHTML=saveText(id,i)
 shell('results')
 notify(save?'Saved for revision':'Bookmark removed')
}
function savedPage(){
 main.innerHTML=topLine('Saved questions',pro()?'Revisit a question in its original answer review.':`${S.bookmarks.length} of ${S.limits.saved} saved questions`)+`<section class="surface">${S.bookmarks.map(b=>{
 const r=b
 return r?btn(`${sym(r.code)}<span><strong>${name(r.code)} · Question ${b.position+1}</strong><small>${esc(r.title)} · ${displayDate(new Date(r.started*1000))}</small></span>${icon('next')}`,pro()?'exam/'+b.attempt_id+'/'+b.position:'saveditem/'+b.attempt_id+'/'+b.position,'dl-result'):''
 }).join('')||'<p>Choose “Save question” when reviewing a completed test to add it here.</p>'}${btn('View results','results','soft')}</section>`
}
