import streamlit as st
import sqlite3, json, hashlib, secrets, hmac, re
import time as clock
from datetime import date, time, datetime, timedelta, timezone
st.set_page_config(page_title='THUGLIFE Analytics', layout='wide')

TH = {'Access Code': 'รหัสเข้าเว็บไซต์', 'Enter': 'เข้าสู่เว็บไซต์', 'Invalid code': 'รหัสไม่ถูกต้อง', 'Admin Login': 'เข้าสู่ระบบผู้ดูแล', 'Signed in as Admin': 'เข้าสู่ระบบในฐานะผู้ดูแล', 'Admin Logout': 'ออกจากโหมดผู้ดูแล', 'Logout': 'ออกจากระบบ', 'Dashboard': 'แดชบอร์ด', 'Overview': 'ภาพรวม', 'Competitions': 'การแข่งขัน', 'Calendar': 'ปฏิทิน', 'Match Results': 'ผลการแข่งขัน', 'Analytics': 'วิเคราะห์สถิติ', 'Match Comparison': 'เปรียบเทียบการแข่งขัน', 'Guild Management': 'จัดการกิลด์', 'Members': 'สมาชิก', 'Leave History': 'ประวัติการลา', 'Party Management': 'จัดการปาร์ตี้', 'Party Builder': 'จัดทีม', 'Presets': 'แผนจัดทีม', 'My Account': 'บัญชีของฉัน', 'My Leave': 'แจ้งลาของฉัน', 'Registration': 'ลงทะเบียนแข่งขัน', 'Administration': 'ผู้ดูแลระบบ', 'Settings': 'ตั้งค่า', 'Menu': 'เมนู', 'Page': 'หน้าจอ', 'Sign in to manage THUGLIFE Analytics': 'เข้าสู่ระบบเพื่อจัดการ THUGLIFE Analytics', 'Username': 'ชื่อผู้ใช้', 'Password': 'รหัสผ่าน', 'Login': 'เข้าสู่ระบบ', 'Invalid credentials': 'ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง', 'Cancel': 'ยกเลิก', 'LOCAL PROTOTYPE • Synthetic demo data • Not connected to Supabase': 'ระบบทดลองบนเครื่อง • ข้อมูลจำลอง • ยังไม่เชื่อมต่อ Supabase', 'No competitions': 'ไม่มีการแข่งขัน', 'Match': 'การแข่งขัน', 'Character': 'ตัวละคร', 'Personal PIN': 'PIN ส่วนตัว', 'Active members': 'สมาชิกที่ใช้งาน', 'Matches': 'จำนวนการแข่งขัน', 'Leave records': 'รายการลา', 'Character name': 'ชื่อตัวละคร', 'Role': 'บทบาท', 'Initial PIN': 'PIN เริ่มต้น', 'Add member': 'เพิ่มสมาชิก', 'Manage member': 'จัดการสมาชิก', 'Status': 'สถานะ', 'Reason': 'เหตุผล', 'Update status': 'อัปเดตสถานะ', 'Date': 'วันที่', 'Time': 'เวลา', 'Opponent': 'คู่แข่ง', 'Create match': 'สร้างการแข่งขัน', 'WIN': 'ชนะ', 'LOSE': 'แพ้', 'DRAW': 'เสมอ', 'Opponent %': 'คะแนนคู่แข่ง %', 'Save result': 'บันทึกผล', 'Start': 'วันเริ่มต้น', 'End': 'วันสิ้นสุด', 'Submit leave': 'ส่งใบลา', 'Saved': 'บันทึกแล้ว', 'Invalid PIN or dates': 'PIN หรือวันที่ไม่ถูกต้อง', 'Admin only': 'เฉพาะผู้ดูแลระบบ', 'Availability': 'ความพร้อม', 'Confirm': 'ยืนยัน', 'Select match and enter PIN': 'เลือกการแข่งขันและกรอก PIN', 'Preset name': 'ชื่อแผนจัดทีม', 'Save current': 'บันทึกแผนปัจจุบัน', 'Load preset': 'เลือกแผนจัดทีม', 'Load': 'โหลดแผน', 'Battlefield': 'สนามแข่งขัน', 'Raid name': 'ชื่อปาร์ตี้ใหญ่', 'Party name': 'ชื่อปาร์ตี้ย่อย', 'Create party': 'สร้างปาร์ตี้', 'Raid limit: 10 parties': 'ปาร์ตี้ใหญ่รองรับสูงสุด 10 ปาร์ตี้ย่อย', 'Edit party': 'แก้ไขปาร์ตี้', 'Auto': 'เลือกอัตโนมัติ', 'Save party': 'บันทึกปาร์ตี้', 'Duplicate player or empty locked slot': 'ผู้เล่นซ้ำหรือล็อกตำแหน่งที่ไม่มีผู้เล่น', 'Auto Formation': 'จัดทีมอัตโนมัติ', 'Unknown': 'ไม่ทราบชื่อ', 'Vacant': 'ว่าง', 'Changed': 'เปลี่ยนเรียบร้อย', 'Invalid current code or new code too short': 'รหัสเดิมไม่ถูกต้องหรือรหัสใหม่สั้นเกินไป', 'Tank': 'แทงก์', 'Healer': 'ฮีลเลอร์', 'DPS': 'ทำดาเมจ', 'CC': 'ควบคุมศัตรู', 'Dispel': 'ลบบัฟ', 'Protector': 'ป้องกันทีม', 'Objective': 'ทำภารกิจ', 'Flexible': 'ยืดหยุ่น', 'Active': 'ใช้งาน', 'Inactive': 'ไม่ใช้งาน', 'Suspended': 'ระงับ', 'Left': 'ออกจากกิลด์', 'Kicked': 'ถูกนำออก', 'Available': 'พร้อม', 'Late': 'มาสาย', 'Tentative': 'ยังไม่แน่นอน', 'Unavailable': 'ไม่พร้อม', 'Main': 'สนามหลัก', 'Secondary': 'สนามรอง', 'Kill': 'สังหาร', 'Assist': 'ช่วยสังหาร', 'Player Damage': 'ดาเมจผู้เล่น', 'Building Damage': 'ดาเมจสิ่งก่อสร้าง', 'Heal': 'ฟื้นฟู HP', 'Endure': 'รับความเสียหาย', 'Deaths': 'เสียชีวิต', 'Revive': 'ชุบชีวิต', 'Monster': 'มอนสเตอร์', 'Flag Repair': 'ซ่อมธง', 'Boss Kill': 'สังหารบอส', 'Boss Damage': 'ดาเมจบอส', 'Metric': 'ตัวชี้วัด', 'Player': 'ผู้เล่น', 'Locked': 'ล็อกแล้ว', 'Lock': 'ล็อก', 'id': 'รหัส', 'name': 'ชื่อ', 'role': 'บทบาท', 'status': 'สถานะ', 'power': 'คะแนนพลัง', 'member': 'สมาชิก', 'old': 'สถานะเดิม', 'new': 'สถานะใหม่', 'date': 'วันที่', 'time': 'เวลา', 'reason': 'เหตุผล', 'opponent': 'คู่แข่ง', 'score': 'คะแนน', 'stats': 'สถิติ', 'start': 'เริ่มต้น', 'end': 'สิ้นสุด', 'character': 'ตัวละคร', 'access': 'รหัสเข้าเว็บไซต์', 'admin': 'ผู้ดูแลระบบ', 'Current': 'รหัสปัจจุบัน', 'New': 'รหัสใหม่', 'Change': 'เปลี่ยนรหัส', 'locked but unavailable': 'ถูกล็อกไว้แต่ไม่พร้อมแข่งขัน'}
TH.update({'Admin Management':'จัดการผู้ดูแลระบบ','Change Password':'เปลี่ยนรหัสผ่าน','Super Admin':'ผู้ดูแลระบบสูงสุด','Add Admin':'เพิ่มผู้ดูแลระบบ','Delete Admin':'ลบผู้ดูแลระบบ','Current password':'รหัสผ่านปัจจุบัน','New password':'รหัสผ่านใหม่','Confirm password':'ยืนยันรหัสผ่าน','Invalid username or password (minimum 9 characters)':'ชื่อผู้ใช้ไม่ถูกต้องหรือรหัสผ่านสั้นกว่า 9 ตัวอักษร','Username already exists':'ชื่อผู้ใช้นี้มีอยู่แล้ว','Confirm deletion':'ยืนยันการลบ','Password mismatch or invalid current password':'รหัสผ่านไม่ตรงกันหรือรหัสเดิมไม่ถูกต้อง','No removable admins':'ไม่มีผู้ดูแลระบบที่สามารถลบได้','Admin':'ผู้ดูแลระบบ','Protected account':'บัญชีที่ได้รับการป้องกัน'})
TH.update({'Reset Admin Password':'รีเซ็ตรหัสผ่านผู้ดูแลระบบ','Select admin':'เลือกผู้ดูแลระบบ','Your current password':'รหัสผ่านปัจจุบันของคุณ','Password reset successfully':'รีเซ็ตรหัสผ่านสำเร็จ','No eligible admins':'ไม่มีบัญชีผู้ดูแลที่สามารถรีเซ็ตรหัสผ่านได้'})
TH.update({'Member Login':'เข้าสู่ระบบสมาชิก','Set PIN':'ตั้ง PIN','Confirm PIN':'ยืนยัน PIN','PIN must contain exactly 4 digits':'PIN ต้องเป็นตัวเลข 4 หลัก','PIN mismatch':'PIN ไม่ตรงกัน','Invalid PIN':'PIN ไม่ถูกต้อง','Select character':'เลือกตัวละคร','No active characters':'ไม่มีตัวละครที่ใช้งาน','Legacy PIN':'PIN เดิม','Too many attempts. Try again later.':'ลองผิดหลายครั้ง กรุณารอสักครู่','Signed in as':'เข้าสู่ระบบเป็น','Change character':'เปลี่ยนตัวละคร','Character already registered. Please sign in.':'ตัวละครนี้ลงทะเบียนแล้ว กรุณาเข้าสู่ระบบ','Select match and sign in':'เลือกการแข่งขันและเข้าสู่ระบบสมาชิก'})
TH.update({'My Dashboard':'สถิติของฉัน','Period':'ช่วงเวลา','1 week':'1 สัปดาห์','2 weeks':'2 สัปดาห์','4 weeks':'4 สัปดาห์','8 weeks':'8 สัปดาห์','12 weeks':'12 สัปดาห์','All time':'ข้อมูลทั้งหมด','Custom':'กำหนดวันที่เอง','All battlefields':'ทุกสนาม','No personal statistics in this period':'ไม่มีสถิติส่วนตัวในช่วงเวลานี้','Match history':'ประวัติการแข่งขัน','Personal statistics':'สถิติส่วนตัว','Save player statistics':'บันทึกสถิติผู้เล่น','Invalid date range':'ช่วงวันที่ไม่ถูกต้อง','Total':'รวม','Average per match':'เฉลี่ยต่อการแข่งขัน','Display mode':'รูปแบบการแสดงผล','Recorded matches':'การแข่งขันที่มีสถิติ','Player statistics entry':'บันทึกสถิติรายบุคคล','No recorded data':'ยังไม่มีข้อมูล','Trend':'แนวโน้ม'})
TH.update({'Choose login type':'เลือกประเภทการเข้าสู่ระบบ','Back to login selection':'กลับไปเลือกประเภทการเข้าสู่ระบบ','Member':'สมาชิก'})
TH.update({'Match Attendance':'การเข้าร่วมแข่งขัน','Present':'เข้าร่วม','On Leave':'ลา','Absent':'ขาด','Confirm match result':'ยืนยันผลการแข่งขัน','Reconfirm match result':'ยืนยันผลการแข่งขันใหม่','Pending confirmation':'รอยืนยันผล','Confirmed':'ยืนยันแล้ว','Statistics changed; reconfirm result':'สถิติเปลี่ยนแปลง กรุณายืนยันผลใหม่','Verify all player statistics are complete':'ตรวจสอบว่าสถิติผู้เล่นครบถ้วนแล้ว','Attendance recorded':'บันทึกการเข้าร่วมแล้ว','No confirmed attendance':'ยังไม่มีข้อมูลการเข้าร่วมที่ยืนยันแล้ว','Save score first':'กรุณาบันทึกคะแนนก่อน','No player statistics':'ไม่มีสถิติผู้เล่น','THUGLIFE %':'คะแนน THUGLIFE %'})
METRICS = ['Kill','Assist','Player Damage','Building Damage','Heal','Endure','Deaths','Revive','Monster','Flag Repair','Boss Kill','Boss Damage']
TH.update({'Guild League Management':'จัดการกิลด์ลีก','Enter opponent':'กรุณาระบุคู่แข่ง','Copy lineup from another match':'ดึงแผนจากแมตช์อื่น','Replace current lineup':'ยืนยันแทนที่แผนปัจจุบัน','Copy lineup':'ดึงแผนจัดทีม','Lock party':'ล็อกปาร์ตี้','Unlock party':'ปลดล็อกปาร์ตี้','Reset Member PIN':'รีเซ็ต PIN สมาชิก','Confirm PIN reset':'ยืนยันรีเซ็ต PIN','PIN reset successfully':'รีเซ็ต PIN สำเร็จ'})

