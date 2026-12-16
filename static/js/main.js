const $ = s => document.querySelector(s)
const {page,pages,data,labels,forms,opts,history:related,today,stats} = JSON.parse($('#config').textContent)
const home=page==='index', table=home?'appointments':page
const params=new URLSearchParams(location.search)
const html=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const icon=name=>`<i data-lucide="${name}"></i>`
const icons=()=>lucide.createIcons()
const money=n=>Number(n).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})
const cols={
 pets:'pet_name species breed gender age weight owner',
 owners:'full_name phone email address pet_count',
 veterinarians:'full_name specialization phone email visits',
 appointments:home?'pet_name appointment_date appointment_time status':'pet_name owner vet appointment_date appointment_time reason status',
 treatments:'treatment_date pet_name owner vet diagnosis treatment_detail medication treatment_cost'
}[table].split(' ')
const dialog=$('dialog'), content=$('#body')
$('time').textContent=new Date(today+'T12:00').toLocaleDateString('th-TH',{dateStyle:'full'})
$('#menu').onclick=$('#shade').onclick=()=>document.body.classList.toggle('open')
function toast(message,error=false){
 const box=$('#toast')
 box.textContent=message
 box.className=error?'error':''
 box.showPopover()
 clearTimeout(box.timer)
 box.timer=setTimeout(()=>box.hidePopover(),3200)
}
function modal(title,body){
 $('#title').textContent=title
 content.innerHTML=body
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
 icons()
}
function cell(r,k){
 const v=r[k]
 if(v==null)return '—'
 if(k==='status')return `<span class="badge ${v}">${opts.status[v]}</span>`
 if(k==='pet_name'&&r.species){
   const animal=({__proto__:null,'แมว':'cat','สุนัข':'dog','กระต่าย':'rabbit','นก':'bird','ปลา':'fish'})[r.species]||'paw-print'
   return `<span class="pet"><b class="tone ${animal}">${icon(animal)}</b>${html(v)}</span>`
 }
 if(k.endsWith('_date'))return v.split('-').reverse().join('/')
 if(k==='treatment_cost')return money(v)
 return html(v)
}
function controls(i){
 return `<div class="buttons">${[['view','eye','ดูรายละเอียด'],['edit','pencil','แก้ไข'],['delete','trash-2','ลบ']].map(([action,img,name])=>`<button class="icon ${action}" title="${name}" data-act="${action}" data-i="${i}">${icon(img)}</button>`).join('')}</div>`
}
function details(r,keys){
 return `<dl>${keys.map(k=>`<dt>${labels[k]}</dt><dd>${cell(r,k)}</dd>`).join('')}</dl>`
}
function printLink(r){
 return `<a target="_blank" href="/treatments/${r.treatment_id}/print">${icon('printer')} พิมพ์ใบสรุป</a>`
}
function view(i){
 const r=data[i], key=r[forms[table][0]]
 let extra=''
 if(['pets','owners'].includes(table)){
   extra=`<h3>${table==='pets'?'ประวัติการรักษา':'สัตว์เลี้ยงในความดูแล'}</h3>`+
    ((related[key]||[]).map(t=>t.diagnosis?details(t,['treatment_date','vet','diagnosis','treatment_detail','medication','treatment_cost'])+printLink(t):`<p>${cell(t,'pet_name')} · ${html(t.species)}</p>`).join('')||'ยังไม่มีข้อมูล')
 }
 if(table==='treatments')extra=printLink(r)
 modal(pages[table][0]+' #'+key,details(r,home?['pet_name','owner','vet','appointment_date','appointment_time','reason','status']:cols)+extra+`<div class="end">${controls(i).replace(/<button.*?<\/button>/,'')}</div>`)
}
let alternate=params.has('calendar'), month=(params.get('date')||today).slice(0,7)
function calendar(list){
 const first=new Date(month+'-01T12:00')
 const end=new Date(first.getFullYear(),first.getMonth()+1,0).getDate()
 let body='<div></div>'.repeat(first.getDay())
 for(let d=1;d<=end;d++){
   const date=month+'-'+String(d).padStart(2,'0')
   body+=`<div class="${date===today?'today':''}">${d}${
    list.filter(i=>data[i].appointment_date===date).sort((a,b)=>data[a].appointment_time.localeCompare(data[b].appointment_time))
      .map(i=>`<button data-act="view" data-i="${i}" class="badge ${data[i].status}">${data[i].appointment_time} ${html(data[i].pet_name)}</button>`).join('')}</div>`
 }
 return `<div class="row"><button class="icon" data-shift="-1" title="เดือนก่อน">${icon('chevron-left')}</button>${first.toLocaleDateString('th-TH',{month:'long',year:'numeric'})}<button class="icon" data-shift="1" title="เดือนถัดไป">${icon('chevron-right')}</button></div><div class="scroll"><div class="calendar">${'อา จ อ พ พฤ ศ ส'.split(' ').map(d=>'<center>'+d+'</center>').join('')}${body}</div></div>`
}
const val=id=>$('#'+id)?.value||''
let activeOnly=params.has('date')
if($('#day'))$('#day').value=params.get('date')||''
function render(){
 let q=val('search').toLowerCase().trim()
 const list=data.map((_,i)=>i).filter(i=>{
  const r=data[i]
  return Object.values(r).join(' ').toLowerCase().includes(q)&&
   (!val('speciesFilter')||r.species===val('speciesFilter'))&&
   (!val('day')||r.appointment_date===val('day'))&&
   (!activeOnly||r.status!=='Cancelled')&&
   ['vet_id','status'].every(k=>!val(k)||String(r[k])===val(k))
 })
 if($('#count'))$('#count').textContent=list.length+' รายการ'+(activeOnly?' · ไม่รวมนัดยกเลิก':'')
 if($('#total'))$('#total').textContent='รวม ฿'+money(list.reduce((n,i)=>n+data[i].treatment_cost,0))
 if($('#toggle'))$('#toggle').textContent=alternate?'ตาราง':table==='appointments'?'ปฏิทิน':'โปรไฟล์'
 let out=`<div class="empty">${icon('folder-open')} ไม่พบข้อมูล</div>`
 if(alternate&&table==='appointments')out=calendar(list)
 else if(list.length&&alternate&&table==='veterinarians')out=`<div class="cards">${list.map(i=>`<article><b class="tone t0">${icon('stethoscope')}</b><h3>${html(data[i].full_name)}</h3>${details(data[i],cols.slice(1))}${controls(i)}</article>`).join('')}</div>`
 else if(list.length)out=`<div class="scroll"><table><thead><tr>${cols.map(k=>'<th>'+labels[k]+'</th>').join('')}${home?'':'<th>จัดการ</th>'}</tr></thead><tbody>${list.map(i=>`<tr>${cols.map((k,j)=>`<td>${j?cell(data[i],k):`<button class="link" data-act="view" data-i="${i}">${cell(data[i],k)}</button>`}</td>`).join('')}${home?'':'<td>'+controls(i)+'</td>'}</tr>`).join('')}</tbody></table></div>`
 $('#results').innerHTML=out
 icons()
}
function field(k,r){
 const optional=['email','breed','address','medication','birth_date','weight'].includes(k)
 const value=r[k]??({appointment_date:today,treatment_date:today,status:'Pending'}[k]||'')
 const attr=`name="${k}" ${optional?'':'required'}`
 let type=k.endsWith('_date')?'date':({appointment_time:'time',weight:'number',treatment_cost:'number',phone:'tel',email:'email'}[k]||'text')
 let input=`<input ${attr} type="${type}" maxlength="1000" value="${html(value)}" ${type==='number'?'step="0.01" min="'+(k==='weight'?'0.01':'0')+'"':''} ${type==='tel'?'placeholder="08xxxxxxxx" pattern="0[0-9]{8,9}"':''} ${['birth_date','treatment_date'].includes(k)?'max="'+today+'"':''} ${k==='species'?'list="types"':''}>`
 if(opts[k])input=`<select ${attr}><option value="">${Object.keys(opts[k]).length?'กรุณาเลือก':'ไม่มีรายการให้เลือก'}</option>${Object.entries(opts[k]).map(([id,name])=>`<option value="${id}" ${String(value)===id?'selected':''}>${html(name)}</option>`).join('')}</select>`
 if(['address','treatment_detail','diagnosis','medication','reason'].includes(k))input=`<textarea ${attr} maxlength="1000">${html(value)}</textarea>`
 return `<label class="${input.startsWith('<textarea')||k==='appointment_id'?'wide':''}">${({owner_id:'เจ้าของ',pet_id:'สัตว์เลี้ยง',vet_id:'สัตวแพทย์',appointment_id:'นัดหมาย · สัตว์เลี้ยง · เจ้าของ · สัตวแพทย์'})[k]||labels[k]}${optional?'':' *'}${input}</label>`
}
function edit(t,r={}){
 const [pk,...keys]=forms[t]
 modal(r[pk]?'แก้ไขข้อมูล #'+r[pk]:pages[t][2],`<form><div class="fields">${keys.map(k=>field(k,r)).join('')}</div><datalist id="types">${'สุนัข แมว กระต่าย นก ปลา'.split(' ').map(x=>'<option>'+x+'</option>').join('')}</datalist><div class="end"><button type="button" class="light" data-close>ยกเลิก</button><button>บันทึก</button></div></form>`)
 $('form').onsubmit=e=>{
   e.preventDefault()
   save(t,r[pk],r[pk]?'PUT':'POST',Object.fromEntries(new FormData(e.target)))
 }
}
async function save(t,key,method,body={}){
 const btn=$('dialog form button:last-child')||$('#confirm')
 btn.disabled=true
 try{
  const res=await fetch('/api/'+t+(key?'/'+key:''),{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  if(!res.ok){toast((await res.json()).error||'ตรวจสอบข้อมูล',true);return}
  location.replace(location.pathname+(alternate&&page==='appointments'?'?calendar=1':'')+'#'+(method==='DELETE'?'deleted':'saved'))
  if(location.hash)location.reload()
 }catch{toast('บันทึกไม่สำเร็จ กรุณาตรวจสอบการเชื่อมต่อ',true)}
 finally{btn.disabled=false}
}
document.addEventListener('click',e=>{
 const el=e.target.closest('button')
 if(!el)return
 const {act,i,add,shift}=el.dataset
 if(el.hasAttribute('data-close'))dialog.close()
 if(add)edit(add)
 if(el.id==='toggle'){alternate=!alternate;render()}
 if(shift){
   const d=new Date(month+'-01T12:00')
   d.setMonth(d.getMonth()+Number(shift))
   month=d.toISOString().slice(0,7)
   $('#day').value=''; activeOnly=false;render()
 }
 if(act==='view')view(i)
 if(act==='edit')edit(table,data[i])
 if(act==='delete'){
   const key=data[i][forms[table][0]]
   modal('ยืนยันการลบ',`<p>ลบข้อมูล${pages[table][0]} #${key} ใช่หรือไม่?</p><div class="end"><button class="light" data-close>ยกเลิก</button><button class="danger" id="confirm">ลบข้อมูล</button></div>`)
   $('#confirm').onclick=()=>save(table,key,'DELETE')
 }
})
document.querySelectorAll('.tools input,.tools select').forEach(input=>input.oninput=()=>{
 if(['status','day'].includes(input.id))activeOnly=false
 if(val('day'))month=val('day').slice(0,7)
 render()
})
render()
if(['#saved','#deleted'].includes(location.hash)){
 toast(location.hash==='#saved'?'บันทึกข้อมูลเรียบร้อยแล้ว':'ลบข้อมูลเรียบร้อยแล้ว')
 window.history.replaceState(null,'',location.pathname+location.search)
}
if(page==='appointments'&&params.has('id')){
 const i=data.findIndex(r=>String(r.appointment_id)===params.get('id'))
 if(i>=0)view(i)
}
if(home)document.fonts.ready.then(()=>{
 Chart.defaults.font.family='Kanit'
 Chart.defaults.color='#64748b'
 const ctx=$('#income').getContext('2d'), fill=ctx.createLinearGradient(0,0,0,200)
 fill.addColorStop(0,'#10b98155');fill.addColorStop(1,'#10b98100')
 const options={responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}}}
 new Chart(ctx,{type:'line',data:{labels:stats.months,datasets:[{label:'รายได้ (บาท)',data:stats.monthly,borderColor:'#10b981',pointBackgroundColor:'white',pointRadius:4,pointHoverRadius:6,backgroundColor:fill,fill:true,tension:.36}]},options:{...options,scales:{x:{grid:{display:false},border:{display:false}},y:{beginAtZero:true,ticks:{maxTicksLimit:5},grid:{color:'#edf2f5'},border:{display:false}}}}})
 if($('#species')){
  const names=Object.keys(stats.species),colors=names.map((_,i)=>['#10b981','#639cfa','#fbb94b','#aa8af6'][i]||`hsl(${i*43},65%,60%)`)
  new Chart($('#species'),{type:'doughnut',data:{labels:names,datasets:[{data:Object.values(stats.species),backgroundColor:colors,borderRadius:4,borderWidth:3}]},options:{...options,cutout:'72%'}})
  $('#legend').innerHTML=names.map((k,i)=>`<div><b style="background:${colors[i]}"></b>${html(k)}<strong>${stats.species[k]}</strong></div>`).join('')
 }
})