# Local class palette and original class pictograms (not official game assets).
import html
JOBS = ['Lord Knight','Paladin','Assassin Cross','Stalker','High Wizard','Scholar','High Priest','Champion','Sniper','Clown','Gypsy','Whitesmith','Creator','Alithea']
JOB_STYLE = dict(zip(JOBS, [('⚔','#ef4444'),('🛡','#eab308'),('🗡','#a855f7'),('◈','#64748b'),('✦','#6366f1'),('📖','#38bdf8'),('✚','#22c55e'),('✊','#f97316'),('➶','#84cc16'),('♫','#ec4899'),('♪','#f472b6'),('⚒','#b45309'),('⚗','#14b8a6'),('✧','#c084fc')]))
TH.update({'My Profile':'ข้อมูลตัวละคร','Role Management':'จัดการบทบาท','Role name':'ชื่อบทบาท','Add role':'เพิ่มบทบาท','Invalid or duplicate role':'ชื่อบทบาทไม่ถูกต้องหรือซ้ำ','Rename':'เปลี่ยนชื่อ','Unassigned players':'สมาชิกที่ยังไม่ได้จัดทีม','Search players':'ค้นหาสมาชิก','Assign player':'เลือกผู้เล่น'})
TH.update({'Job':'อาชีพ','job':'อาชีพ','Unknown job':'ไม่ระบุอาชีพ','Update job':'บันทึกอาชีพ','Swap players':'สลับผู้เล่น','First slot':'ตำแหน่งแรก','Second slot':'ตำแหน่งที่สอง','Swap':'สลับ','Swap blocked':'ไม่สามารถสลับตำแหน่งที่ล็อกไว้หรือผู้เล่นที่ไม่พร้อมแข่งขัน','Swapped':'สลับเรียบร้อย','Class does not match reserved role':'อาชีพหรือบทบาทอาจไม่ตรงกับ Role ที่จองไว้'})
def swap_players(parties, first, second, eligible):
    if first == second: raise ValueError('same slot')
    a,b = parties[first[0]],parties[second[0]]
    x,y = a['slots'][first[1]],b['slots'][second[1]]
    if a.get('party_lock') or b.get('party_lock') or x.get('lock') or y.get('lock'): raise ValueError('locked')
    if any(v['member'] is not None and v['member'] not in eligible for v in (x,y)): raise ValueError('unavailable')
    x['member'],y['member'] = y['member'],x['member']
    return parties

def class_rows(slots, members, on_leave=()):
    lookup={m['id']:m for m in members}
    rows=[]
    for i,slot in enumerate(slots,1):
        m=lookup.get(slot['member'],{})
        job=m.get('job','Unknown job'); icon,color=JOB_STYLE.get(job,('·','#94a3b8'))
        name=html.escape(m.get('name',tr('Vacant')))
        if slot['member'] in on_leave: name += ' · ' + html.escape(tr('On Leave'))
        rows.append(f'<div style="border-left:4px solid {color};padding:7px 9px;margin:4px 0;background:{color}16;border-radius:5px"><span style="color:{color};font-weight:700">{icon} {name}</span> {"🔒" if slot.get("lock") else ""}<br><small>{i}. {html.escape(tr(job))} · {html.escape(tr(slot["role"]))}</small></div>')
    st.markdown(''.join(rows),unsafe_allow_html=True)


# Embedded Streamlit component: no additional package or asset upload required.
import tempfile
from pathlib import Path
import streamlit.components.v1 as components
_BOARD_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;font:15px system-ui;color:#e5e7eb} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}.party{border:1px solid #475569;border-radius:9px;padding:10px;min-width:0}.slot{padding:9px;margin:5px 0;border-radius:5px;border-left:4px solid;cursor:grab;overflow-wrap:anywhere}.slot{position:relative;padding-right:42px}.slot>button{position:absolute;right:4px;top:4px;padding:3px 6px}.slot details{margin-top:5px;font-size:12px}.slot summary{cursor:pointer;color:#a5b4fc}.slot.blocked{cursor:not-allowed;opacity:.75}.slot.target{outline:2px dashed #d4af37}.slot.selected{outline:2px solid #d4af37}small{display:block;color:#cbd5e1}button,input,select{font:inherit;color:inherit;background:#1e293b;border:1px solid #64748b;border-radius:5px;padding:6px;margin:3px}button{cursor:pointer}button:disabled{opacity:.5;cursor:not-allowed}select{max-width:100%;display:block;width:100%;font-size:12px}h3,h4{margin:12px 0} .head{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap} </style></head><body><div id="root"></div><script>
let args={}, source=null, busy=false;const root=document.getElementById('root');
function send(type,data){parent.postMessage({isStreamlitMessage:true,type,...data},'*')}
function action(op,data){if(busy)return;busy=true;setTimeout(()=>{busy=false},1500);send('streamlit:setComponentValue',{value:{op,...data,revision:args.revision,nonce:Date.now()+Math.random()},dataType:'json'})}
function el(tag,parent,text,cls){let x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;parent.appendChild(x);return x}
function button(parent,text,fn,disabled=false){let b=el('button',parent,text);b.disabled=disabled;b.type='button';b.onclick=e=>{e.stopPropagation();fn(e)};return b}
function add(parent,label,fn){let box=el('div',parent);let input=el('input',box);input.placeholder=label;button(box,'+ '+label,()=>{if(input.value.trim())fn(input.value.trim())})}
function choose(pos,node){if(source){let a=source;source=null;document.querySelectorAll('.selected').forEach(x=>x.classList.remove('selected'));if(a.join()!=pos.join())action('swap',{first:a,second:pos})}else{source=pos;node.classList.add('selected')}}
function render(){root.replaceChildren();source=null;busy=false;let t=args.labels;let pool=el('details',root);el('summary',pool,t.pool+' ('+args.pool.length+')');let search=el('input',pool);search.placeholder=t.search;let list=el('div',pool);function showPool(){list.replaceChildren();args.pool.filter(m=>(m.name+' '+m.job+' '+m.role).toLowerCase().includes(search.value.toLowerCase())).forEach(m=>el('div',list,m.name+' · '+m.job+' · '+m.role))}search.oninput=showPool;showPool();let leave=el('details',root);el('summary',leave,t.leave+' ('+args.leave_names.length+')');el('div',leave,args.leave_names.join(', '));for(let field of ['Main','Secondary']){el('h3',root,t[field]);if(args.admin)add(root,t.raid,name=>action('raid',{field,name}));for(let raid of args.raids.filter(r=>r.field===field)){let h=el('div',root,undefined,'head');el('h4',h,raid.name);if(args.admin)add(h,t.party,name=>action('party',{field,raid:raid.name,name}));let grid=el('div',root,undefined,'grid');args.parties.forEach((p,i)=>{if(p.field!==field||p.raid!==raid.name)return;let card=el('div',grid,undefined,'party');el('strong',card,p.name+(p.party_lock?' 🔒':''));if(args.admin&&!p.party_lock)button(card,t.rename,()=>{let n=prompt(t.rename,p.name);if(n)action('rename',{index:i,name:n})});p.slots.forEach((s,j)=>{let blocked=!args.admin||p.party_lock||s.lock||!s.eligible;let node=el('div',card,undefined,'slot'+(blocked?' blocked':''));node.style.borderColor=s.color;node.style.background=s.color+'18';let name=el('strong',node,s.icon+' '+s.name+(s.lock?' 🔒':''));name.style.color=s.color;let detail=el('small',node,(j+1)+'. '+s.job+' · '+s.role);if(s.role_color)detail.style.color=s.role_color;let pos=[i,j];if(!blocked){name.draggable=s.member!==null;name.style.cursor='grab';name.ondragstart=e=>{e.stopPropagation();source=pos;e.dataTransfer.setData('text/plain',JSON.stringify(pos));e.dataTransfer.effectAllowed='move'};node.ondragover=e=>{e.preventDefault();node.classList.add('target')};node.ondragleave=()=>node.classList.remove('target');node.ondrop=e=>{e.preventDefault();node.classList.remove('target');let from;try{from=JSON.parse(e.dataTransfer.getData('text/plain'))}catch(err){from=source}if(Array.isArray(from)&&from.join()!=pos.join())action('swap',{first:from,second:pos});source=null};node.onclick=e=>{if(!e.target.closest('details,button,input,select'))choose(pos,node)}}if(args.admin&&!p.party_lock&&!s.lock){let edit=el('details',node);edit.onclick=e=>e.stopPropagation();el('summary',edit,t.edit||'Edit');let sel=el('select',edit);sel.multiple=true;sel.size=4;sel.draggable=false;sel.onclick=e=>e.stopPropagation();args.role_options.forEach(r=>{let o=el('option',sel,r.label);o.value=r.id;o.selected=(s.roles||[s.role_id]).includes(r.id)});button(edit,t.save||'Save',()=>action('role',{index:i,slot:j,roles:Array.from(sel.selectedOptions,o=>o.value)}));let pick=el('select',edit);pick.onclick=e=>e.stopPropagation();let hint=el('option',pick,t.assign);hint.value='';let empty=el('option',pick,t.vacant);empty.value='null';args.pool.forEach(m=>{let o=el('option',pick,m.name+' · '+m.job);o.value=m.id});pick.onchange=()=>{if(pick.value)action('assign',{index:i,slot:j,member:pick.value==='null'?null:Number(pick.value)})}}if(args.admin&&!p.party_lock&&s.member!==null){let b=button(name.parentNode,s.lock?'🔓':'🔒',()=>action('player_lock',{pos}),false);b.onclick=e=>{e.stopPropagation();action('player_lock',{pos})}}});if(args.admin)button(card,p.party_lock?t.unlock:t.lock,()=>action('party_lock',{index:i}));});}}send('streamlit:setFrameHeight',{height:document.documentElement.scrollHeight+12})}
window.addEventListener('message',e=>{if(e.data&&e.data.type==='streamlit:render'){args=e.data.args;render()}});new ResizeObserver(()=>send('streamlit:setFrameHeight',{height:document.documentElement.scrollHeight+12})).observe(root);send('streamlit:componentReady',{apiVersion:1});
</script></body></html>"""
_board_dir=Path(tempfile.gettempdir())/'thuglife_board_v3'
_board_dir.mkdir(exist_ok=True)
(_board_dir/'index.html').write_text(_BOARD_HTML,encoding='utf-8')
_party_board=components.declare_component('thuglife_party_board_v2',path=str(_board_dir))

def board_action(parties, raids, action, eligible, roles=None):
    op=action['op']
    if op=='swap': swap_players(parties,tuple(action['first']),tuple(action['second']),eligible)
    elif op in ('role','assign','rename','edit'):
        p=parties[action['index']]
        if p.get('party_lock'): raise ValueError('locked')
        if op=='rename':
            name=action['name'].strip()
            if not name or len(name)>100 or any(q is not p and q['field']==p['field'] and q['raid']==p['raid'] and q['name']==name for q in parties): raise ValueError('name')
            p['name']=name
        else:
            slot=p['slots'][action['slot']]
            if slot.get('lock'): raise ValueError('locked')
            if op=='edit':
                selected=action.get('roles',[]) or ['Flexible']
                if any(r not in (roles or []) for r in selected): raise ValueError('role')
                mid=action.get('member','keep')
                if mid!='keep' and mid is not None and (mid not in eligible or any(t is not slot and t['member']==mid for q in parties for t in q['slots'])): raise ValueError('unavailable')
                if mid=='keep' and slot['member'] is not None and slot['member'] not in eligible: raise ValueError('unavailable')
                slot['roles']=list(dict.fromkeys(selected)); slot['role']=slot['roles'][0]
                if mid!='keep': slot['member']=mid
            elif op=='role':
                selected=action.get('roles',[action.get('role')])
                if any(r not in (roles or []) for r in selected): raise ValueError('role')
                selected=selected or ['Flexible']
                slot['roles']=list(dict.fromkeys(selected)); slot['role']=slot['roles'][0]
            else:
                mid=action['member']
                if mid is not None and (mid not in eligible or any(t is not slot and t['member']==mid for q in parties for t in q['slots'])): raise ValueError('unavailable')
                slot['member']=mid
    elif op=='party_lock':
        p=parties[action['index']]; p['party_lock']=not p.get('party_lock',False)
    elif op=='player_lock':
        i,j=action['pos']; p=parties[i]; slot=p['slots'][j]
        if p.get('party_lock') or slot['member'] is None: raise ValueError('locked')
        if not slot.get('lock') and slot['member'] not in eligible: raise ValueError('unavailable')
        slot['lock']=not slot.get('lock',False)
    elif op in ('raid','party'):
        field=action['field']; name=action['name'].strip()
        if field not in ('Main','Secondary') or not name or len(name)>100: raise ValueError('name')
        if op=='raid':
            if any(r['field']==field and r['name']==name for r in raids): raise ValueError('duplicate')
            raids.append(dict(field=field,name=name))
        else:
            raid=action['raid']; group=[p for p in parties if p['field']==field and p['raid']==raid]
            if not any(r['field']==field and r['name']==raid for r in raids) or len(group)>=10 or any(p['name']==name for p in group): raise ValueError('limit or duplicate')
            if sum(p['field']==field for p in parties)>=(12 if field=='Main' else 18): raise ValueError('capacity')
            parties.append(dict(field=field,raid=raid,name=name,party_lock=False,slots=[dict(role='Flexible',member=None,lock=False) for _ in range(5)]))
    else: raise ValueError('unknown action')


def copy_lineup(source,active,leaves,match_date):
    result=json.loads(json.dumps(source))
    eligible={m['id'] for m in active}-{l['member'] for l in leaves if l['start']<=match_date<=l['end']}
    seen=set()
    for party in result:
        party['party_lock']=False
        for slot in party['slots']:
            mid=slot['member']
            if mid not in eligible or mid in seen:
                slot.update(member=None,lock=False)
            else: seen.add(mid)
    return result

TH.update({'English name':'ชื่อภาษาอังกฤษ','Role Code':'รหัสบทบาท','Both language names are required':'กรุณาระบุชื่อทั้งสองภาษา','No open matches':'ไม่มีการแข่งขันที่รอยืนยันผล','Save roles':'บันทึกบทบาท','Special role':'บทบาทพิเศษ','Thai name':'ชื่อภาษาไทย','Icon':'สัญลักษณ์','Color':'สี'})
def tr(value):
 if not isinstance(value,str): return value
 meta=globals().get('role_meta',{}).get(value,{})
 if st.session_state.get('language','English') != 'ไทย': return meta.get('en') or value
 if meta.get('th'): return meta['th']
 if value in TH: return TH[value]
 for prefix in ('Role','Player','Lock','Current','New','Change'):
  if value.startswith(prefix+' '): return TH[prefix]+' '+str(tr(value[len(prefix)+1:]))
 if ' — ' in value: return ' — '.join(tr(x) for x in value.split(' — '))
 if value.endswith(' locked but unavailable'): return value[:-len(' locked but unavailable')]+' '+TH['locked but unavailable']
 return value

def local_rows(rows):
 if not isinstance(rows,list): return rows
 return [{tr(k): (tr(v) if k in ('role','Role','status','old','new','Metric','Locked') else v) for k,v in r.items()} if isinstance(r,dict) else r for r in rows]

st.markdown("""<style>
[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {max-width:100% !important; padding-left:1.5rem !important; padding-right:1.5rem !important;}
@media(max-width:640px){[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {padding-left:0.75rem !important;padding-right:0.75rem !important;}}

.st-key-admin_login_btn button {background:#2563eb!important;color:white!important;border-color:#2563eb!important;}
.st-key-admin_logout_btn button {background:#b45309!important;color:white!important;border-color:#b45309!important;}
.st-key-site_logout_btn button {background:#dc2626!important;color:white!important;border-color:#dc2626!important;}
</style>""", unsafe_allow_html=True)
def brand():
    st.markdown("""<div style="display:flex;align-items:center;gap:12px;margin:8px 0 20px"><svg width="48" height="54" viewBox="0 0 48 54" xmlns="http://www.w3.org/2000/svg"><path d="M24 2L45 10V29Q45 43 24 52Q3 43 3 29V10Z" fill="#172033" stroke="#D4AF37" stroke-width="2"/><path d="M11 15H37V21H27V39H21V21H11Z" fill="#D4AF37"/></svg><div><div style="font-size:24px;font-weight:900;letter-spacing:1px;color:#D4AF37">THUGLIFE</div><div style="font-size:10px;letter-spacing:3px;opacity:.8">GUILD ANALYTICS</div></div></div>""", unsafe_allow_html=True)
def language_picker():
    st.radio('Language / ภาษา', ['English','ไทย'], key='language_picker', horizontal=True,
             index=0 if st.session_state.get('language','English') == 'English' else 1,
             on_change=lambda: st.session_state.update(language=st.session_state.language_picker))

def hide_sidebar():
    st.markdown('''<style>[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"], [data-testid="stExpandSidebarButton"] {display:none!important;}</style>''', unsafe_allow_html=True)


db = sqlite3.connect('thuglife_demo.sqlite3', timeout=20)
db.execute('CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT)')

def get(k, d):
    r = db.execute('SELECT value FROM state WHERE key=?', (k,)).fetchone()
    return json.loads(r[0]) if r else d

def put(k, v):
    db.execute('INSERT OR REPLACE INTO state VALUES (?,?)', (k, json.dumps(v, ensure_ascii=False)))
    db.commit()

def digest(p, s):
    return hashlib.pbkdf2_hmac('sha256', p.encode(), bytes.fromhex(s), 200000).hex()

def hashed(p):
    s = secrets.token_hex(16)
    return [s, digest(p, s)]

def verify(p, h):
    return hmac.compare_digest(digest(p, h[0]), h[1])
for k in ['access', 'admin']:
    if get(k, None) is None:
        put(k, hashed('123456789'))
db.execute('CREATE TABLE IF NOT EXISTS admin_accounts (username TEXT PRIMARY KEY COLLATE NOCASE, password TEXT NOT NULL, super_admin INTEGER NOT NULL DEFAULT 0)')
db.execute('INSERT OR IGNORE INTO admin_accounts VALUES (?,?,1)', ('admin', json.dumps(get('admin', []))))
db.execute("CREATE TRIGGER IF NOT EXISTS protect_owner_delete BEFORE DELETE ON admin_accounts WHEN OLD.super_admin=1 BEGIN SELECT RAISE(ABORT, 'Protected account'); END")
db.execute("CREATE TRIGGER IF NOT EXISTS protect_owner_identity BEFORE UPDATE OF username,super_admin ON admin_accounts WHEN OLD.super_admin=1 BEGIN SELECT RAISE(ABORT, 'Protected account'); END")
db.commit()
def account(u):
    return db.execute('SELECT username,password,super_admin FROM admin_accounts WHERE username=?', (u,)).fetchone()
roles = ['Tank', 'Healer', 'DPS', 'CC', 'Dispel', 'Protector', 'Objective', 'Flexible'] + get('custom_roles', [])
role_meta = get('role_meta', {})
def member_roles(m):
    return m.get('roles') or [m.get('role','Flexible')]
def role_label(r):
    meta=role_meta.get(r,{})
    return ((meta.get('icon','★')+' ') if meta.get('special') else '')+tr(r)
if get('members', None) is None:
    put('members', [dict(id=i, name=f'Demo {i:03}', role=roles[(i - 1) % 7], status='Active', power=i * 37 % 100, pin=None) for i in range(1, 151)])
# Only assign synthetic classes to existing demo characters; never guess real jobs.
_demo_members=get('members',[])
_changed=False
for _m in _demo_members:
    if 'job' not in _m and re.fullmatch(r'Demo \d{3}',_m['name']):
        _m['job']=JOBS[(_m['id']-1)%len(JOBS)]; _changed=True
if _changed: put('members',_demo_members)
def seed_demo_matches():
    import random
    if get('demo_matches_seeded_v1', False):
        return
    rng = random.Random(20261204)
    members = [m for m in get('members', []) if re.fullmatch(r'Demo \d{3}', m['name'])][:150]
    if not members:
        return
    events = get('events', [])
    records = get('player_statistics', [])
    today = datetime.now(timezone(timedelta(hours=7))).date()
    latest = today - timedelta(days=(today.weekday()+1)%7 or 7)
    opponents = ['Demo MoonShade','Demo Onyx','Demo Myst','Demo Salt888','Demo Eclipse','Demo Nova','Demo Phoenix','Demo Titans','Demo Shadow','Demo Valor']
    for i, opponent in enumerate(opponents):
        tag = f'demo_history_{i+1}'
        if any(e.get('demo_key') == tag for e in events):
            continue
        mid = max((e['id'] for e in events), default=0)+1
        day = latest-timedelta(weeks=i)
        team = members[:]
        rng.shuffle(team)
        totals = dict.fromkeys(METRICS,0)
        for j,m in enumerate(team):
            role=m['role']
            k=rng.randint(0,35) if role=='DPS' else rng.randint(0,12)
            v=dict(zip(METRICS,[k,rng.randint(5,100),rng.randint(500000,18000000)*(2 if role=='DPS' else 1),rng.randint(0,3500000),rng.randint(5000000,25000000) if role=='Healer' else rng.randint(0,500000),rng.randint(10000000,45000000) if role=='Tank' else rng.randint(500000,12000000),rng.randint(0,18),rng.randint(3,30) if role=='Healer' else rng.randint(0,3),rng.randint(0,40),rng.randint(0,25),rng.randint(0,2),rng.randint(0,8000000)]))
            records.append(dict(match=mid,member=m['id'],battlefield='Main' if j<60 else 'Secondary',values=v))
            for metric in METRICS: totals[metric]+=v[metric]
        a,b=round(rng.uniform(35,95),2),round(rng.uniform(0,30),2)
        if i in (2,5,8): a,b=b,a
        events.append(dict(id=mid,date=str(day),time='20:00:00',opponent=opponent,score=[a,b],stats=[{'Metric':k,'THUGLIFE':v,'Opponent':round(v*rng.uniform(.65,1.35))} for k,v in totals.items()],demo_key=tag))
    events.sort(key=lambda e:(e['date'],e['time']),reverse=True)
    # Commit the seed and its marker together; preserve existing rows.
    with db:
        for key,value in [('events',events),('player_statistics',records),('demo_matches_seeded_v1',True)]:
            db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',(key,json.dumps(value,ensure_ascii=False)))

def build_attendance(event, members, leaves, records, history):
    day = event['date']
    present = {r['member'] for r in records if r['match'] == event['id']}
    rows = []
    for m in members:
        mid = m['id']
        changes = sorted((h for h in history if h['member']==mid), key=lambda h:h['date'])
        status = changes[0]['old'] if changes else m['status']
        for h in changes:
            if h['date'] <= day: status = h['new']
        if mid not in present and (status != 'Active' or m.get('joined_date','') > day): continue
        leave = next((l for l in leaves if l['member']==mid and l['start']<=day<=l['end']),None)
        rows.append(dict(member=mid, character=m['name'], status='Present' if mid in present else 'On Leave' if leave else 'Absent', reason=leave.get('reason','') if leave else ''))
    return rows

seed_demo_matches()
# Existing demo matches have complete synthetic statistics; initialize their attendance once.
if not get('demo_attendance_initialized',False):
    events = get('events',[])
    records = get('player_statistics',[])
    for event in events:
        if event.get('demo_key') and 'attendance' not in event:
            event['attendance'] = build_attendance(event,[m for m in get('members',[]) if any(r['match']==event['id'] and r['member']==m['id'] for r in records)],[],records,[])
            event['confirmed'] = True
    put('events',events)
    put('demo_attendance_initialized',True)

# Independent match lineups; never overwrite an existing saved lineup.
def seed_demo_lineups():
    lineups = get('match_lineups', {})
    members = {m['id']:m for m in get('members', [])}
    records = get('player_statistics', [])
    changed = False
    for event in get('events', []):
        key = str(event['id'])
        if not event.get('demo_key') or key in lineups: continue
        parties = []
        for field in ('Main','Secondary'):
            ids = list(dict.fromkeys(r['member'] for r in records if r['match']==event['id'] and r['battlefield']==field))
            for i in range(0,len(ids),5):
                number = i//5+1
                slots = [dict(role=members.get(mid,{}).get('role','Flexible'),member=mid,lock=(j==0)) for j,mid in enumerate(ids[i:i+5])]
                slots += [dict(role='Flexible',member=None,lock=False) for _ in range(5-len(slots))]
                parties.append(dict(field=field,raid=f'{field} Raid {(number-1)//10+1}',name=f'{field} Party {number:02}',slots=slots))
        if parties:
            lineups[key] = parties
            changed = True
    if changed: put('match_lineups',lineups)

seed_demo_lineups()

def seed_realistic_demo():
    import random
    if get('realistic_demo_v2', False): return
    events = get('events', [])
    records = get('player_statistics', [])
    leaves = get('leaves', [])
    lineups = get('match_lineups', {})
    members = get('members', [])
    for e in events:
        if not e.get('demo_key'): continue
        # Only revise untouched synthetic matches with the original full roster.
        rs = [r for r in records if r['match']==e['id']]
        if len(rs)!=150 or any(not re.fullmatch(r'Demo \d{3}', m['name']) for m in members if m['id'] in {r['member'] for r in rs}): continue
        rng = random.Random(9000+e['id'])
        ids = [r['member'] for r in rs]
        rng.shuffle(ids)
        leave_ids=set(ids[:rng.randint(4,8)])
        absent_ids=set(ids[10:10+rng.randint(2,5)])
        missing=leave_ids|absent_ids
        for mid in leave_ids:
            if not any(l['member']==mid and l['start']<=e['date']<=l['end'] for l in leaves):
                leaves.append(dict(member=mid,start=e['date'],end=e['date'],reason='Demo: personal commitment',demo_key=e['demo_key']))
        records=[r for r in records if r['match']!=e['id'] or r['member'] not in missing]
        actual=[r for r in records if r['match']==e['id']]
        # Simulate two actual battlefield swaps while preserving capacities.
        main=[r for r in actual if r['battlefield']=='Main']; secondary=[r for r in actual if r['battlefield']=='Secondary']
        for a,b in zip(main[:2],secondary[:2]): a['battlefield'],b['battlefield']=b['battlefield'],a['battlefield']
        e['stats']=[dict(row,THUGLIFE=sum(r['values'][row['Metric']] for r in actual)) for row in e['stats']]
        e['attendance']=build_attendance(e,[m for m in members if m['id'] in ids],leaves,records,[])
        e['confirmed']=True
    with db:
        for k,v in [('events',events),('player_statistics',records),('leaves',leaves),('realistic_demo_v2',True)]:
            db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',(k,json.dumps(v,ensure_ascii=False)))

seed_realistic_demo()
TH.update({'Lineup History':'ประวัติการจัดทีม','Parties':'จำนวนปาร์ตี้','Assigned players':'ผู้เล่นที่จัดทีมแล้ว','Locked players':'ผู้เล่นที่ล็อก','Vacant slots':'ตำแหน่งว่าง','No saved lineup':'ยังไม่มีแผนจัดทีม','All battlefields':'ทุกสนาม','Actual battlefield':'สนามที่ลงแข่งจริง','Attendance status':'สถานะการเข้าร่วม'})

current = account(st.session_state.get('admin_username',''))
admin = bool(current and st.session_state.get('admin') and st.session_state.get('admin_token') == current[1])
if not admin:
    st.session_state.admin = False
    st.session_state.pop('admin_username', None)
    st.session_state.pop('admin_token', None)
def clear_identity():
    for k in ('admin','admin_username','admin_token','member_id','member_token','show_admin_login','login_mode','login_character','ui_42_Menu','ui_42_Page','personal_period'):
        st.session_state.pop(k, None)

if not admin and not st.session_state.get('member_id') and not st.session_state.get('login_mode'):
    hide_sidebar()
    _, center, _ = st.columns([1,2,1])
    with center:
        brand()
        st.title(tr('Choose login type'))
        if st.button(tr('Admin Login'), use_container_width=True, key='admin_login_btn'):
            st.session_state.login_mode = 'admin'
            st.session_state.show_admin_login = True
            st.rerun()
        if st.button(tr('Member Login'), use_container_width=True, type='primary', key='member_login_btn'):
            st.session_state.login_mode = 'member'
            st.rerun()
        language_picker()
    st.stop()
if not admin and st.session_state.get('login_mode') == 'admin':
    hide_sidebar()
    _, center, _ = st.columns([1, 2, 1])
    with center:
        brand()
        st.title(tr('Admin Login'))
        st.caption(tr('Sign in to manage THUGLIFE Analytics'))
        with st.form('login', clear_on_submit=False):
            u = st.text_input(tr('Username'), key='ui_49_' + str('Username'))
            p = st.text_input(tr('Password'), type='password', key='ui_49_' + str('Password'))
            go = st.form_submit_button(tr('Login'), use_container_width=True)
        if go:
            record = account(u.strip())
            if record and verify(p, json.loads(record[1])):
                st.session_state.admin_username = record[0]
                st.session_state.admin_token = record[1]
                st.session_state.admin = True
                st.session_state.show_admin_login = False
                st.rerun()
            else:
                st.error(tr('Invalid credentials'))
        if st.button(tr('Cancel'), use_container_width=True, key='ui_54_' + str('Cancel')):
            clear_identity()
            st.rerun()
        language_picker()
    st.stop()
def signed_member():
    return next((m for m in get('members', []) if m['id']==st.session_state.get('member_id') and m['status']=='Active' and m.get('pin') and m['pin']==st.session_state.get('member_token')), None)

def valid_pin(pin):
    return re.fullmatch(r'[0-9]{4}', pin) is not None

def member_login():
    _, center, _ = st.columns([1,2,1])
    with center:
        brand()
        st.title(tr('Member Login'))
        candidates = [m for m in get('members', []) if m['status']=='Active']
        if not candidates:
            st.info(tr('No active characters'))
            return
        mid = st.selectbox(tr('Select character'), [m['id'] for m in candidates], format_func=lambda i: next(m['name'] for m in candidates if m['id']==i), index=None, key='login_character')
        if mid is None: return
        m = next(m for m in candidates if m['id']==mid)
        old = m.get('pin')
        setup = not old or not m.get('pin4',False)
        with st.form(f'member_login_{mid}', clear_on_submit=True):
            legacy = st.text_input(tr('Legacy PIN'), type='password') if old and setup else ''
            pin = st.text_input(tr('Set PIN' if setup else 'Personal PIN'), type='password', max_chars=4)
            confirm = st.text_input(tr('Confirm PIN'), type='password', max_chars=4) if setup else pin
            go = st.form_submit_button(tr('Confirm' if setup else 'Login'), use_container_width=True)
        if not go: return
        if not valid_pin(pin):
            st.error(tr('PIN must contain exactly 4 digits')); return
        if pin != confirm:
            st.error(tr('PIN mismatch')); return
        db.execute('BEGIN IMMEDIATE')
        try:
            members = get('members', [])
            fresh = next((x for x in members if x['id']==mid and x['status']=='Active'), None)
            if not fresh or fresh.get('pin') != old:
                db.rollback(); st.error(tr('Character already registered. Please sign in.')); return
            attempts = get(f'pin_attempts_{mid}', {'count':0,'until':0})
            now = clock.time()
            if attempts['until'] > now:
                db.rollback(); st.error(tr('Too many attempts. Try again later.')); return
            if attempts['until']: attempts = {'count':0,'until':0}
            if old and not verify(legacy if setup else pin, old):
                attempts['count'] += 1
                if attempts['count'] >= 5: attempts['until'] = now+300
                put(f'pin_attempts_{mid}', attempts)
                st.error(tr('Invalid PIN')); return
            if setup:
                fresh['pin'] = hashed(pin)
                fresh['pin4'] = True
                db.execute('UPDATE state SET value=? WHERE key=?',(json.dumps(members,ensure_ascii=False),'members'))
            put(f'pin_attempts_{mid}', {'count':0,'until':0})
            st.session_state.member_id = mid
            st.session_state.member_token = fresh['pin']
            st.session_state['ui_42_Menu'] = 'Dashboard'
            st.session_state.pop('ui_42_Page', None)
            st.session_state.pop('personal_period', None)
            st.rerun()
        finally:
            if db.in_transaction: db.rollback()

member = signed_member()
if not admin and not member:
    hide_sidebar()
    if st.session_state.get('login_mode') != 'member':
        clear_identity()
        st.rerun()
    member_login()
    _, center, _ = st.columns([1,2,1])
    with center:
        if st.button(tr('Back to login selection'), use_container_width=True):
            clear_identity()
            st.rerun()
        language_picker()
    st.stop()
with st.sidebar:
    brand()
    language_picker()
    if admin:
        st.caption(f"{current[0]} — {tr('Super Admin' if current[2] else 'Admin')}")
        if st.button(tr('Admin Logout'), use_container_width=True, key='admin_logout_btn'):
            clear_identity()
            st.rerun()
    if st.button(tr('Logout'), use_container_width=True, key='site_logout_btn'):
        for k in list(st.session_state.keys()):
            if k != 'language': st.session_state.pop(k, None)
        st.rerun()

with st.sidebar:
    if member:
        st.caption(tr('Signed in as') + ': ' + member['name'])
        if st.button(tr('Change character'), use_container_width=True):
            st.session_state.pop('member_id',None)
            st.session_state.pop('member_token',None)
            st.rerun()
    menus = {'Dashboard': ['Overview'], 'Competitions': ['Calendar', 'Match Results', 'Match Attendance'], 'Analytics': ['Match Comparison'], 'Guild Management': ['Members', 'Leave History', 'Role Management'], 'Party Management': ['Guild League Management', 'Lineup History'], 'My Account': ['My Leave'], 'Administration': ['Admin Management', 'Change Password']}
    if not admin:
        menus.pop('Administration')
        menus['Guild Management'].remove('Role Management')
    if member:
        menus['Dashboard'] = ['My Dashboard', 'Overview']
        menus['My Account'].insert(0,'My Profile')
    menu = st.radio(tr('Menu'), list(menus), format_func=tr, key='ui_42_' + str('Menu'))
    page = st.radio(tr('Page'), menus[menu], format_func=tr, key='ui_42_' + str('Page'))
M = get('members', [])
E = get('events', [])
L = get('leaves', [])
active = [m for m in M if m['status'] == 'Active']
names = {m['id']: m['name'] for m in M}
st.title(tr(page))

def display_date(value):
    try: return date.fromisoformat(str(value)[:10]).strftime('%d/%m/%Y')
    except ValueError: return str(value)
def match_label(e):
    return f"{display_date(e['date'])} {str(e.get('time',''))[:5]} — {e['opponent']}"
def choose_event():
    if not E:
        st.info(tr('No competitions'))
        return None
    return st.selectbox(tr('Match'), E, format_func=lambda e: match_label(e), key='ui_62_' + str('Match'))

def member_auth():
    return signed_member()
if page == 'My Dashboard' and member:
    st.subheader(member['name'])
    st.caption(tr('Role') + ': ' + ', '.join(role_label(r) for r in member_roles(member)))
    today = datetime.now(timezone(timedelta(hours=7))).date()
    periods = {'1 week':7,'2 weeks':14,'4 weeks':28,'8 weeks':56,'12 weeks':84,'All time':None,'Custom':None}
    a,b,c = st.columns(3)
    period = a.selectbox(tr('Period'), list(periods), format_func=tr, key='personal_period')
    field = b.selectbox(tr('Battlefield'), ['All battlefields','Main','Secondary'], format_func=tr)
    mode = c.radio(tr('Display mode'), ['Total','Average per match'], format_func=tr, horizontal=True)
    start = today-timedelta(days=periods[period]-1) if periods[period] else date.min
    end = today
    if period == 'Custom':
        a,b = st.columns(2)
        start = a.date_input(tr('Start'), today-timedelta(days=6), key='personal_start')
        end = b.date_input(tr('End'), today, key='personal_end')
    if start > end:
        st.error(tr('Invalid date range')); st.stop()
    events = {e['id']:e for e in E}
    records = []
    for r in get('player_statistics', []):
        e = events.get(r['match'])
        if r['member'] != member['id'] or not e: continue
        if not start <= date.fromisoformat(e['date']) <= end: continue
        if field != 'All battlefields' and r['battlefield'] != field: continue
        records.append(dict(r, date=e['date'], opponent=e['opponent']))
    count = len({r['match'] for r in records})
    st.metric(tr('Recorded matches'), count)
    if not records:
        st.info(tr('No personal statistics in this period'))
    else:
        for i in range(0,len(METRICS),4):
            cols = st.columns(4)
            for col, metric in zip(cols,METRICS[i:i+4]):
                total = sum(r['values'][metric] for r in records)
                col.metric(tr(metric), f'{total:,}' if mode=='Total' else f'{total/count:,.1f}')
        st.subheader(tr('Trend'))
        metric = st.selectbox(tr('Metric'), METRICS, format_func=tr, key='personal_metric')
        daily = {}
        for r in records: daily[r['date']] = daily.get(r['date'],0)+r['values'][metric]
        import pandas as pd
        st.line_chart(pd.DataFrame({tr(metric):daily}).sort_index())
        st.subheader(tr('Match history'))
        st.dataframe([{tr('Date'):display_date(r['date']),tr('Opponent'):r['opponent'],tr('Battlefield'):tr(r['battlefield']),**{tr(k):v for k,v in r['values'].items()}} for r in sorted(records,key=lambda r:r['date'],reverse=True)],use_container_width=True)
elif page == 'Overview':
    a, b, c = st.columns(3)
    a.metric(tr('Active members'), len(active))
    b.metric(tr('Matches'), len(E))
    c.metric(tr('Leave records'), len(L))
elif page == 'Members':
    st.dataframe(local_rows([{k: v for k, v in m.items() if k not in ('pin','pin4')} for m in M]))
    if admin:
        with st.form('add'):
            n = st.text_input(tr('Character name'), key='ui_72_' + str('Character name'))
            rr = st.multiselect(tr('Role'), roles, default=['Flexible'], format_func=role_label, key='new_member_roles')
            job = st.selectbox(tr('Job'), ['Unknown job']+JOBS, format_func=tr)
            go = st.form_submit_button(tr('Add member'))
        if go and n.strip() and (not any((m['name'].casefold() == n.casefold() for m in M))):
            M.append(dict(id=max(names, default=0) + 1, name=n, role=(rr or ['Flexible'])[0], roles=rr or ['Flexible'], job=job, status='Active', power=None, pin=None, joined_date=str(datetime.now(timezone(timedelta(hours=7))).date())))
            put('members', M)
            st.rerun()
        m = st.selectbox(tr('Manage member'), M, format_func=lambda m: m['name'], key='ui_75_' + str('Manage member'))
        job_options=['Unknown job']+JOBS
        if m.get('job','Unknown job') not in job_options: job_options.append(m['job'])
        selected_job=st.selectbox(tr('Job'),job_options,index=job_options.index(m.get('job','Unknown job')),format_func=tr,key=f'job_{m["id"]}')
        if st.button(tr('Update job')):
            m['job']=selected_job; put('members',M); st.rerun()
        selected_roles=st.multiselect(tr('Role'),roles,default=[r for r in member_roles(m) if r in roles],format_func=role_label,key=f'roles_{m["id"]}')
        if st.button(tr('Save roles')):
            m['roles']=selected_roles or ['Flexible']; m['role']=m['roles'][0]; put('members',M); st.rerun()
        status = st.selectbox(tr('Status'), ['Active', 'Inactive', 'Suspended', 'Left', 'Kicked'], format_func=tr, key='ui_75_' + str('Status'))
        reason = st.text_input(tr('Reason'), key='ui_75_' + str('Reason'))
        if st.button(tr('Update status'), key='ui_76_' + str('Update status')):
            put('membership_history', get('membership_history', []) + [dict(member=m['id'], old=m['status'], new=status, date=str(date.today()), reason=reason)])
            m['status'] = status
            put('members', M)
            st.rerun()
        with st.form('reset_member_pin'):
            target=st.selectbox(tr('Select character'),list(names),format_func=lambda i:names[i])
            confirm=st.checkbox(tr('Confirm PIN reset'))
            reset=st.form_submit_button(tr('Reset Member PIN'))
        if reset and confirm:
            target_member=next(x for x in M if x['id']==target)
            target_member.update(pin=None,pin4=False)
            put('members',M); put(f'pin_attempts_{target}',{'count':0,'until':0})
            st.success(tr('PIN reset successfully'))
        st.dataframe(local_rows(get('membership_history', [])))
elif page == 'Calendar':
    st.dataframe(local_rows([dict(e,date=display_date(e['date']),time=str(e.get('time',''))[:5]) for e in E]))
    if admin:
        with st.form('event'):
            d = st.date_input(tr('Date'), key='ui_83_' + str('Date'))
            t = st.time_input(tr('Time'), time(20), key='ui_83_' + str('Time'))
            o = st.text_input(tr('Opponent'), key='ui_83_' + str('Opponent'))
            go = st.form_submit_button(tr('Create match'))
        if go and o.strip():
            E.append(dict(id=max([e['id'] for e in E], default=0) + 1, date=str(d), time=str(t), opponent=o))
            put('events', E)
            st.rerun()
elif page in ['Match Results', 'Match Comparison']:
    e = choose_event()
    if e:
        if 'score' in e:
            a, b = e['score']
            st.metric(tr('THUGLIFE'), f'{a:.2f}%')
            st.metric(tr(e['opponent']), f'{b:.2f}%')
            st.write(tr('WIN' if a > b else 'LOSE' if a < b else 'DRAW'))
        if e.get('stats'):
            st.dataframe(local_rows(e['stats']))
            st.bar_chart({'THUGLIFE': [x['THUGLIFE'] for x in e['stats']], 'Opponent': [x['Opponent'] for x in e['stats']]}) if False else None
        if admin and page == 'Match Results':
            with st.form('result'):
                a = st.number_input(tr('THUGLIFE %'), 0.0, 100.0, float(e.get('score', [100, 100])[0]), key='ui_93_' + str('THUGLIFE %'))
                b = st.number_input(tr('Opponent %'), 0.0, 100.0, float(e.get('score', [100, 100])[1]), key='ui_93_' + str('Opponent %'))
                rows = []
                for metric in ['Kill', 'Assist', 'Player Damage', 'Building Damage', 'Heal', 'Endure', 'Deaths', 'Revive', 'Monster', 'Flag Repair', 'Boss Kill', 'Boss Damage']:
                    x, y = st.columns(2)
                    rows.append({'Metric': metric, 'THUGLIFE': x.number_input(tr(metric + ' — THUGLIFE'), min_value=0, key='a' + metric), 'Opponent': y.number_input(tr(metric + ' — Opponent'), min_value=0, key='b' + metric)})
                go = st.form_submit_button(tr('Save result'))
            if go:
                e.update(score=[a, b], stats=rows, confirmed=False)
                put('events', E)
                st.rerun()
        if admin and page == 'Match Results' and M:
            st.subheader(tr('Player statistics entry'))
            mid = st.selectbox(tr('Character'), list(names), format_func=lambda i:names[i], key='stats_member')
            field = st.selectbox(tr('Battlefield'), ['Main','Secondary'], format_func=tr, key='stats_field')
            records = get('player_statistics', [])
            existing = next((r['values'] for r in records if (r['match'],r['member'],r['battlefield'])==(e['id'],mid,field)), {})
            with st.form(f"personal_stats_{e['id']}_{mid}_{field}"):
                values = {}
                for i in range(0,len(METRICS),3):
                    for col, metric in zip(st.columns(3), METRICS[i:i+3]):
                        values[metric] = col.number_input(tr(metric), min_value=0, value=int(existing.get(metric,0)), step=1)
                save = st.form_submit_button(tr('Save player statistics'))
            if save:
                records = [r for r in get('player_statistics',[]) if (r['match'],r['member'],r['battlefield'])!=(e['id'],mid,field)]
                put('player_statistics', records+[dict(match=e['id'],member=mid,battlefield=field,values=values)])
                e['confirmed'] = False
                put('events', E)
                st.success(tr('Saved'))
                st.rerun()
        if page == 'Match Results':
            st.subheader(tr('Match Attendance'))
            st.caption(tr('Confirmed' if e.get('confirmed') else 'Pending confirmation'))
            if admin:
                complete = st.checkbox(tr('Verify all player statistics are complete'), key=f"complete_{e['id']}")
                if st.button(tr('Reconfirm match result' if e.get('attendance') else 'Confirm match result'), disabled=not complete, key=f"confirm_match_{e['id']}"):
                    records = get('player_statistics',[])
                    if 'score' not in e: st.error(tr('Save score first'))
                    elif not any(r['match']==e['id'] for r in records): st.error(tr('No player statistics'))
                    else:
                        e['attendance'] = build_attendance(e,M,L,records,get('membership_history',[]))
                        e['confirmed'] = True
                        put('events',E)
                        st.rerun()
elif page == 'Match Attendance':
    e = choose_event()
    if e:
        if not e.get('confirmed'): st.info(tr('No confirmed attendance'))
        else:
            rows = e.get('attendance',[])
            if not admin: rows = [r for r in rows if member and r['member']==member['id']]
            for col,status in zip(st.columns(3),['Present','On Leave','Absent']):
                col.metric(tr(status),sum(r['status']==status for r in rows))
            st.dataframe(local_rows(rows),use_container_width=True)
elif page == 'My Leave':
    m = member_auth()
    d = st.date_input(tr('Start'), key='ui_99_' + str('Start'))
    end = st.date_input(tr('End'), key='ui_99_' + str('End'))
    reason = st.text_input(tr('Reason'), key='ui_99_' + str('Reason'))
    if st.button(tr('Submit leave'), key='ui_100_' + str('Submit leave')):
        if m and end >= d:
            put('leaves', L + [dict(member=m['id'], start=str(d), end=str(end), reason=reason)])
            st.success(tr('Saved'))
        else:
            st.error(tr('Invalid PIN or dates'))
    if m:
        st.dataframe(local_rows([l for l in L if l['member'] == m['id']]))
elif page == 'Leave History':
    if admin:
        st.dataframe(local_rows([dict(l, character=names.get(l['member'])) for l in L]))
    else:
        st.info(tr('Admin only'))
elif page == 'Lineup History':
    e = choose_event()
    if e:
        P = get('match_lineups', {}).get(str(e['id']), [])
        if not P: st.info(tr('No saved lineup'))
        else:
            field = st.selectbox(tr('Battlefield'), ['All battlefields','Main','Secondary'], format_func=tr)
            visible = [p for p in P if field=='All battlefields' or p['field']==field]
            slots = [s for p in visible for s in p['slots']]
            for col,label,value in zip(st.columns(4),['Parties','Assigned players','Locked players','Vacant slots'],[len(visible),sum(s['member'] is not None for s in slots),sum(s['lock'] for s in slots),sum(s['member'] is None for s in slots)]):
                col.metric(tr(label),value)
            actual = {r['member']:r['battlefield'] for r in get('player_statistics',[]) if r['match']==e['id']}
            attendance = {r['member']:r['status'] for r in e.get('attendance',[]) } if e.get('confirmed') else {}
            for raid in dict.fromkeys(p['raid'] for p in visible):
                st.subheader(raid)
                group = [p for p in visible if p['raid']==raid]
                for i in range(0,len(group),3):
                    for col,p in zip(st.columns(3),group[i:i+3]):
                        with col:
                            with st.expander(p['name'], expanded=True):
                                class_rows(p['slots'],M)
                                st.dataframe([{tr('Role'):tr(s['role']),tr('Player'):names.get(s['member'],tr('Vacant')),tr('Locked'):s['lock'],tr('Actual battlefield'):tr(actual.get(s['member'],'—')),tr('Attendance status'):tr(attendance.get(s['member'],'—'))} for s in p['slots']],hide_index=True,use_container_width=True)
elif page == 'Guild League Management':
    if admin:
        with st.expander(tr('Create match'), expanded=not E):
            with st.form('league_create'):
                d=st.date_input(tr('Date'))
                t=st.time_input(tr('Time'),time(20))
                o=st.text_input(tr('Opponent'))
                go=st.form_submit_button(tr('Create match'))
            if go:
                if not o.strip(): st.error(tr('Enter opponent'))
                else:
                    eid=max([x['id'] for x in E],default=0)+1
                    E.append(dict(id=eid,date=str(d),time=str(t),opponent=o.strip()))
                    put('events',E)
                    st.session_state['league_match']=eid
                    st.rerun()
    if not E:
        st.info(tr('No competitions')); st.stop()
    ids=[x['id'] for x in sorted(E,key=lambda x:(x['date'],x['time']),reverse=True) if not x.get('confirmed')]
    if not ids:
        st.info(tr('No open matches')); st.stop()
    emap={x['id']:x for x in E}
    if st.session_state.get('league_match') not in ids: st.session_state['league_match']=ids[0]
    eid=st.selectbox(tr('Match'),ids,format_func=lambda i:match_label(emap[i]),key='league_match')
    e=emap[eid]
    on_leave={l['member'] for l in L if l['start']<=e['date']<=l['end']}
    eligible_ids={m['id'] for m in active}-on_leave
    lineup_key = str(e['id']) if e else None
    def save_lineup(parties):
        if lineup_key is None: put('parties',parties)
        else:
            lineups = get('match_lineups',{})
            lineups[lineup_key] = parties
            put('match_lineups',lineups)
    P = get('match_lineups',{}).get(lineup_key,[]) if lineup_key else get('parties',[])
    if admin:
        sources=get('match_lineups',{})
        source_ids=[i for i in emap if i!=eid and sources.get(str(i))]
        if source_ids:
            with st.expander(tr('Copy lineup from another match')):
                src=st.selectbox(tr('Match'),source_ids,format_func=lambda i:match_label(emap[i]),key='copy_source')
                confirm=st.checkbox(tr('Replace current lineup'),key='copy_confirm') if P else True
                if st.button(tr('Copy lineup'),disabled=not confirm or any(p.get('party_lock') for p in P)):
                    copied=copy_lineup(sources[str(src)],active,L,e['date'])
                    save_lineup(copied); st.rerun()
        if st.button(tr('Auto Formation'), key='ui_143_' + str('Auto Formation')):
            P = get('match_lineups',{}).get(lineup_key,[]) if lineup_key else get('parties',[])
            blocked = {l['member'] for l in L if e and l['start'] <= e['date'] <= l['end']}
            used = {s['member'] for p in P for s in p['slots'] if s['lock'] or p.get('party_lock') if s['member']}
            eligible = [m for m in active if m['id'] not in blocked]
            warnings = []
            for p in P:
                for s in p['slots']:
                    if (s['lock'] or p.get('party_lock')) and s['member'] is not None and s['member'] not in {m['id'] for m in eligible}:
                        warnings.append(names.get(s['member'], 'Unknown') + ' locked but unavailable')
            for s in sorted([s for p in P for s in p['slots'] if not s['lock'] and not p.get('party_lock')], key=lambda s: s['role'] == 'Flexible'):
                candidates = [m for m in eligible if m['id'] not in used and (all(r=='Flexible' or r in member_roles(m) for r in s.get('roles',[s['role']])))]
                candidates.sort(key=lambda m: m['power'] if m['power'] is not None else -1, reverse=True)
                s['member'] = candidates[0]['id'] if candidates else None
                if s['member']:
                    used.add(s['member'])
            save_lineup(P)
            st.session_state.warnings = warnings
    for w in st.session_state.get('warnings', []):
        st.warning(tr(w))
    raids=get('board_raids',{}).get(lineup_key,[])
    for p in P:
        r=dict(field=p['field'],name=p['raid'])
        if r not in raids: raids.append(r)
    revision=hashlib.sha256(json.dumps([P,raids],sort_keys=True).encode()).hexdigest()
    lookup={m['id']:m for m in M}
    view=json.loads(json.dumps(P))
    for p in view:
        for slot in p['slots']:
            m=lookup.get(slot['member'],{}); job=m.get('job','Unknown job')
            icon,color=JOB_STYLE.get(job,('·','#94a3b8'))
            slot['role_id']=slot['role']
            slot['role_color']=role_meta.get(slot['role'],{}).get('color') if role_meta.get(slot['role'],{}).get('special') else None
            slot.update(name=m.get('name',tr('Vacant'))+(' · '+tr('On Leave') if slot['member'] in on_leave else ''),job=tr(job),icon=icon,color=color,eligible=slot['member'] is None or slot['member'] in eligible_ids,role=' · '.join(role_label(r) for r in slot.get('roles',[slot['role']])))
    assigned={s['member'] for p in P for s in p['slots']}
    pool=[dict(id=m['id'],name=m['name'],job=m.get('job',''),role=', '.join(role_label(r) for r in member_roles(m))) for m in active if m['id'] in eligible_ids and m['id'] not in assigned]
    if st.session_state.get('board_error'): st.error(st.session_state.pop('board_error'))
    action=None
    TH.update({'Edit slot':'แก้ไขตำแหน่ง','Save changes':'บันทึกการแก้ไข','Move / swap':'ย้าย / สลับ','Keep current player':'คงผู้เล่นเดิม','Select destination':'เลือกตำแหน่งปลายทาง','Add raid':'เพิ่มปาร์ตี้ใหญ่','Add party':'เพิ่มปาร์ตี้ย่อย','Changes saved':'บันทึกสำเร็จ'})
    def request(op, **data):
        return dict(op=op,revision=revision,nonce=secrets.token_hex(16),**data)
    if st.session_state.pop('board_saved',False): st.success(tr('Changes saved'))
    TH.update({'Select / move':'เลือก / ย้าย','Cancel selection':'ยกเลิกการเลือก','Selected source':'ต้นทางที่เลือก','Save slot':'บันทึกตำแหน่ง','Remove player':'นำผู้เล่นออก','No role / Flexible':'ไม่กำหนดหน้าที่','Choose unassigned player':'เลือกสมาชิกที่ยังไม่มีทีม'})
    selection_key=f'board_selection_{eid}_{revision}'
    source=st.session_state.get(selection_key)
    if admin:
        st.caption(tr('Unassigned players')+f': {len(pool)}')
        if source is not None:
            st.info(tr('Selected source')+': '+P[source[0]]['name']+' / '+str(source[1]+1))
            if st.button(tr('Cancel selection'),key='cancel_'+selection_key):
                st.session_state.pop(selection_key,None); st.rerun()
    for field in ('Main','Secondary'):
        st.subheader(tr(field))
        if admin:
            with st.expander(tr('Add raid')):
                with st.form(f'raid_form_{eid}_{field}'):
                    rn=st.text_input(tr('Raid name'))
                    if st.form_submit_button(tr('Add raid')): action=request('raid',field=field,name=rn)
        for raid in [r for r in raids if r['field']==field]:
            rn=raid['name']; rk=hashlib.sha256((field+rn).encode()).hexdigest()[:16]
            st.markdown('**'+rn+'**')
            if admin:
                with st.expander(tr('Add party')):
                    with st.form(f'party_form_{eid}_{rk}'):
                        pn=st.text_input(tr('Party name'))
                        if st.form_submit_button(tr('Add party')): action=request('party',field=field,raid=rn,name=pn)
            group=[(i,p) for i,p in enumerate(P) if p['field']==field and p['raid']==rn]
            for start in range(0,len(group),3):
                for col,(i,p) in zip(st.columns(3),group[start:start+3]):
                    with col:
                        with st.container(border=True):
                            st.markdown('**'+p['name']+'**'+(' 🔒' if p.get('party_lock') else ''))
                            k=f'{eid}_{revision[:16]}_{i}'
                            if admin and not p.get('party_lock'):
                                with st.expander(tr('Rename')):
                                    nn=st.text_input(tr('Party name'),p['name'],key='rename_'+k)
                                    if st.button(tr('Rename'),key='rename_btn_'+k): action=request('rename',index=i,name=nn)
                            for j,slot in enumerate(p['slots']):
                                v=view[i]['slots'][j]; sk=k+'_'+str(j)
                                st.markdown(f'<div style="border-left:4px solid {v["color"]};background:{v["color"]}18;padding:8px;border-radius:5px"><b style="color:{v["color"]}">{html.escape(v["icon"]+" "+v["name"])}</b> {"🔒" if slot.get("lock") else ""}<br><small>{html.escape(v["job"]+" · "+v["role"])}</small></div>',unsafe_allow_html=True)
                                if not admin or p.get('party_lock'): continue
                                if slot['member'] is not None:
                                    if st.button('🔓' if slot.get('lock') else '🔒',key='pl_'+sk,disabled=not slot.get('lock') and not v['eligible']): action=request('player_lock',pos=[i,j])
                                if slot.get('lock'): continue
                                if v['eligible'] and st.button(tr('Select / move'),key='move_'+sk,use_container_width=True):
                                    if source is None:
                                        st.session_state[selection_key]=(i,j); st.rerun()
                                    elif source==(i,j):
                                        st.session_state.pop(selection_key,None); st.rerun()
                                    else:
                                        action=request('swap',first=list(source),second=[i,j])
                                with st.expander(tr('Edit slot')):
                                    with st.form('edit_'+sk):
                                        chosen=st.multiselect(tr('Role'),roles,default=[r for r in slot.get('roles',[slot['role']]) if r in roles],format_func=role_label,key='roles_'+sk)
                                        options=['keep',None]+[m['id'] for m in pool]
                                        pick=st.selectbox(tr('Assign player'),options,format_func=lambda x:tr('Keep current player') if x=='keep' else names.get(x,tr('Vacant')),key='pick_'+sk)
                                        if st.form_submit_button(tr('Save slot')):
                                            action=request('edit',index=i,slot=j,roles=chosen,member=pick)
                            if admin and st.button(tr('Unlock party' if p.get('party_lock') else 'Lock party'),key='party_lock_'+k,use_container_width=True): action=request('party_lock',index=i)
    if admin and isinstance(action,dict) and action.get('nonce')!=st.session_state.get('board_nonce'):
        st.session_state['board_nonce']=action.get('nonce')
        try:
            db.execute('BEGIN IMMEDIATE')
            if not any(x['id']==eid and not x.get('confirmed') for x in get('events',[])): raise ValueError('match confirmed')
            fresh=get('match_lineups',{}); current=fresh.get(lineup_key,[])
            all_raids=get('board_raids',{}); current_raids=all_raids.get(lineup_key,[])
            for p in current:
                r=dict(field=p['field'],name=p['raid'])
                if r not in current_raids: current_raids.append(r)
            if action.get('revision')!=hashlib.sha256(json.dumps([current,current_raids],sort_keys=True).encode()).hexdigest(): raise ValueError('stale')
            eligible={m['id'] for m in get('members',[]) if m['status']=='Active'}-{l['member'] for l in get('leaves',[]) if l['start']<=e['date']<=l['end']}
            board_action(current,current_raids,action,eligible,roles)
            fresh[lineup_key]=current; all_raids[lineup_key]=current_raids
            db.executemany('INSERT OR REPLACE INTO state VALUES (?,?)', [('match_lineups',json.dumps(fresh,ensure_ascii=False)),('board_raids',json.dumps(all_raids,ensure_ascii=False))]); db.commit()
        except (ValueError,KeyError,IndexError,TypeError,sqlite3.Error) as exc:
            db.rollback(); st.session_state['board_error']=tr('Swap blocked')+' ('+str(exc)+')'; st.rerun()
        else:
            st.session_state.pop(selection_key,None)
            st.session_state['board_saved']=True
            for k in list(st.session_state):
                if k.startswith(f'ui_137_{lineup_key}_'): del st.session_state[k]
            st.rerun()
elif page == 'My Profile' and member:
    st.subheader(member['name'])
    chosen=st.multiselect(tr('Role'),roles,default=[r for r in member_roles(member) if r in roles],format_func=role_label)
    if st.button(tr('Save roles')):
        fresh=get('members',[])
        for m in fresh:
            if m['id']==member['id']:
                m['roles']=chosen or ['Flexible']; m['role']=m['roles'][0]
        put('members',fresh); st.rerun()
elif page == 'Role Management' and admin:
    st.dataframe([{tr('Role'):role_label(r),tr('Special role'):role_meta.get(r,{}).get('special',False)} for r in roles],hide_index=True,use_container_width=True)
    target=st.selectbox(tr('Role'),['']+roles,format_func=lambda r:role_label(r) if r else tr('Add role'))
    meta=role_meta.get(target,{})
    with st.form('role_editor'):
        english=st.text_input(tr('English name'),value=meta.get('en',target)).strip()
        thai=st.text_input(tr('Thai name'),value=meta.get('th',TH.get(target,''))).strip()
        role_name=target or english
        if target: st.caption(tr('Role Code')+': '+target)
        special=st.checkbox(tr('Special role'),value=meta.get('special',False))
        icon=st.selectbox(tr('Icon'),['★','◆','♛','⚔','✚','🛡','⚑','✦'],index=['★','◆','♛','⚔','✚','🛡','⚑','✦'].index(meta.get('icon','★')))
        color=st.color_picker(tr('Color'),meta.get('color','#D4AF37'))
        go=st.form_submit_button(tr('Save roles'))
    if go:
        if not english or not thai:
            st.error(tr('Both language names are required'))
        elif len(english)>60 or len(thai)>60 or any(r!=target and (english.casefold()==role_meta.get(r,{}).get('en',r).casefold() or thai.casefold()==(role_meta.get(r,{}).get('th') or TH.get(r,r)).casefold()) for r in roles):
            st.error(tr('Invalid or duplicate role'))
        else:
            if not target: put('custom_roles',get('custom_roles',[])+[role_name])
            role_meta[role_name]=dict(en=english,th=thai,special=special,icon=icon,color=color); put('role_meta',role_meta); st.rerun()
elif page == 'Admin Management' and admin:
    rows = db.execute('SELECT username,super_admin FROM admin_accounts ORDER BY super_admin DESC,username').fetchall()
    st.dataframe([{tr('Username'):u,tr('Role'):tr('Super Admin' if owner else 'Admin'),tr('Status'):tr('Protected account' if owner else 'Active')} for u,owner in rows], use_container_width=True, hide_index=True)
    with st.form('add_admin', clear_on_submit=True):
        u = st.text_input(tr('Username')).strip()
        p = st.text_input(tr('Password'), type='password')
        confirm = st.text_input(tr('Confirm password'), type='password')
        go = st.form_submit_button(tr('Add Admin'))
    if go:
        if not u or len(p)<9 or p!=confirm:
            st.error(tr('Invalid username or password (minimum 9 characters)'))
        else:
            try:
                db.execute('INSERT INTO admin_accounts VALUES (?,?,0)', (u,json.dumps(hashed(p))))
                db.commit()
                st.rerun()
            except sqlite3.IntegrityError:
                st.error(tr('Username already exists'))
    if current[2]:
        targets = [u for u, owner in rows if not owner]
        if targets:
            st.subheader(tr('Reset Admin Password'))
            with st.form('reset_admin_password', clear_on_submit=True):
                target = st.selectbox(tr('Select admin'), targets)
                own = st.text_input(tr('Your current password'), type='password')
                new = st.text_input(tr('New password'), type='password')
                confirm = st.text_input(tr('Confirm password'), type='password')
                reset = st.form_submit_button(tr('Reset Admin Password'))
            if reset:
                actor = account(current[0])
                if not actor or not actor[2] or actor[1] != st.session_state.get('admin_token') or not verify(own, json.loads(actor[1])) or len(new)<9 or new!=confirm:
                    st.error(tr('Password mismatch or invalid current password'))
                else:
                    changed = db.execute('UPDATE admin_accounts SET password=? WHERE username=? AND super_admin=0', (json.dumps(hashed(new)), target)).rowcount
                    db.commit()
                    if changed:
                        st.success(tr('Password reset successfully'))
                    else:
                        st.error(tr('Protected account'))
        else:
            st.info(tr('No eligible admins'))
    removable = [u for u,owner in rows if not owner and u != current[0]]
    if removable:
        with st.form('delete_admin'):
            target = st.selectbox(tr('Delete Admin'),removable)
            confirmed = st.checkbox(tr('Confirm deletion'))
            go = st.form_submit_button(tr('Delete Admin'))
        if go and confirmed:
            db.execute('DELETE FROM admin_accounts WHERE username=? AND super_admin=0 AND username<>?',(target,current[0]))
            db.commit()
            st.rerun()
    else:
        st.info(tr('No removable admins'))
elif page == 'Change Password' and admin:
    with st.form('change_own_password',clear_on_submit=True):
        old = st.text_input(tr('Current password'),type='password')
        new = st.text_input(tr('New password'),type='password')
        confirm = st.text_input(tr('Confirm password'),type='password')
        go = st.form_submit_button(tr('Change Password'))
    if go:
        if verify(old,json.loads(current[1])) and len(new)>=9 and new==confirm:
            token = json.dumps(hashed(new))
            db.execute('UPDATE admin_accounts SET password=? WHERE username=? AND password=?',(token,current[0],current[1]))
            db.commit()
            st.session_state.admin_token = token
            st.success(tr('Changed'))
        else:
            st.error(tr('Password mismatch or invalid current password'))
