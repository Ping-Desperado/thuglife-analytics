import streamlit as st
import psycopg
import json, hashlib, secrets, hmac, re
import time as clock
from datetime import date, time, datetime, timedelta, timezone
st.set_page_config(page_title='Thuglife Analytics', layout='wide')
st.session_state.setdefault('language', 'ไทย')

TH = {'Access Code': 'รหัสเข้าเว็บไซต์', 'Enter': 'เข้าสู่เว็บไซต์', 'Invalid code': 'รหัสไม่ถูกต้อง', 'Admin Login': 'เข้าสู่ระบบผู้ดูแล', 'Signed in as Admin': 'เข้าสู่ระบบในฐานะผู้ดูแล', 'Admin Logout': 'ออกจากโหมดผู้ดูแล', 'Logout': 'ออกจากระบบ', 'Dashboard': 'แดชบอร์ด', 'Overview': 'ภาพรวม', 'Competitions': 'การแข่งขัน', 'Calendar': 'ปฏิทิน', 'Match Results': 'ผลการแข่งขัน', 'Analytics': 'วิเคราะห์สถิติ', 'Match Comparison': 'เปรียบเทียบการแข่งขัน', 'Guild Management': 'จัดการกิลด์', 'Members': 'สมาชิก', 'Leave History': 'ประวัติการลา', 'Party Management': 'จัดการปาร์ตี้', 'Party Builder': 'จัดทีม', 'Presets': 'แผนจัดทีม', 'My Account': 'บัญชีของฉัน', 'My Leave': 'แจ้งลาของฉัน', 'Registration': 'ลงทะเบียนแข่งขัน', 'Administration': 'ผู้ดูแลระบบ', 'Settings': 'ตั้งค่า', 'Menu': 'เมนู', 'Page': 'หน้าจอ', 'Sign in to manage THUGLIFE Analytics': 'เข้าสู่ระบบเพื่อจัดการ THUGLIFE Analytics', 'Username': 'ชื่อผู้ใช้', 'Password': 'รหัสผ่าน', 'Login': 'เข้าสู่ระบบ', 'Invalid credentials': 'ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง', 'Cancel': 'ยกเลิก', 'LOCAL PROTOTYPE • Synthetic demo data • Not connected to Supabase': 'ระบบทดลองบนเครื่อง • ข้อมูลจำลอง • ยังไม่เชื่อมต่อ Supabase', 'No competitions': 'ไม่มีการแข่งขัน', 'Match': 'การแข่งขัน', 'Character': 'ตัวละคร', 'Personal PIN': 'PIN ส่วนตัว', 'Active members': 'สมาชิกที่ใช้งาน', 'Matches': 'จำนวนการแข่งขัน', 'Leave records': 'รายการลา', 'Character name': 'ชื่อตัวละคร', 'Role': 'บทบาท', 'Initial PIN': 'PIN เริ่มต้น', 'Add member': 'เพิ่มสมาชิก', 'Manage member': 'จัดการสมาชิก', 'Status': 'สถานะ', 'Reason': 'เหตุผล', 'Update status': 'อัปเดตสถานะ', 'Date': 'วันที่', 'Time': 'เวลา', 'Opponent': 'คู่แข่ง', 'Create match': 'สร้างการแข่งขัน', 'WIN': 'ชนะ', 'LOSE': 'แพ้', 'DRAW': 'เสมอ', 'Opponent %': 'คะแนนคู่แข่ง %', 'Save result': 'บันทึกผล', 'Start': 'วันเริ่มต้น', 'End': 'วันสิ้นสุด', 'Submit leave': 'ส่งใบลา', 'Saved': 'บันทึกแล้ว', 'Invalid PIN or dates': 'PIN หรือวันที่ไม่ถูกต้อง', 'Admin only': 'เฉพาะผู้ดูแลระบบ', 'Availability': 'ความพร้อม', 'Confirm': 'ยืนยัน', 'Select match and enter PIN': 'เลือกการแข่งขันและกรอก PIN', 'Preset name': 'ชื่อแผนจัดทีม', 'Save current': 'บันทึกแผนปัจจุบัน', 'Load preset': 'เลือกแผนจัดทีม', 'Load': 'โหลดแผน', 'Battlefield': 'สนามแข่งขัน', 'Raid name': 'ชื่อปาร์ตี้ใหญ่', 'Party name': 'ชื่อปาร์ตี้ย่อย', 'Create party': 'สร้างปาร์ตี้', 'Raid limit: 10 parties': 'ปาร์ตี้ใหญ่รองรับสูงสุด 10 ปาร์ตี้ย่อย', 'Edit party': 'แก้ไขปาร์ตี้', 'Auto': 'เลือกอัตโนมัติ', 'Save party': 'บันทึกปาร์ตี้', 'Duplicate player or empty locked slot': 'ผู้เล่นซ้ำหรือล็อกตำแหน่งที่ไม่มีผู้เล่น', 'Auto Formation': 'จัดทีมอัตโนมัติ', 'Unknown': 'ไม่ทราบชื่อ', 'Vacant': 'ว่าง', 'Changed': 'เปลี่ยนเรียบร้อย', 'Invalid current code or new code too short': 'รหัสเดิมไม่ถูกต้องหรือรหัสใหม่สั้นเกินไป', 'Tank': 'แทงก์', 'Healer': 'ฮีลเลอร์', 'DPS': 'ทำดาเมจ', 'CC': 'ควบคุมศัตรู', 'Dispel': 'ลบบัฟ', 'Protector': 'ป้องกันทีม', 'Objective': 'ทำภารกิจ', 'Flexible': 'ยืดหยุ่น', 'Active': 'ใช้งาน', 'Inactive': 'ไม่ใช้งาน', 'Suspended': 'ระงับ', 'Left': 'ออกจากกิลด์', 'Kicked': 'ถูกนำออก', 'Available': 'พร้อม', 'Late': 'มาสาย', 'Tentative': 'ยังไม่แน่นอน', 'Unavailable': 'ไม่พร้อม', 'Main': 'สนามหลัก', 'Secondary': 'สนามรอง', 'Kill': 'สังหาร', 'Assist': 'ช่วยสังหาร', 'Player Damage': 'ดาเมจผู้เล่น', 'Building Damage': 'ดาเมจสิ่งก่อสร้าง', 'Heal': 'ฟื้นฟู HP', 'Endure': 'รับความเสียหาย', 'Deaths': 'เสียชีวิต', 'Revive': 'ชุบชีวิต', 'Monster': 'มอนสเตอร์', 'Flag Repair': 'ซ่อมธง', 'Boss Kill': 'สังหารบอส', 'Boss Damage': 'ดาเมจบอส', 'Metric': 'ตัวชี้วัด', 'Player': 'ผู้เล่น', 'Locked': 'ล็อกแล้ว', 'Lock': 'ล็อก', 'id': 'รหัส', 'name': 'ชื่อ', 'role': 'บทบาท', 'status': 'สถานะ', 'power': 'คะแนนพลัง', 'member': 'สมาชิก', 'old': 'สถานะเดิม', 'new': 'สถานะใหม่', 'date': 'วันที่', 'time': 'เวลา', 'reason': 'เหตุผล', 'opponent': 'คู่แข่ง', 'score': 'คะแนน', 'stats': 'สถิติ', 'start': 'เริ่มต้น', 'end': 'สิ้นสุด', 'character': 'ตัวละคร', 'access': 'รหัสเข้าเว็บไซต์', 'admin': 'ผู้ดูแลระบบ', 'Current': 'รหัสปัจจุบัน', 'New': 'รหัสใหม่', 'Change': 'เปลี่ยนรหัส', 'locked but unavailable': 'ถูกล็อกไว้แต่ไม่พร้อมแข่งขัน'}
TH.update({'Passwords do not match':'รหัสผ่านใหม่ไม่ตรงกัน'})
TH.update({'Admin Management':'จัดการผู้ดูแลระบบ','Change Password':'เปลี่ยนรหัสผ่าน','Super Admin':'ผู้ดูแลระบบสูงสุด','Add Admin':'เพิ่มผู้ดูแลระบบ','Delete Admin':'ลบผู้ดูแลระบบ','Current password':'รหัสผ่านปัจจุบัน','New password':'รหัสผ่านใหม่','Confirm password':'ยืนยันรหัสผ่าน','Invalid username or password (minimum 9 characters)':'ชื่อผู้ใช้ไม่ถูกต้องหรือรหัสผ่านสั้นกว่า 9 ตัวอักษร','Username already exists':'ชื่อผู้ใช้นี้มีอยู่แล้ว','Confirm deletion':'ยืนยันการลบ','Password mismatch or invalid current password':'รหัสผ่านไม่ตรงกันหรือรหัสเดิมไม่ถูกต้อง','No removable admins':'ไม่มีผู้ดูแลระบบที่สามารถลบได้','Admin':'ผู้ดูแลระบบ','Protected account':'บัญชีที่ได้รับการป้องกัน'})
TH.update({'Reset Admin Password':'รีเซ็ตรหัสผ่านผู้ดูแลระบบ','Select admin':'เลือกผู้ดูแลระบบ','Your current password':'รหัสผ่านปัจจุบันของคุณ','Password reset successfully':'รีเซ็ตรหัสผ่านสำเร็จ','No eligible admins':'ไม่มีบัญชีผู้ดูแลที่สามารถรีเซ็ตรหัสผ่านได้'})
TH.update({'Member Login':'เข้าสู่ระบบสมาชิก','Set PIN':'ตั้ง PIN','Confirm PIN':'ยืนยัน PIN','PIN must contain exactly 4 digits':'PIN ต้องเป็นตัวเลข 4 หลัก','PIN mismatch':'PIN ไม่ตรงกัน','Invalid PIN':'PIN ไม่ถูกต้อง','Select character':'เลือกตัวละคร','No active characters':'ไม่มีตัวละครที่ใช้งาน','Legacy PIN':'PIN เดิม','Too many attempts. Try again later.':'ลองผิดหลายครั้ง กรุณารอสักครู่','Signed in as':'เข้าสู่ระบบเป็น','Change character':'เปลี่ยนตัวละคร','Character already registered. Please sign in.':'ตัวละครนี้ลงทะเบียนแล้ว กรุณาเข้าสู่ระบบ','Select match and sign in':'เลือกการแข่งขันและเข้าสู่ระบบสมาชิก'})
TH.update({'My Dashboard':'สถิติของฉัน','Period':'ช่วงเวลา','1 week':'1 สัปดาห์','2 weeks':'2 สัปดาห์','4 weeks':'4 สัปดาห์','8 weeks':'8 สัปดาห์','12 weeks':'12 สัปดาห์','All time':'ข้อมูลทั้งหมด','Custom':'กำหนดวันที่เอง','All battlefields':'ทุกสนาม','No personal statistics in this period':'ไม่มีสถิติส่วนตัวในช่วงเวลานี้','Match history':'ประวัติการแข่งขัน','Personal statistics':'สถิติส่วนตัว','Save player statistics':'บันทึกสถิติผู้เล่น','Invalid date range':'ช่วงวันที่ไม่ถูกต้อง','Total':'รวม','Average per match':'เฉลี่ยต่อการแข่งขัน','Display mode':'รูปแบบการแสดงผล','Recorded matches':'การแข่งขันที่มีสถิติ','Player statistics entry':'บันทึกสถิติรายบุคคล','No recorded data':'ยังไม่มีข้อมูล','Trend':'แนวโน้ม'})
TH.update({'Choose login type':'เลือกประเภทการเข้าสู่ระบบ','Back to login selection':'กลับไปเลือกประเภทการเข้าสู่ระบบ','Member':'สมาชิก'})
TH.update({'Match Attendance':'การเข้าร่วมแข่งขัน','Present':'เข้าร่วม','On Leave':'ลา','Absent':'ขาด','Confirm match result':'ยืนยันผลการแข่งขัน','Reconfirm match result':'ยืนยันผลการแข่งขันใหม่','Pending confirmation':'รอยืนยันผล','Confirmed':'ยืนยันแล้ว','Statistics changed; reconfirm result':'สถิติเปลี่ยนแปลง กรุณายืนยันผลใหม่','Verify all player statistics are complete':'ตรวจสอบว่าสถิติผู้เล่นครบถ้วนแล้ว','Attendance recorded':'บันทึกการเข้าร่วมแล้ว','No confirmed attendance':'ยังไม่มีข้อมูลการเข้าร่วมที่ยืนยันแล้ว','Save score first':'กรุณาบันทึกคะแนนก่อน','No player statistics':'ไม่มีสถิติผู้เล่น','THUGLIFE %':'คะแนน THUGLIFE %'})
METRICS = ['Kill','Assist','Player Damage','Building Damage','Heal','Endure','Deaths','Revive','Monster','Flag Repair','Boss Kill','Boss Damage']
TH.update({'All':'ทั้งหมด','Party Power (7D)':'พลังปาร์ตี้ (7 วัน)','Performance Metrics':'ตัวชี้วัดผลงาน','Lower is better':'ยิ่งน้อยยิ่งดี','Save performance metrics':'บันทึกตัวชี้วัด'})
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
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap');
body{margin:0;font:15px 'Noto Sans Thai',sans-serif;color:#e5e7eb} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}.party{border:1px solid #475569;border-radius:9px;padding:10px;min-width:0}.slot{padding:9px;margin:5px 0;border-radius:5px;border-left:4px solid;cursor:grab;overflow-wrap:anywhere}.slot{position:relative;padding-right:42px}.slot>button{position:absolute;right:4px;top:4px;padding:3px 6px}.slot details{margin-top:2px;font-size:12px}.poolplayer{display:inline-block;padding:7px;margin:3px;border:1px solid #475569;border-radius:5px;cursor:grab}.party{background:transparent;border-color:#394250;padding:20px;border-radius:10px}.slot{min-height:64px;padding:9px 42px 9px 9px;margin:5px 0;box-sizing:border-box;border-left-width:5px}.slot strong{font-size:17px}.slot small{font-size:14px;color:#f1f5f9}.party>strong{display:block;font-weight:500;padding-bottom:10px;border-bottom:1px solid #394250}.party>small{margin:8px 0;color:#9ca3af}.slot.blocked{opacity:1}.grid{grid-template-columns:repeat(3,minmax(0,1fr))}@media(max-width:760px){.grid{grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}}.slot summary{cursor:pointer;color:#a5b4fc}.slot.blocked{cursor:not-allowed;opacity:1}.slot.target{outline:2px dashed #d4af37}.slot.selected{outline:2px solid #d4af37}small{display:block;color:#cbd5e1}button,input,select{font:inherit;color:inherit;background:#1e293b;border:1px solid #64748b;border-radius:5px;padding:6px;margin:3px}button{cursor:pointer}button:disabled{opacity:.5;cursor:not-allowed}select{max-width:100%;display:block;width:100%;font-size:12px}h3,h4{margin:12px 0} .head{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap} </style></head><body><div id="root"></div><script>
let args={}, source=null, busy=false, lastRender='', dragging=false, pending=null, dragTimer=null, lastHeight=0, heightFrame=0;const root=document.getElementById('root');
function send(type,data){window.parent.postMessage({isStreamlitMessage:true,type,...data},'*')}
function resize(){if(heightFrame)return;heightFrame=requestAnimationFrame(()=>{heightFrame=0;const h=Math.ceil(root.getBoundingClientRect().height)+12;if(h!==lastHeight){lastHeight=h;send('streamlit:setFrameHeight',{height:h})}})}
function endDrag(){dragging=false;clearTimeout(dragTimer);document.querySelectorAll('.target').forEach(n=>n.classList.remove('target'));if(pending){const next=pending;pending=null;applyRender(next)}}
function startDrag(){dragging=true;clearTimeout(dragTimer);dragTimer=setTimeout(endDrag,30000)}
function applyRender(next){const signature=JSON.stringify(next);args=next;if(signature!==lastRender){lastRender=signature;render()}}
function action(op,data){if(busy||!args.admin)return;busy=true;setTimeout(()=>{busy=false},15000);const value={op,...data,revision:args.revision,nonce:String(Date.now())+'-'+Math.random().toString(36).slice(2)};console.info('[THUGLIFE] sending',value);send('streamlit:setComponentValue',{value,dataType:'json'})}
function el(tag,parent,text,cls){let x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;parent.appendChild(x);return x}
function button(parent,text,fn,disabled=false){let b=el('button',parent,text);b.disabled=disabled;b.type='button';b.onclick=e=>{e.stopPropagation();fn(e)};return b}
function renameControl(parent,title,initial,done){const t=args.labels;let input=null;const btn=button(parent,t.rename,()=>{if(input){finish(true);return}input=document.createElement('input');input.value=initial;input.maxLength=100;input.setAttribute('aria-label',t.rename);input.style.cssText='box-sizing:border-box;width:100%;min-width:0;margin:0;font:inherit';title.replaceChildren(input);btn.textContent=t.rename_save||'Save';input.onkeydown=e=>{if(e.key==='Enter'||e.key==='Escape'){e.preventDefault();finish(e.key==='Enter')}};input.focus({preventScroll:true});input.select()});const original=title.textContent;function finish(save){const value=input.value.trim();if(save&&!value){input.focus({preventScroll:true});return}title.textContent=original;input=null;btn.textContent=t.rename;if(save&&value!==initial)done(value)}return btn}
function choosePartyRoles(initial,done){const d=document.createElement('dialog');d.style.cssText='background:#111827;color:#e5e7eb;border:1px solid #64748b;border-radius:9px;padding:16px';document.body.appendChild(d);el('strong',d,args.labels.partyrole);const choices=new Set(initial);const options=[...new Set([...args.role_options.map(r=>r.label),...initial])];for(const role of options){const row=el('div',d);const label=el('label',row);const cb=el('input',label);cb.type='checkbox';cb.checked=choices.has(role);cb.onchange=()=>{if(cb.checked)choices.add(role);else choices.delete(role)};label.appendChild(document.createTextNode(role))}const controls=el('div',d);function finish(save){d.close();d.remove();if(save)done([...choices])}button(controls,args.labels.save||'Save',()=>finish(true));button(controls,'Cancel',()=>finish(false));d.oncancel=e=>{e.preventDefault();finish(false)};d.showModal()}
function add(parent,label,fn){let box=el('div',parent);let input=el('input',box);input.placeholder=label;button(box,'+ '+label,()=>{if(input.value.trim())fn(input.value.trim())})}
function choose(pos,node){if(source){let a=source;source=null;document.querySelectorAll('.selected').forEach(x=>x.classList.remove('selected'));if(a.join()!=pos.join())action('swap',{first:a,second:pos})}else{source=pos;node.classList.add('selected')}}
function render(){root.replaceChildren();source=null;busy=false;let t=args.labels;let pool=el('details',root);el('summary',pool,t.pool+' ('+args.pool.length+')');let search=el('input',pool);search.placeholder=t.search;let list=el('div',pool);function showPool(){list.replaceChildren();args.pool.filter(m=>(m.name+' '+m.job+' '+m.role).toLowerCase().includes(search.value.toLowerCase())).forEach(m=>{let n=el('div',list,m.name+' · '+m.job+' · '+m.role,'poolplayer');n.draggable=args.admin;n.ondragstart=e=>{startDrag();e.dataTransfer.setData('text/plain',JSON.stringify({member:m.id}));e.dataTransfer.effectAllowed='move'}})}search.oninput=showPool;showPool();let leave=el('details',root);el('summary',leave,t.leave+' ('+args.leave_names.length+')');el('div',leave,args.leave_names.join(', '));for(let field of ['Main','Secondary']){el('h3',root,t[field]);if(args.admin)add(root,t.raid,name=>action('raid',{field,name}));for(let raid of args.raids.filter(r=>r.field===field)){let h=el('div',root,undefined,'head');let raidTitle=el('h4',h,raid.name);if(args.admin)renameControl(h,raidTitle,raid.name,n=>action('rename_raid',{field,raid:raid.name,name:n}));if(args.admin)add(h,t.party,name=>action('party',{field,raid:raid.name,name}));let grid=el('div',root,undefined,'grid');args.parties.forEach((p,i)=>{if(p.field!==field||p.raid!==raid.name)return;let card=el('div',grid,undefined,'party');let partyTitle=el('strong',card,p.name+(p.party_lock?' 🔒':''));if(args.admin&&!p.party_lock)renameControl(card,partyTitle,p.name,n=>action('rename',{index:i,name:n}));el('small',card,(p.party_roles||[]).join(' · '));el('small',card,t.power+': '+(p.weekly_power===null?'—':p.weekly_power.toFixed(1)+' / 100')+' ('+p.power_coverage+'/5)');if(args.admin&&!p.party_lock)button(card,t.partyrole,()=>{choosePartyRoles(p.party_roles||[],roles=>action('party_role',{index:i,roles}))});p.slots.forEach((s,j)=>{let blocked=!args.admin||p.party_lock||s.lock||!s.eligible;let node=el('div',card,undefined,'slot'+(blocked?' blocked':''));node.style.borderColor=s.color;node.style.background=s.color+'16';let name=el('strong',node,s.icon+' '+s.name+(s.lock?' 🔒':''));name.style.color=s.color;let detail=el('small',node,(j+1)+'. '+s.job+' · '+s.role);if(s.role_color)detail.style.color=s.role_color;if(s.member!==null)el('small',node,'Power: '+(s.power==null?'N/A':s.power.toFixed(1)+' / 20'));let pos=[i,j];if(!blocked){node.draggable=s.member!==null;name.style.cursor='grab';node.ondragstart=e=>{if(e.target.closest('details,button,input,select')){e.preventDefault();return}startDrag();e.stopPropagation();source=pos;e.dataTransfer.setData('text/plain',JSON.stringify(pos));e.dataTransfer.effectAllowed='move'};node.ondragover=e=>{e.preventDefault();e.dataTransfer.dropEffect='move';node.classList.add('target')};node.ondragleave=e=>{if(!node.contains(e.relatedTarget))node.classList.remove('target')};node.ondrop=e=>{e.preventDefault();node.classList.remove('target');let from;try{from=JSON.parse(e.dataTransfer.getData('text/plain'))}catch(err){from=source}if(from&&typeof from.member==='number')action('assign',{index:i,slot:j,member:from.member});else if(Array.isArray(from)&&from.join()!=pos.join())action('swap',{first:from,second:pos});source=null;endDrag()};node.onclick=e=>{if(!e.target.closest('details,button,input,select'))choose(pos,node)}}if(args.admin&&!p.party_lock&&!s.lock){let edit=el('details',node);edit.onclick=e=>e.stopPropagation();el('summary',edit,'✎');let selected=new Set(s.roles||[s.role_id]);args.role_options.forEach(r=>{let row=el('div',edit);let label=el('label',row);let cb=el('input',label);cb.type='checkbox';cb.checked=selected.has(r.id);cb.onchange=()=>{if(cb.checked)selected.add(r.id);else selected.delete(r.id)};label.appendChild(document.createTextNode(r.label))});button(edit,t.save||'Save',()=>action('role',{index:i,slot:j,roles:[...selected]}));let pick=el('select',edit);pick.onclick=e=>e.stopPropagation();let hint=el('option',pick,t.assign);hint.value='';let empty=el('option',pick,t.vacant);empty.value='null';args.pool.forEach(m=>{let o=el('option',pick,m.name+' · '+m.job);o.value=m.id});pick.onchange=()=>{if(pick.value)action('assign',{index:i,slot:j,member:pick.value==='null'?null:Number(pick.value)})}}if(args.admin&&!p.party_lock&&s.member!==null){let b=button(name.parentNode,s.lock?'🔓':'🔒',()=>action('player_lock',{pos}),false);b.onclick=e=>{e.stopPropagation();action('player_lock',{pos})}}});if(args.admin)button(card,p.party_lock?t.unlock:t.lock,()=>action('party_lock',{index:i}));});}}resize()}
window.addEventListener('message',e=>{if(e.source===window.parent&&e.data&&e.data.type==='streamlit:render'){const next=e.data.args;if(dragging){pending=next;return}applyRender(next)}});document.addEventListener('dragend',endDrag);new ResizeObserver(resize).observe(root);send('streamlit:componentReady',{apiVersion:1});
</script></body></html>"""
_board_dir=Path(tempfile.gettempdir())/'thuglife_board_v8'
_board_dir.mkdir(exist_ok=True)
if not (_board_dir/'index.html').exists() or (_board_dir/'index.html').read_text(encoding='utf-8') != _BOARD_HTML:
    (_board_dir/'index.html').write_text(_BOARD_HTML,encoding='utf-8')
_party_board=components.declare_component('thuglife_party_board_v7',path=str(_board_dir))

def board_action(parties, raids, action, eligible, roles=None):
    op=action['op']
    if op=='swap': swap_players(parties,tuple(action['first']),tuple(action['second']),eligible)
    elif op=='rename_raid':
        field,old,name=action['field'],action['raid'],action['name'].strip()
        if not name or len(name)>100 or any(r['field']==field and r['name']==name for r in raids): raise ValueError('name')
        group=[p for p in parties if p['field']==field and p['raid']==old]
        if any(p.get('party_lock') for p in group): raise ValueError('locked')
        r=next(r for r in raids if r['field']==field and r['name']==old); r['name']=name
        for p in group: p['raid']=name
    elif op=='party_role':
        p=parties[action['index']]
        if p.get('party_lock'): raise ValueError('locked')
        p['party_roles']=list(dict.fromkeys(str(r).strip() for r in action['roles'] if str(r).strip()))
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
                if any(r not in (roles or []) and r != 'Flexible' for r in selected): raise ValueError('role')
                mid=action.get('member','keep')
                if mid!='keep' and mid is not None and (mid not in eligible or any(t is not slot and t['member']==mid for q in parties for t in q['slots'])): raise ValueError('unavailable')
                if mid=='keep' and slot['member'] is not None and slot['member'] not in eligible: raise ValueError('unavailable')
                slot['roles']=list(dict.fromkeys(selected)); slot['role']=slot['roles'][0]
                if mid!='keep': slot['member']=mid
            elif op=='role':
                selected=action.get('roles',[action.get('role')])
                if any(r not in (roles or []) and r != 'Flexible' for r in selected): raise ValueError('role')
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


DEFAULT_POWER_WEIGHTS = {'Tank':{'Endure':.8,'Assist':.2}, 'Healer':{'Heal':.65,'Revive':.25,'Assist':.1}, 'DPS':{'Player Damage':.65,'Kill':.25,'Assist':.1}, 'CC':{'Assist':.7,'Player Damage':.3}, 'Dispel':{'Assist':1}, 'Protector':{'Assist':.6,'Endure':.4}, 'Objective':{'Building Damage':.3,'Monster':.15,'Flag Repair':.15,'Boss Damage':.3,'Boss Kill':.1}, 'Flexible':{'Assist':.4,'Player Damage':.2,'Heal':.2,'Endure':.2}}

DEFAULT_POWER_WEIGHTS.update({'Main Damage': {'Player Damage': 0.4, 'Building Damage': 0.4, 'Kill': 0.2}, 'Main Damage Support': {'Endure': 0.3, 'Heal': 0.4, 'Assist': 0.3}, 'Secondary Support': {'Endure': 0.4, 'Heal': 0.3, 'Assist': 0.3}, 'CC Support': {'Endure': 0.4, 'Assist': 0.6}, 'DPS Support': {'Player Damage': 0.5, 'Assist': 0.5}, 'Boss Focus': {'Boss Damage': 0.8, 'Boss Kill': 0.2}, 'Tower Damage': {'Building Damage': 1}, 'Player Damage': {'Player Damage': 0.7, 'Kill': 0.3}, 'Objective Control': {'Monster': 0.3, 'Flag Repair': 0.3, 'Boss Damage': 0.25, 'Boss Kill': 0.15}})
NEW_ASSIGNED_ROLES = ['Main Damage', 'Main Damage Support', 'Secondary Support', 'CC Support', 'DPS Support', 'Boss Focus', 'Tower Damage', 'Player Damage', 'Objective Control']

def weekly_party_power(events, records, today, config=None, lineups=None):
    start = today - timedelta(days=6)
    ids = {e['id'] for e in events if e.get('confirmed') and start.isoformat() <= e['date'] <= today.isoformat()}
    assignments = {(int(eid), slot['member']): slot.get('roles',[slot['role']]) for eid, parties in (lineups or {}).items() for party in parties for slot in party['slots'] if slot['member'] is not None}
    totals = {}
    for r in records:
        if r['match'] not in ids: continue
        key = (r['member'], r['match'], r['battlefield'])
        row = totals.setdefault(key,{})
        for k,v in r['values'].items(): row[k]=row.get(k,0)+max(0,float(v or 0))
    groups={}
    for (mid,match,field),row in totals.items():
        for role in assignments.get((match,mid),[]): groups.setdefault((field,role,mid),[]).append(row)
    avg={key:{k:sum(r.get(k,0) for r in rows)/len(rows) for k in METRICS} for key,rows in groups.items()}
    def score(mid, assigned_roles, field):
        scores=[]
        for role in assigned_roles or ['Flexible']:
            settings=(config or {}).get(role, {k:{'weight':v*100,'lower':False} for k,v in DEFAULT_POWER_WEIGHTS.get(role,{}).items()})
            own=avg.get((field,role,mid))
            peers=[v for (f,r,m),v in avg.items() if f==field and r==role]
            if own is None or len(peers)<2 or not settings: return None
            parts=[]
            for k,opt in settings.items():
                w=opt['weight']; values=[v[k] for v in peers]; x=own[k]
                if w<=0: continue
                if max(values)==min(values): continue
                better=sum(v>x if opt.get('lower') else v<x for v in values)
                tied=sum(v==x for v in values)
                parts.append((w,20*(better+(tied-1)/2)/(len(values)-1)))
            if not parts: return None
            scores.append(sum(w*v for w,v in parts)/sum(w for w,v in parts))
        return sum(scores)/len(scores) if scores else None
    return score

def statistical_power(events, records, today, config=None, start=None, end=None):
    start = start if start is not None else today-timedelta(days=6)
    end = end if end is not None else today
    ids={str(e['id']) for e in events if e.get('confirmed') and start.isoformat()<=e['date']<=end.isoformat()}
    totals={}
    for r in records:
        if str(r['match']) not in ids: continue
        row=totals.setdefault((r['member'],r['battlefield'],str(r['match'])),{})
        for k,v in r['values'].items():
            if v is not None: row[k]=row.get(k,0)+max(0,float(v))
    groups={}
    for (mid,f,_),row in totals.items(): groups.setdefault((mid,f),[]).append(row)
    avg={key:{k:sum(r[k] for r in rows if k in r)/sum(k in r for r in rows) for k in METRICS if any(k in r for r in rows)} for key,rows in groups.items()}
    ranks={}
    for f in ('Main','Secondary'):
        for k in METRICS:
            vals=sorted((v[k],mid) for (mid,field),v in avg.items() if field==f and k in v)
            if len(vals)<2: continue
            if vals[0][0]==vals[-1][0]:
                for _,mid in vals: ranks[mid,f,k]=10.0
                continue
            i=0
            while i<len(vals):
                j=i+1
                while j<len(vals) and vals[j][0]==vals[i][0]: j+=1
                for _,mid in vals[i:j]: ranks[mid,f,k]=20*(i+(j-i-1)/2)/(len(vals)-1)
                i=j
    def score(mid, assigned_roles, field):
        result=[]
        for role in assigned_roles:
            settings=(config or {}).get(role,{k:{'weight':v*100,'lower':False} for k,v in DEFAULT_POWER_WEIGHTS.get(role,{}).items()})
            parts=[(o['weight'],20-ranks[mid,field,k] if o.get('lower') else ranks[mid,field,k]) for k,o in settings.items() if o['weight']>0 and (mid,field,k) in ranks]
            if parts and len(parts)==sum(o['weight']>0 for o in settings.values()): result.append(sum(w*v for w,v in parts)/sum(w for w,v in parts))
        return sum(result)/len(result) if result else None
    return score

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

TH.update({'English name':'ชื่อภาษาอังกฤษ','Role Code':'รหัสบทบาท','Both language names are required':'กรุณาระบุชื่อทั้งสองภาษา','No open matches':'ไม่มีการแข่งขันที่รอยืนยันผล','Save roles':'บันทึกบทบาท','Thai name':'ชื่อภาษาไทย','Icon':'สัญลักษณ์','Color':'สี'})
TH.update({'Dashboard': 'ภาพรวมกิลด์', 'My Dashboard': 'ภาพรวมส่วนตัว', 'My Lineup': 'ปาร์ตี้ของฉัน', 'Match Comparison': 'เปรียบเทียบผลการแข่งขัน', 'Player Comparison': 'เปรียบเทียบผู้เล่น', 'Member Reports': 'รายงานพฤติกรรมสมาชิก', 'Report Categories': 'ประเภทการรายงาน', 'Report Member': 'รายงานสมาชิก', 'My Submitted Reports': 'ประวัติการส่งรายงาน', 'My Behavior History': 'ประวัติการถูกรายงาน', 'Member Reporting': 'ระบบรายงานสมาชิก', 'Contact Evaluation': 'ประเมินการตอบสนอง', 'Battlefield Eligibility': 'สิทธิ์การลงสนาม', 'Main Field Restricted': 'ถูกจำกัดสิทธิ์สนามหลัก', 'Main Field': 'สนามหลัก', 'Secondary Field': 'สนามรอง', 'Approved': 'อนุมัติแล้ว', 'Rejected': 'ปฏิเสธแล้ว', 'Pending': 'รอตรวจสอบ', 'Difficult to Contact': 'ติดตามยาก', 'AFK': 'ไม่ควบคุมตัวละคร', 'Late Attendance': 'เข้าร่วมล่าช้า', 'No Show': 'ไม่เข้าร่วมโดยไม่แจ้ง', 'Disobey Orders': 'ไม่ปฏิบัติตามคำสั่ง', 'Abandon Party': 'ออกจากปาร์ตี้', 'Abandon Battlefield': 'ออกจากสนาม', 'Toxic Behavior': 'พฤติกรรมไม่เหมาะสม', 'Lack of Cooperation': 'ไม่ให้ความร่วมมือ', 'Other': 'อื่น ๆ', 'Main Damage': 'ดาเมจหลัก', 'Main Damage Support': 'สนับสนุนดาเมจหลัก', 'Secondary Support': 'สนับสนุนแนวรอง', 'CC Support': 'สนับสนุนการควบคุมศัตรู', 'DPS Support': 'สนับสนุนการโจมตี', 'Boss Focus': 'เน้นโจมตีบอส', 'Tower Damage': 'เน้นโจมตีป้อม', 'Objective Control': 'ควบคุมเป้าหมาย', 'Back to Calendar': 'กลับสู่ปฏิทิน', 'Guild Name': 'ชื่อกิลด์', 'Consecutive contact reports': 'รายงานติดตามยากติดต่อกัน', 'Field': 'สนาม', 'Reported member': 'สมาชิกที่ถูกรายงาน', 'Competition': 'การแข่งขัน', 'Category': 'ประเภท', 'Incident details': 'รายละเอียดเหตุการณ์', 'Evidence (optional)': 'หลักฐาน (ไม่บังคับ)', 'Submit Report': 'ส่งรายงาน', 'Awaiting Lineup Assignment': 'รอจัดปาร์ตี้', 'Total categories': 'ประเภททั้งหมด', 'Inactive': 'ไม่ใช้งาน', 'Manage category': 'จัดการประเภท', 'Select category': 'เลือกประเภท', 'Category name': 'ชื่อประเภท', 'Save category': 'บันทึกประเภท', 'Decision': 'ผลการพิจารณา', 'Save decision': 'บันทึกผลการพิจารณา', 'Save evaluation': 'บันทึกการประเมิน', 'My Next Competition': 'การแข่งขันครั้งถัดไปของฉัน', 'Competition Type': 'ประเภทการแข่งขัน', 'Head-to-Head Statistics': 'เปรียบเทียบสถิติโดยตรง', 'Radar Comparison': 'กราฟเรดาร์เปรียบเทียบ', 'Performance Trend': 'แนวโน้มผลงาน', 'Attendance Comparison': 'เปรียบเทียบการเข้าร่วม', 'Guild Overview': 'ภาพรวมกิลด์', 'Recent Form': 'ผลงานล่าสุด', 'Next Competition': 'การแข่งขันครั้งถัดไป', 'Class Distribution': 'สัดส่วนอาชีพ', 'Player Ranking': 'อันดับผู้เล่น', 'Ranking metric': 'ตัวชี้วัดการจัดอันดับ', 'Compare Players': 'เปรียบเทียบผู้เล่น', 'Recent Competitions': 'การแข่งขันล่าสุด', 'View All Competitions': 'ดูการแข่งขันทั้งหมด', 'Attendance Overview': 'ภาพรวมการเข้าร่วม', 'Attendance Trend': 'แนวโน้มการเข้าร่วม', 'Statistics': 'สถิติ', 'Matches Played': 'จำนวนการแข่งขัน', 'Player Power': 'คะแนนพลังผู้เล่น', 'Create Match': 'สร้างการแข่งขัน', 'Guild Performance Radar': 'กราฟเรดาร์ผลงานกิลด์', 'Import summary': 'สรุปการนำเข้าข้อมูล', 'Match score': 'คะแนนการแข่งขัน', 'Import player statistics': 'นำเข้าสถิติผู้เล่น', 'Guild': 'กิลด์', 'Input method': 'วิธีนำเข้าข้อมูล', 'Confirm & Lock': 'ยืนยันและล็อกข้อมูล', 'Save score': 'บันทึกคะแนน', 'Save player': 'บันทึกผู้เล่น', 'Select file': 'เลือกไฟล์', 'Paste data including column headers': 'วางข้อมูลพร้อมหัวตาราง', 'Import statistics': 'นำเข้าสถิติ', 'Imported successfully': 'นำเข้าสำเร็จ', 'Republish full lineup': 'ประกาศรายชื่อทั้งหมดอีกครั้ง', 'Lineup History': 'ประวัติการจัดปาร์ตี้', 'Assigned Role': 'หน้าที่ที่ได้รับมอบหมาย', 'Party Role': 'หน้าที่ปาร์ตี้', 'View Competition': 'ดูการแข่งขัน', 'No upcoming competition': 'ไม่มีการแข่งขันที่กำลังจะมาถึง', 'No upcoming competitions': 'ไม่มีการแข่งขันที่กำลังจะมาถึง', 'No scheduled competitions': 'ไม่มีการแข่งขันตามกำหนด', 'No confirmed matches': 'ไม่มีการแข่งขันที่ยืนยันแล้ว', 'At least two players required': 'ต้องมีผู้เล่นอย่างน้อยสองคน', 'Request reconsideration': 'ขอพิจารณาใหม่', 'Submit explanation': 'ส่งคำชี้แจง', 'Additional evidence / reconsideration': 'หลักฐานเพิ่มเติม / ขอพิจารณาใหม่', 'Your explanation / appeal': 'คำชี้แจง / อุทธรณ์', 'Public incident summary (remove reporter identity)': 'สรุปเหตุการณ์ (ปกปิดตัวตนผู้รายงาน)', 'Public decision / reason (anonymous)': 'ผลการพิจารณาและเหตุผล (ไม่เปิดเผยตัวตน)', 'Verified normal contact (present in Secondary Field)': 'ยืนยันว่าติดต่อได้ตามปกติ (เข้าร่วมสนามรอง)', 'Report submitted.': 'ส่งรายงานแล้ว', 'New guild name (optional)': 'ชื่อกิลด์ใหม่ (ไม่บังคับ)', 'Thuglife Dashboard': 'ภาพรวมกิลด์ Thuglife'})

TH.update({'Select roles':'เลือกบทบาท','Character name is required':'กรุณาระบุชื่อตัวละคร','Character name already exists':'ชื่อตัวละครนี้มีอยู่แล้ว'})


TH.update({'Period':'ช่วงเวลา','Last 7 Days':'ย้อนหลัง 7 วัน','Last 2 Weeks':'ย้อนหลัง 2 สัปดาห์','Last 4 Weeks':'ย้อนหลัง 4 สัปดาห์','Last 8 Weeks':'ย้อนหลัง 8 สัปดาห์','Last 12 Weeks':'ย้อนหลัง 12 สัปดาห์','All Time':'ข้อมูลทั้งหมด','Custom Date':'กำหนดวันที่เอง','Invalid date range':'ช่วงวันที่ไม่ถูกต้อง','All Fields':'ทุกสนาม','All':'ทั้งหมด','Guild League':'กิลด์ลีก','All Competitions':'ทุกการแข่งขัน','Guild War':'กิลด์วอร์','Mirror World':'มิติกระจก','Total Statistics':'สถิติรวม','Average per Match':'ค่าเฉลี่ยต่อการแข่งขัน','Player A':'ผู้เล่น A','Player B':'ผู้เล่น B','N/A':'ไม่มีข้อมูล','Score':'คะแนน','Share':'สัดส่วน','Scheduled Matches':'การแข่งขันตามกำหนด','Present':'เข้าร่วม','Leave':'ลา','Absent':'ขาด','Attendance Rate':'อัตราการเข้าร่วม','Confirmed result':'ยืนยันผลแล้ว','Pending confirmation':'รอยืนยันผล','Performance Metrics':'ตัวชี้วัดผลงาน','Top Comparison':'เปรียบเทียบผู้เล่นอันดับสูงสุด','Export CSV':'ส่งออก CSV','Relative share of both guilds in this match; Deaths reversed; equal zero values = 50.':'สัดส่วนของทั้งสองกิลด์ในการแข่งขันนี้ โดยการเสียชีวิตยิ่งน้อยยิ่งดี และหากทั้งคู่เป็นศูนย์จะได้ 50 เท่ากัน','N/A: guild statistics not recorded for this field. Enter field totals in Match Results.':'ยังไม่มีสถิติกิลด์สำหรับสนามนี้','No player statistics for this guild in this field.':'ไม่มีสถิติผู้เล่นของกิลด์นี้ในสนามที่เลือก'})

def comparison_bars(values, left_name, right_name, average=False):
    from html import escape
    def fmt(v):
        return escape(tr('N/A')) if v is None else f'{v:,.1f}' if average else f'{v:,.0f}'
    st.markdown(f'<div style="display:flex;justify-content:space-between;font-weight:700;margin-bottom:16px"><span>{escape(str(left_name))}</span><span>{escape(str(right_name))}</span></div>',unsafe_allow_html=True)
    for m,x,y in values:
        valid=x is not None and y is not None
        total=abs(x)+abs(y) if valid else 0
        l=100*abs(x)/total if total else 0; r=100*abs(y)/total if total else 0
        lc='#ff7900' if valid and (x<y if m=='Deaths' else x>y) else '#a3a3a3'
        rc='#ff7900' if valid and (y<x if m=='Deaths' else y>x) else '#a3a3a3'
        st.markdown(f'<div style="margin-bottom:14px"><div style="display:grid;grid-template-columns:1fr 1fr 1fr;align-items:center;font-size:14px;margin-bottom:6px"><span>{fmt(x)}</span><span style="text-align:center">{escape(tr(m))}</span><span style="text-align:right">{fmt(y)}</span></div><div style="display:flex;gap:10px"><div style="flex:1;background:#292d34;height:10px;border-radius:6px;display:flex;justify-content:flex-end;overflow:hidden"><div style="width:{l}%;background:{lc}"></div></div><div style="flex:1;background:#292d34;height:10px;border-radius:6px;overflow:hidden"><div style="width:{r}%;height:100%;background:{rc}"></div></div></div></div>',unsafe_allow_html=True)

def tr(value):
 if not isinstance(value,str): return value
 meta=globals().get('role_meta',{}).get(value,{})
 if st.session_state.get('language','ไทย') != 'ไทย': return meta.get('en') or value
 if meta.get('th'): return meta['th']
 if value in TH: return TH[value]
 if ' — ' in value: return ' — '.join(tr(x) for x in value.split(' — '))
 if value.endswith(' locked but unavailable'): return value[:-len(' locked but unavailable')]+' '+TH['locked but unavailable']
 return value

def local_rows(rows):
 if not isinstance(rows,list): return rows
 return [{tr(k): (tr(v) if k in ('role','Role','status','old','new','Metric','Locked') else v) for k,v in r.items()} if isinstance(r,dict) else r for r in rows]

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap');
html,body,[data-testid="stAppViewContainer"],button,input,textarea,select,[data-testid="stMarkdownContainer"],h1,h2,h3 {font-family:"Noto Sans Thai",sans-serif !important;}

[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {max-width:100% !important; padding-left:1.5rem !important; padding-right:1.5rem !important;}
@media(max-width:640px){[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] {padding-left:0.75rem !important;padding-right:0.75rem !important;}}

.st-key-admin_login_btn button {background:#2563eb!important;color:white!important;border-color:#2563eb!important;}
.st-key-admin_logout_btn button {background:#b45309!important;color:white!important;border-color:#b45309!important;}
.st-key-site_logout_btn button {background:#dc2626!important;color:white!important;border-color:#dc2626!important;}
</style>""", unsafe_allow_html=True)
def brand():
    st.markdown("""<div style="display:flex;align-items:center;gap:12px;margin:8px 0 20px"><svg width="48" height="54" viewBox="0 0 48 54" xmlns="http://www.w3.org/2000/svg"><path d="M24 2L45 10V29Q45 43 24 52Q3 43 3 29V10Z" fill="#172033" stroke="#D4AF37" stroke-width="2"/><path d="M11 15H37V21H27V39H21V21H11Z" fill="#D4AF37"/></svg><div><div style="font-size:24px;font-weight:900;letter-spacing:1px;color:#D4AF37">Thuglife</div><div style="font-size:10px;letter-spacing:3px;opacity:.8">GUILD ANALYTICS</div></div></div>""", unsafe_allow_html=True)
def language_picker():
    st.radio('Language / ภาษา', ['English','ไทย'], key='language_picker', horizontal=True,
             index=0 if st.session_state.get('language','ไทย') == 'English' else 1,
             on_change=lambda: st.session_state.update(language=st.session_state.language_picker))

def hide_sidebar():
    st.markdown('''<style>[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"], [data-testid="stExpandSidebarButton"] {display:none!important;}</style>''', unsafe_allow_html=True)


from production_db import connect
try:
    db = connect(st.secrets["supabase"]["url"], st.secrets["supabase"]["key"])
except Exception:
    st.error("ไม่สามารถเชื่อมต่อฐานข้อมูล Production กรุณาตรวจสอบ [supabase] ใน Secrets และรัน 01_schema.sql")
    st.stop()

def get(k, d):
    r = db.execute('SELECT value FROM state WHERE key=?', (k,)).fetchone()
    return json.loads(r[0]) if r else d

def put(k, v):
    db.execute('INSERT OR REPLACE INTO state VALUES (?,?)', (k, json.dumps(v, ensure_ascii=False)))
    db.commit()

REPORT_CATEGORIES=['Difficult to Contact','AFK','Late Attendance','No Show','Disobey Orders','Abandon Party','Abandon Battlefield','Toxic Behavior','Lack of Cooperation','Other']

def category_label(key):
    return get('report_category_labels',{}).get(key,key)

def active_categories():
    disabled=set(get('report_categories_disabled',[]))
    return [c for c in get('report_categories',REPORT_CATEGORIES) if c not in disabled]

def discipline(mid):
    approved={r['match'] for r in get('member_reports',[]) if r['target']==mid and r['category']=='Difficult to Contact' and r['status']=='Approved'}
    evaluations=get('contact_evaluations',{})
    streak=0; restricted=False; recovery=0
    for e in sorted(get('events',[]),key=lambda e:(e['date'],e.get('time',''),e['id'])):
        if not e.get('confirmed'): continue
        eid=e['id']; normal=evaluations.get(f'{eid}:{mid}')=='Normal'
        if eid in approved:
            streak+=1; recovery=0
            if streak>=2: restricted=True
        elif normal:
            streak=0
            if restricted:
                recovery+=1
                if recovery>=2: restricted=False; recovery=0
        else:
            streak=0; recovery=0
    return streak,restricted,recovery

def restricted_members():
    return {m['id'] for m in get('members',[]) if discipline(m['id'])[1]}

def main_violations(parties):
    blocked=restricted_members()
    return {s['member'] for p in parties if p['field']=='Main' for s in p['slots'] if s['member'] in blocked}

def digest(p, s):
    return hashlib.pbkdf2_hmac('sha256', p.encode(), bytes.fromhex(s), 200000).hex()

def hashed(p):
    s = secrets.token_hex(16)
    return [s, digest(p, s)]

def verify(p, h):
    return hmac.compare_digest(digest(p, h[0]), h[1])
if not db.execute('SELECT username FROM admin_accounts WHERE super_admin=1').fetchone():
    password = st.secrets.get('admin', {}).get('password', '')
    if len(password) < 12:
        st.error('กรุณาตั้ง admin.password อย่างน้อย 12 ตัวอักษร')
        st.stop()
    db.execute('INSERT OR IGNORE INTO admin_accounts VALUES (?,?,1)', (st.secrets.get('admin', {}).get('username', 'admin'), json.dumps(hashed(password))))
    db.commit()
def account(u):
    return db.execute('SELECT username,password,super_admin FROM admin_accounts WHERE username=?', (u,)).fetchone()
LEGACY_ROLES = {'Tank', 'Healer', 'DPS', 'CC', 'Dispel', 'Protector', 'Objective', 'Flexible'}
roles = list(dict.fromkeys(NEW_ASSIGNED_ROLES + [r for r in get('custom_roles', []) if r.casefold() != 'flexible']))
role_meta = get('role_meta', {})
def member_roles(m):
    return [r for r in (m['roles'] if 'roles' in m else m.get('preferred_roles', [m.get('role')])) or [] if r in roles]

def save_preferred(mid, selected):
    try:
        db.execute('BEGIN IMMEDIATE')
        fresh=get('members',[])
        target=next(m for m in fresh if m['id']==mid)
        actor=account(st.session_state.get('admin_username','')) if admin else None
        authorized=bool(actor and actor[1]==st.session_state.get('admin_token'))
        if not authorized and (not signed_member() or signed_member()['id']!=mid): raise ValueError('Permission denied')
        selected=list(dict.fromkeys(r for r in selected if r in roles))
        target.update(roles=selected, role=selected[0] if selected else 'Flexible')
        target.pop('preferred_roles', None)
        put('members',fresh)
    except Exception:
        db.rollback()
        raise
def role_label(r):
    meta=role_meta.get(r,{})
    return tr(r)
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

TH.update({'Lineup History':'ประวัติการจัดทีม','Parties':'จำนวนปาร์ตี้','Assigned players':'ผู้เล่นที่จัดทีมแล้ว','Locked players':'ผู้เล่นที่ล็อก','Vacant slots':'ตำแหน่งว่าง','No saved lineup':'ยังไม่มีแผนจัดทีม','All battlefields':'ทุกสนาม','Actual battlefield':'สนามที่ลงแข่งจริง','Attendance status':'สถานะการเข้าร่วม'})

# Persistent opaque browser session; only token digests are stored in Supabase.
from pathlib import Path
import streamlit.components.v1 as components
browser_session = components.declare_component('thuglife_session', path=str(Path(__file__).parent / 'session_component'))
SESSION_TTL = 30 * 86400

def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def credential_digest(value):
    return token_digest(json.dumps(value, sort_keys=True))

def issue_session(kind, identity, credential):
    token=secrets.token_urlsafe(32)
    db.execute('BEGIN IMMEDIATE')
    try:
        sessions=get('browser_sessions',{})
        sessions={k:v for k,v in sessions.items() if v.get('expires',0)>clock.time()}
        old=st.session_state.get('browser_token')
        if old: sessions.pop(token_digest(old),None)
        sessions[token_digest(token)]={'kind':kind,'identity':identity,'credential':credential_digest(credential),'expires':clock.time()+SESSION_TTL}
        put('browser_sessions',sessions)
    except Exception:
        db.rollback(); raise
    st.session_state.browser_token=token
    st.session_state.browser_command={'command':'set','token':token,'nonce':secrets.token_hex(8)}

def revoke_session():
    token=st.session_state.get('browser_token')
    if token:
        db.execute('BEGIN IMMEDIATE')
        try:
            sessions=get('browser_sessions',{}); sessions.pop(token_digest(token),None); put('browser_sessions',sessions)
        except Exception:
            db.rollback(); raise
    st.session_state.pop('browser_token',None)
    st.session_state.browser_command={'command':'clear','nonce':secrets.token_hex(8)}

command=st.session_state.get('browser_command',{})
browser=browser_session(**command,key='browser_session_bridge',default=None)
if browser is None:
    st.stop()
if command and browser.get('ack')!=command.get('nonce'):
    st.stop()
if command:
    st.session_state.pop('browser_command',None)
if browser.get('error'):
    st.warning('Browser storage unavailable; refresh may require login.')
if not st.session_state.get('browser_token') and not command:
    token=browser.get('token')
    if isinstance(token,str) and re.fullmatch(r'[A-Za-z0-9_-]{43}',token):
        session=get('browser_sessions',{}).get(token_digest(token),{})
        if session.get('expires',0)>clock.time():
            if session.get('kind')=='admin':
                a=account(session['identity'])
                if a and credential_digest(a[1])==session['credential']:
                    st.session_state.update(admin=True,admin_username=a[0],admin_token=a[1],browser_token=token)
            elif session.get('kind')=='member':
                m=next((m for m in get('members',[]) if m['id']==session['identity'] and m['status']=='Active' and m.get('pin')),None)
                if m and credential_digest(m['pin'])==session['credential']:
                    st.session_state.update(member_id=m['id'],member_token=m['pin'],browser_token=token)
# Validate persistent sessions on each rerun, including revocation in another tab.
if st.session_state.get('browser_token'):
    entry=get('browser_sessions',{}).get(token_digest(st.session_state.browser_token),{})
    if entry.get('expires',0)<=clock.time():
        for k in ('admin','admin_username','admin_token','member_id','member_token','browser_token','login_mode'):
            st.session_state.pop(k,None)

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
        with st.form('login', clear_on_submit=True):
            u = st.text_input(tr('Username'), key='ui_49_' + str('Username'))
            p = st.text_input(tr('Password'), type='password', key='ui_49_' + str('Password'))
            go = st.form_submit_button(tr('Login'), use_container_width=True)
        if go:
            record = account(u.strip())
            if record and verify(p, json.loads(record[1])):
                issue_session('admin',record[0],record[1])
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
            issue_session('member',mid,fresh['pin'])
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
TH.update({'Guild Members':'จัดการสมาชิกกิลด์','Members':'รายชื่อสมาชิก','Party Pairing':'จัดกลุ่มผู้เล่น','Performance Metrics':'กำหนดน้ำหนักบทบาท','Weight (%)':'น้ำหนัก (%)','Lower is better':'ค่าน้อยดีกว่า','Save performance metrics':'บันทึกน้ำหนักบทบาท','Total weight':'น้ำหนักรวม','Weight must total 100%':'น้ำหนักรวมต้องเท่ากับ 100%','Restore defaults':'คืนค่าเริ่มต้น','Weight save failed':'บันทึกน้ำหนักไม่สำเร็จ กรุณาลองใหม่'})
TH.update({'Party Pairing':'ตี้ประจำ','Member':'สมาชิก','My Account':'บัญชีของฉัน','My Profile':'ข้อมูลส่วนตัว','My Leave':'การลาของฉัน','Overview':'ภาพรวมกิลด์','Calendar':'ปฏิทินการแข่งขัน','Lineup History':'ประวัติการจัดปาร์ตี้','Logout failed; please retry.':'ออกจากระบบไม่สำเร็จ กรุณาลองใหม่'})
NAV_ICONS={'Dashboard':'dashboard','Competitions':'calendar_month','Match Comparison':'bar_chart','Player Comparison':'group','Guild Management':'settings','Guild League Management':'groups','Admin Management':'admin_panel_settings','My Dashboard':'person','My Lineup':'groups','Member Reporting':'assignment','My Account':'manage_accounts'}

def nav_select(main, sub):
    st.session_state['ui_42_Menu']=main
    st.session_state['ui_42_Page']=sub
    st.session_state.pop('calendar_open',None)
    st.session_state.pop('calendar_match',None)
    st.query_params['menu']=main
    st.query_params['page']=sub

with st.sidebar:
    brand()
    st.caption(f"{current[0]} — {tr('Super Admin' if current[2] else 'Admin')}" if admin else member['name']+' — '+tr('Member')+' · '+member.get('job',''))
    menus = {'Dashboard':['Overview'],'Competitions':['Calendar'],'Match Comparison':['Match Comparison'],'Player Comparison':['Player Comparison']}
    if admin:
        menus.update({'Guild Management':['Members','Party Pairing','Leave History','Role Management','Member Reports','Report Categories'],'Guild League Management':['Guild League Management','Lineup History'],'Admin Management':['Admin Management','Change Password']})
    else:
        menus={'Dashboard':['Overview'],'My Dashboard':['My Dashboard'],'My Lineup':['My Lineup'],**{k:v for k,v in menus.items() if k!='Dashboard'},'Member Reporting':['Report Member','My Submitted Reports','My Behavior History'],'My Account':['My Profile','My Leave']}
    menu=st.session_state.get('ui_42_Menu',st.query_params.get('menu','Dashboard'))
    if menu not in menus: menu='Dashboard'
    page=st.session_state.get('ui_42_Page',st.query_params.get('page',menus[menu][0]))
    if page=='Guild Members': page=st.session_state.get('guild_member_subpage','Members')
    if page not in menus[menu]: page=menus[menu][0]
    st.session_state.update(ui_42_Menu=menu,ui_42_Page=page)
    st.query_params['menu']=menu
    st.query_params['page']=page
    st.markdown("""<style>
    [data-testid="stSidebar"] [class*="st-key-nav_"] {margin:0!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_"] button {
        position:relative; display:flex!important; justify-content:flex-start!important;
        align-items:center!important; text-align:left!important; gap:.55rem!important;
        border:0!important; border-left:3px solid transparent!important;
        min-height:38px!important; padding:6px 10px!important; background:transparent;
    }
    [data-testid="stSidebar"] [class*="st-key-nav_"] button [data-testid="stMarkdownContainer"] {flex:1; text-align:left!important; justify-content:flex-start!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_"] button p {text-align:left!important; margin:0!important; line-height:1.35!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_"] button > div {justify-content:flex-start!important; text-align:left!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_active_"] button {background:#D4AF3720!important;color:#D4AF37!important;border-left-color:#D4AF37!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_"] button:hover {background:#D4AF3715;}
    [data-testid="stSidebar"] [class*="st-key-nav_child_"] button, [data-testid="stSidebar"] [class*="st-key-nav_active_child_"] button {padding-left:34px!important; min-height:36px!important;}
    [data-testid="stSidebar"] [class*="st-key-nav_parent_"] button::after {content:'▸'; margin-left:auto; color:#94A3B8;}
    [data-testid="stSidebar"] [class*="st-key-nav_active_parent_"] button::after {content:'▸'; margin-left:auto; color:#D4AF37;}
    [data-testid="stSidebar"] [class*="st-key-nav_active_open_"] button::after {content:'▾'; margin-left:auto; color:#D4AF37;}
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [class*="st-key-nav_"]) {gap:4px!important;}
    </style>""",unsafe_allow_html=True)
    for i,(main,children) in enumerate(menus.items()):
        multi=len(children)>1
        selected=main==menu
        expanded=selected and not st.session_state.get('nav_collapsed',False)
        label=tr(main)
        nav_key=('nav_active_open_' if expanded and multi else 'nav_active_parent_' if selected and multi else 'nav_parent_' if multi else 'nav_active_' if selected else 'nav_main_')+str(i)
        def choose_main(main=main,children=children,multi=multi):
            same=st.session_state.get('ui_42_Menu')==main
            if same and multi:
                st.session_state['nav_collapsed']=not st.session_state.get('nav_collapsed',False)
            else:
                st.session_state['nav_collapsed']=False
                nav_select(main,children[0])
        st.button(label,icon=':material/'+NAV_ICONS[main]+':',key=nav_key,use_container_width=True,on_click=choose_main)
        if multi and expanded:
            for j,sub in enumerate(children):
                st.button(tr(sub),key=('nav_active_child_' if page==sub else 'nav_child_')+str(i)+'_'+str(j),use_container_width=True,on_click=nav_select,args=(main,sub))
    st.divider()
    language_picker()
    if st.button(tr('Logout'),use_container_width=True,key='site_logout_btn'):
        try: revoke_session()
        except Exception:
            st.error(tr('Logout failed; please retry.')); st.stop()
        for k in list(st.session_state.keys()):
            if k not in ('language','browser_command','browser_session_bridge'): st.session_state.pop(k,None)
        st.query_params.clear()
        st.rerun()
if menu=='Competitions' and st.session_state.get('calendar_open'):
    page=st.session_state['calendar_open']
    if not admin and page=='Match Results': page='Competition Details'
M = get('members', [])
E = get('events', [])
L = get('leaves', [])
active = [m for m in M if m['status'] == 'Active']
names = {m['id']: m['name'] for m in M}
TH.update({'Preferred Role':'บทบาทที่อยากเล่น','Assigned Role':'หน้าที่ที่ได้รับมอบหมาย','Recommended Role':'บทบาทแนะนำจากสถิติ','Not specified':'ยังไม่ระบุ','Insufficient data':'ข้อมูลไม่เพียงพอ','Joined date':'วันที่เข้าร่วมกิลด์','Role save failed':'บันทึกบทบาทไม่สำเร็จ กรุณาลองใหม่'})
stat_score=statistical_power(E,get('player_statistics',[]),datetime.now(timezone(timedelta(hours=7))).date(),get('power_weights',{}))
TH.update({'Role analysis period':'ช่วงเวลาวิเคราะห์บทบาท','Assigned role history':'ประวัติหน้าที่ที่ได้รับมอบหมาย','No assigned role recorded':'ไม่มีข้อมูลหน้าที่ที่ได้รับมอบหมาย','Latest assigned role':'หน้าที่ที่ได้รับมอบหมายล่าสุด','Save roles':'บันทึกบทบาท'})
def analysis_period(key):
    today=datetime.now(timezone(timedelta(hours=7))).date()
    options={'1 week':7,'2 weeks':14,'4 weeks':28,'8 weeks':56,'12 weeks':84,'All time':0,'Custom':0}
    period=st.selectbox(tr('Role analysis period'),list(options),format_func=tr,key=key+'_period')
    start=today-timedelta(days=options[period]-1) if options[period] else date.min
    end=today
    if period=='Custom':
        a,b=st.columns(2)
        start=a.date_input(tr('Start'),today-timedelta(days=6),key=key+'_start')
        end=b.date_input(tr('End'),today,key=key+'_end')
    if start>end: st.error(tr('Invalid date range')); st.stop()
    return start,end

role_history_lineups=get('match_lineups',{})
TH.update({'Assigned role history':'ประวัติหน้าที่ที่ได้รับมอบหมาย','No assigned role recorded':'ไม่มีข้อมูลหน้าที่ที่ได้รับมอบหมาย','Recommended Role':'บทบาทจากสถิติ'})
def assigned_history(mid,start,end,field=None,event_ids=None):
    lineups=role_history_lineups
    result=[]
    for e in sorted(E,key=lambda e:(e['date'],e.get('time','')),reverse=True):
        if not e.get('confirmed') or not start.isoformat()<=e['date']<=end.isoformat(): continue
        if event_ids is not None and e['id'] not in event_ids: continue
        for p in lineups.get(str(e['id']),[]):
            if field and p['field']!=field: continue
            for slot in p['slots']:
                if slot.get('member')!=mid: continue
                rr=[r for r in slot.get('roles',[slot.get('role')]) if r and r!='Flexible']
                if rr: result.append({tr('Date'):e['date'],tr('Opponent'):e['opponent'],tr('Battlefield'):tr(p['field']),tr('Assigned Role'):', '.join(role_label(r) for r in rr)})
    return result

def role_analysis(mid,start,end,field=None):
    scorer=statistical_power(E,get('player_statistics',[]),end,get('power_weights',{}),start,end)
    scores=role_scores(mid,field,scorer)
    st.metric(tr('Recommended Role'),role_label(max(scores,key=scores.get)) if scores else tr('Insufficient data'))
    st.metric(tr('Player Power'),f"{max(scores.values()):.1f} / 20" if scores else '—')
    if scores: st.dataframe([{tr('Recommended Role'):role_label(r),tr('Player Power'):round(v,1)} for r,v in sorted(scores.items(),key=lambda x:-x[1])],hide_index=True)
    st.subheader(tr('Assigned role history'))
    history=assigned_history(mid,start,end,field)
    if history: st.dataframe(history,hide_index=True)
    else: st.info(tr('No assigned role recorded'))

def role_scores(mid, field=None, scorer=None):
    scorer=scorer or stat_score
    out={}
    for r in roles:
        vals=[scorer(mid,[r],f) for f in ([field] if field else ['Main','Secondary'])]
        vals=[v for v in vals if v is not None]
        if vals: out[r]=sum(vals)/len(vals)
    return out
def best_role(mid,field=None,scorer=None):
    scores=role_scores(mid,field,scorer)
    return max(scores,key=scores.get) if scores else None
def suitability(m,required,field):
    vals=role_scores(m['id'],field)
    return (sum(vals.get(r,0) for r in required)/len(required) if required else max(vals.values(),default=-1),sum(r in member_roles(m) for r in required))

st.title(tr('Thuglife Dashboard') if page=='Overview' else tr(page))
if menu=='Competitions' and page!='Calendar':
    if st.button(tr('Back to Calendar')):
        st.session_state.pop('calendar_open',None); st.session_state.pop('calendar_match',None); st.rerun()

def display_date(value):
    try: return date.fromisoformat(str(value)[:10]).strftime('%d/%m/%Y')
    except ValueError: return str(value)
def match_label(e):
    return f"{display_date(e['date'])} {str(e.get('time',''))[:5]} — {e['opponent']}"
def guild_name_input(events, key):
    known={}
    for e in sorted(events,key=lambda x:(x['date'],x.get('time','')),reverse=True):
        name=e.get('opponent','').strip()
        if name: known.setdefault(' '.join(name.split()).casefold(),name)
    options=list(known.values())
    chosen=st.selectbox(tr('Guild Name'),options,index=None,placeholder='Search previous guilds',key=key+'_guild')
    new=st.text_input(tr('New guild name (optional)'),key=key+'_new_guild').strip()
    name=new or chosen or ''
    return known.get(' '.join(name.split()).casefold(),name)

def choose_event():
    if menu=='Competitions' and st.session_state.get('calendar_match') is not None:
        return next((e for e in E if e['id']==st.session_state['calendar_match']),None)
    if not E:
        st.info(tr('No competitions'))
        return None
    return st.selectbox(tr('Match'), E if admin else [e for e in E if e.get('confirmed')], format_func=lambda e: match_label(e), key='ui_62_' + str('Match'))

def member_auth():
    return signed_member()
def show_member_lineup(e, full=False):
    parties=get('match_lineups',{}).get(str(e['id']),[])
    own=next((p for p in parties if any(x['member']==member['id'] for x in p['slots'])),None) if member else None
    st.markdown(f"**Thuglife vs {e['opponent']}**")
    st.caption(match_label(e))
    if own:
        slot=next(x for x in own['slots'] if x['member']==member['id'])
        for col,label,value in zip(st.columns(3),['Field','Raid','Party'],[own['field'],own['raid'],own['name']]): col.metric(label,value)
        st.caption(tr('Assigned Role')+': '+', '.join(role_label(r) for r in slot.get('roles',[slot['role']])))
        st.caption('Party Role: '+', '.join(role_label(r) for r in own.get('party_roles',[])))
    elif member: st.info(tr('Awaiting Lineup Assignment'))
    if full:
        field=st.radio(tr('Field'),['All','Main','Secondary'],horizontal=True,key='member_lineup_field')
        visible=[p for p in parties if field=='All' or p['field']==field]
        if own in visible: visible.remove(own); visible.insert(0,own)
    else: visible=[own] if own else []
    for i in range(0,len(visible),3 if full else 1):
        group=visible[i:i+(3 if full else 1)]
        for col,p in zip(st.columns(len(group)),group):
            with col.container(border=True):
                st.markdown(f"**{p['name']}**"+(' · YOUR PARTY' if p==own else ''))
                st.caption(p['field']+' · '+p['raid'])
                for slot in p['slots']:
                    m=next((m for m in M if m['id']==slot['member']),{})
                    job=m.get('job',''); icon,color=JOB_STYLE.get(job,('·','#94a3b8'))
                    me=bool(member and slot['member']==member['id'])
                    label=html.escape(m.get('name','Vacant'))+(' · YOU' if me else '')
                    role=html.escape(', '.join(role_label(r) for r in slot.get('roles',[slot['role']])))
                    st.markdown(f'<div style="padding:8px;border:1px solid {"#D4AF37" if me else color};border-radius:6px;background:{color}16;color:{color}"><b>{label}</b><br><small>{html.escape(job)} · {role}</small></div>',unsafe_allow_html=True)

def next_member_events():
    return sorted([e for e in E if not e.get('confirmed') and e['date']>=datetime.now(timezone(timedelta(hours=7))).date().isoformat()],key=lambda e:(e['date'],e.get('time','')))

TH.update({
    'Eligible': 'มีสิทธิ์ลงสนาม',
    'Restricted': 'ถูกจำกัดสิทธิ์',
    'Reported Count': 'จำนวนครั้งที่ถูกรายงาน',
    'Only approved reports count.': 'นับเฉพาะรายงานที่ได้รับการอนุมัติจากผู้ดูแลระบบ',
    'Main Field restricted. Verified recovery: {recovery}/2.': 'ถูกจำกัดสิทธิ์สนามหลัก ผ่านการประเมินเพื่อคืนสิทธิ์ {recovery}/2 นัด',
})


TH.update({'Party Pairing':'ตี้ประจำ','Group name':'ชื่อตี้ประจำ','Group members':'สมาชิกตี้ประจำ','Save group':'บันทึกตี้ประจำ','Delete group':'ยกเลิกตี้ประจำ','Pairing conflict':'สมาชิกตี้ประจำต้องอยู่ปาร์ตี้เดียวกัน','New group':'สร้างตี้ประจำ','Group requires 2–5 unique members':'ตี้ประจำต้องมีสมาชิก 2–5 คนและไม่ซ้ำกับตี้อื่น'})

def pairing_groups():
    return get('party_pairings',[])

def pairing_issues(parties, groups, eligible, restricted):
    locations={s['member']:i for i,p in enumerate(parties) for s in p['slots'] if s['member'] is not None}
    issues=set()
    for g in groups:
        mids=set(g['members']) & set(eligible)
        placed=mids & locations.keys()
        if placed and (placed!=mids or len({locations[m] for m in placed})!=1 or (mids & restricted and any(parties[locations[m]]['field']=='Main' for m in placed))): issues.add(g['id'])
    return issues

def paired_action(parties, raids, action, eligible, roles, groups, restricted):
    op=action['op']; loc={s['member']:(i,j) for i,p in enumerate(parties) for j,s in enumerate(p['slots']) if s['member'] is not None}
    if op in ('swap','assign'):
        dst=tuple(action['second']) if op=='swap' else (action['index'],action['slot'])
        target=parties[dst[0]]['slots'][dst[1]]['member']
        mid=parties[action['first'][0]]['slots'][action['first'][1]]['member'] if op=='swap' else action['member']
        g=next((g for g in groups if mid is not None and mid in g['members']),None)
        if g and len(set(g['members']) & eligible)>1 and (mid not in loc or loc[mid][0]!=dst[0]):
            mids=[m for m in g['members'] if m in eligible]; dest=parties[dst[0]]
            if dest.get('party_lock') or (dest['field']=='Main' and set(mids)&restricted): raise ValueError('Pairing conflict')
            if target is not None: raise ValueError('Move paired group to vacant slots')
            for m in mids:
                if m in loc:
                    i,j=loc[m]
                    if parties[i].get('party_lock') or parties[i]['slots'][j].get('lock'): raise ValueError('locked')
            free=[j for j,t in enumerate(dest['slots']) if not t.get('lock') and (t['member'] is None or t['member'] in mids)]
            if len(free)<len(mids) or dst[1] not in free: raise ValueError('Not enough vacant slots for group')
            for m in mids:
                if m in loc: i,j=loc[m]; parties[i]['slots'][j]['member']=None
            free.remove(dst[1]); free.insert(0,dst[1]); mids.remove(mid); mids.insert(0,mid)
            for m,j in zip(mids,free): dest['slots'][j]['member']=m
            return
        if op=='assign' and mid is None and target is not None:
            g=next((g for g in groups if target in g['members']),None)
            if g:
                for m in g['members']:
                    if m in loc:
                        i,j=loc[m]
                        if parties[i].get('party_lock') or parties[i]['slots'][j].get('lock'): raise ValueError('locked')
                for m in g['members']:
                    if m in loc: i,j=loc[m]; parties[i]['slots'][j]['member']=None
                return
    board_action(parties,raids,action,eligible,roles)

def place_pairs(parties, groups, eligible, restricted, member_map):
    used={s['member'] for p in parties for s in p['slots'] if s['member'] is not None}
    reserved=set()
    for g in groups:
        mids=[m for m in g['members'] if m in eligible]; reserved.update(mids)
        anchors={i for i,p in enumerate(parties) for s in p['slots'] if s['member'] in mids}
        if len(anchors)>1: raise ValueError('Pairing conflict: '+g['name'])
        missing=[m for m in mids if m not in used]
        if not missing: continue
        for i,p in enumerate(parties):
            if anchors and i not in anchors or p.get('party_lock') or (p['field']=='Main' and set(mids)&restricted): continue
            free=[s for s in p['slots'] if s['member'] is None and not s.get('lock')]
            if len(free)<len(missing): continue
            # Match role requirements first; never split the group.
            def fit(todo, slots):
                if not todo: return []
                m=todo[0]
                for j,t in sorted(enumerate(slots),key=lambda jt:suitability(member_map[m],[r for r in jt[1].get('roles',[jt[1]['role']]) if r!='Flexible'],p['field']),reverse=True):
                    if True:
                        rest=fit(todo[1:],slots[:j]+slots[j+1:])
                        if rest is not None: return [(m,t)]+rest
                return None
            plan=fit(missing,free)
            if plan is None: continue
            for m,t in plan: t['member']=m; used.add(m)
            break
        else:
            if anchors: raise ValueError('Pairing conflict: '+g['name'])
    return used | reserved

def behavior_summary(mid):
    streak,blocked,recovery=discipline(mid)
    approved_count=sum(r.get('target')==mid and r.get('status')=='Approved' for r in get('member_reports',[]))
    st.subheader(tr('Battlefield Eligibility'))
    a,b,c=st.columns(3)
    a.metric(tr('Main Field'),tr('Restricted' if blocked else 'Eligible'))
    b.metric(tr('Secondary Field'),tr('Eligible'))
    c.metric(tr('Reported Count'),approved_count)
    if blocked: st.warning(tr('Main Field restricted. Verified recovery: {recovery}/2.').format(recovery=recovery))
    st.caption(tr('Only approved reports count.'))

def report_write(transform):
    try:
        db.execute('BEGIN IMMEDIATE')
        rows=get('member_reports',[])
        transform(rows)
        db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('member_reports',json.dumps(rows,ensure_ascii=False)))
        db.commit()
    except Exception:
        db.rollback(); raise

if page=='Report Member' and member:
    with st.form('report_member'):
        target=st.selectbox(tr('Reported member'),[m['id'] for m in M if m['id']!=member['id']],format_func=lambda x:names[x],index=None)
        match=st.selectbox(tr('Competition'),[None]+[e['id'] for e in E],format_func=lambda x: 'General' if x is None else match_label(next(e for e in E if e['id']==x)))
        category=st.selectbox(tr('Category'),active_categories(),format_func=category_label)
        detail=st.text_area(tr('Incident details'),max_chars=4000)
        evidence=st.file_uploader(tr('Evidence (optional)'),type=['png','jpg','jpeg','webp'])
        submit=st.form_submit_button(tr('Submit Report'))
    if submit:
        if target is None or category not in active_categories() or not detail.strip() or (category=='Difficult to Contact' and match is None): st.error('Select member, enter details and select a competition for contact reports.')
        elif evidence and evidence.size>2*1024*1024: st.error('Evidence must be under 2 MB.')
        else:
            import base64
            row=dict(id=secrets.token_hex(8),reporter=member['id'],target=target,match=match,category=category,detail=detail.strip(),evidence=base64.b64encode(evidence.getvalue()).decode() if evidence else '',status='Pending',created=datetime.now(timezone.utc).isoformat())
            def add(rows):
                if any(r['reporter']==row['reporter'] and r['target']==target and r['match']==match and r['category']==category and r['status']!='Withdrawn' for r in rows): raise ValueError('Report already submitted for this member/category/match.')
                rows.append(row)
            try: report_write(add); st.success(tr('Report submitted.'))
            except ValueError as exc: st.error(str(exc))
elif page=='My Submitted Reports' and member:
    for r in get('member_reports',[]):
        if r['reporter']!=member['id']: continue
        with st.container(border=True):
            st.write(names.get(r['target'],'Unknown'),r['category'],r['status']); st.text(r['detail']); st.text(r.get('decision',''))
            if r['status']=='Rejected':
                extra=st.text_area(tr('Additional evidence / reconsideration'),key='reconsider_'+r['id'])
                if st.button(tr('Request reconsideration'),key='reopen_'+r['id']) and extra.strip():
                    def reopen(rows):
                        x=next(x for x in rows if x['id']==r['id'] and x['reporter']==member['id'] and x['status']=='Rejected'); x.update(status='Pending',reconsideration=extra)
                    report_write(reopen); st.rerun()
elif page=='My Behavior History' and member:
    behavior_summary(member['id'])
    for r in get('member_reports',[]):
        if r['target']!=member['id']: continue
        with st.container(border=True):
            st.write(category_label(r['category']),r['status']); st.caption(next((match_label(e) for e in E if e['id']==r['match']),'General'))
            st.text(r.get('public_summary','Awaiting review')); st.text(r.get('public_decision',''))
            explanation=st.text_area(tr('Your explanation / appeal'),key='explain_'+r['id'],value=r.get('explanation',''))
            if st.button(tr('Submit explanation'),key='appeal_'+r['id']) and explanation.strip():
                def explain(rows):
                    x=next(x for x in rows if x['id']==r['id'] and x['target']==member['id']); x['explanation']=explanation
                report_write(explain); st.rerun()
elif page=='Member Reports' and admin:
    import base64
    for r in reversed(get('member_reports',[])):
        with st.expander(f"{names.get(r['target'],'Unknown')} — {category_label(r['category'])} — {r['status']}"):
            st.caption('Reporter (admin only): '+names.get(r['reporter'],'Unknown')); st.text(r['detail']); st.text(r.get('explanation','')); st.text(r.get('reconsideration',''))
            if r.get('evidence'):
                st.download_button('Download evidence',base64.b64decode(r['evidence']),file_name='evidence.bin',key='evidence_'+r['id'])
            with st.form('review_'+r['id']):
                summary=st.text_area(tr('Public incident summary (remove reporter identity)'),value=r.get('public_summary',''))
                decision=st.text_area(tr('Public decision / reason (anonymous)'),value=r.get('public_decision',''))
                status=st.selectbox(tr('Decision'),['Approved','Rejected'])
                submit=st.form_submit_button(tr('Save decision'))
            if submit:
                if not summary.strip() or not decision.strip(): st.error('Both fields required.')
                else:
                    def review(rows):
                        x=next(x for x in rows if x['id']==r['id']); x.setdefault('audit',[]).append(dict(status=x['status'],decision=x.get('public_decision',''),at=datetime.now(timezone.utc).isoformat(),reviewer=current[0])); x.update(status=status,public_summary=summary,public_decision=decision,decision=decision,reviewer=current[0])
                    report_write(review); st.rerun()
elif page=='Party Pairing' and admin:
    groups=pairing_groups(); lookup={m['id']:m for m in M}
    for g in groups:
        st.write('🔗 '+g['name']+' — '+', '.join(lookup.get(m,{}).get('name',str(m)) for m in g['members']))
    choice=st.selectbox(tr('Group name'),['']+[g['id'] for g in groups],format_func=lambda k:next((g['name'] for g in groups if g['id']==k),tr('New group')))
    old=next((g for g in groups if g['id']==choice),{})
    taken={m for g in groups if g['id']!=choice for m in g['members']}
    options=[m['id'] for m in M if m['id'] not in taken and (m['status']=='Active' or m['id'] in old.get('members',[]))]
    with st.form('pair_'+str(choice)):
        name=st.text_input(tr('Group name'),value=old.get('name',''))
        mids=st.multiselect(tr('Group members'),options,default=[m for m in old.get('members',[]) if m in options],format_func=lambda m:lookup[m]['name'],max_selections=5,placeholder=tr('Group members'))
        submit=st.form_submit_button(tr('Save group'))
    if submit:
        fresh=pairing_groups(); others=[g for g in fresh if g['id']!=choice]
        if not name.strip() or not 2<=len(mids)<=5 or set(mids)&{m for g in others for m in g['members']}: st.error(tr('Group requires 2–5 unique members'))
        else:
            put('party_pairings',others+[dict(id=choice or secrets.token_hex(8),name=name.strip(),members=mids)]); st.rerun()
    if choice and st.button(tr('Delete group')):
        put('party_pairings',[g for g in pairing_groups() if g['id']!=choice]); st.rerun()
elif page=='Report Categories' and admin:
    cats=get('report_categories',REPORT_CATEGORIES)
    labels=get('report_category_labels',{})
    disabled=set(get('report_categories_disabled',[]))
    reports=get('member_reports',[])
    a,b,c=st.columns(3)
    a.metric(tr('Total categories'),len(cats))
    b.metric('Active',sum(k not in disabled for k in cats))
    c.metric(tr('Inactive'),sum(k in disabled for k in cats))
    st.dataframe([{'Category':labels.get(k,k),'Status':'Inactive' if k in disabled else 'Active','Reports':sum(r.get('category')==k for r in reports)} for k in cats],hide_index=True,use_container_width=True)
    st.subheader(tr('Manage category'))
    target=st.selectbox(tr('Select category'),[None]+cats,format_func=lambda k: 'Add new category' if k is None else labels.get(k,k))
    with st.form('category_editor'):
        label=st.text_input(tr('Category name'),value=labels.get(target,target or ''),max_chars=80)
        enabled=st.checkbox('Active',value=target not in disabled,disabled=target=='Difficult to Contact')
        if target=='Difficult to Contact': st.caption('Required category for Main Field restriction.')
        save=st.form_submit_button(tr('Save category'),use_container_width=True)
    if save:
        label=label.strip()
        if not label or any(k!=target and label.casefold() in (k.casefold(),labels.get(k,k).casefold()) for k in cats):
            st.error('Enter a unique category name.')
        else:
            key=target if target is not None else label
            if target is None: cats.append(key)
            labels[key]=label
            if enabled or key=='Difficult to Contact': disabled.discard(key)
            else: disabled.add(key)
            db.execute('BEGIN IMMEDIATE')
            try:
                for k,v in [('report_categories',cats),('report_category_labels',labels),('report_categories_disabled',sorted(disabled))]:
                    db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',(k,json.dumps(v,ensure_ascii=False)))
                db.commit()
            except Exception:
                db.rollback(); raise
            st.rerun()
    st.caption('Inactive categories are hidden from new reports. Existing reports and disciplinary rules are preserved.')
elif page=='Contact Evaluation' and admin:
    matches=[e for e in E if e.get('confirmed')]
    if matches:
        e=st.selectbox(tr('Competition'),matches,format_func=match_label)
        present={a['member'] for a in e.get('attendance',[]) if a['status']=='Present'}
        mids=[s['member'] for p in get('match_lineups',{}).get(str(e['id']),[]) if p['field']=='Secondary' for s in p['slots'] if s['member'] in present]
        values=get('contact_evaluations',{})
        selected=st.multiselect(tr('Verified normal contact (present in Secondary Field)'),list(dict.fromkeys(mids)),default=[m for m in dict.fromkeys(mids) if values.get(f"{e['id']}:{m}")=='Normal'],format_func=lambda m:names.get(m,str(m)))
        if st.button(tr('Save evaluation')):
            for m in mids: values.pop(f"{e['id']}:{m}",None)
            for m in selected: values[f"{e['id']}:{m}"]='Normal'
            put('contact_evaluations',values); st.rerun()
elif page in ('My Lineup','Competition Details'):
    events=next_member_events()
    e=choose_event() if page=='Competition Details' else st.selectbox('Match',events,format_func=match_label) if events else None
    if e:
        if page=='Competition Details': st.info('Awaiting Match Results' if e['date']<date.today().isoformat() else 'Upcoming')
        show_member_lineup(e,True)
    else: st.info(tr('No upcoming competitions'))
elif page == 'My Dashboard' and member:
    st.subheader(member['name'])
    behavior_summary(member['id'])
    upcoming=next_member_events()
    if upcoming:
        with st.container(border=True):
            st.subheader(tr('My Next Competition'))
            show_member_lineup(upcoming[0])
    st.caption(tr('Preferred Role') + ': ' + (', '.join(role_label(r) for r in member_roles(member)) or tr('Not specified')))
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
    role_analysis(member['id'],start,end,None if field=='All battlefields' else field)
    events = {e['id']:e for e in E}
    records = []
    for r in get('player_statistics', []):
        e = events.get(r['match'])
        if r['member'] != member['id'] or not e or not e.get('confirmed'): continue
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
elif page in ('Overview','Player Comparison'):
    import pandas as pd
    import plotly.graph_objects as go
    from html import escape
    today=datetime.now(timezone(timedelta(hours=7))).date()
    periods={'Last 7 Days':7,'Last 2 Weeks':14,'Last 4 Weeks':28,'Last 8 Weeks':56,'Last 12 Weeks':84,'All Time':0,'Custom Date':0}
    period=st.selectbox(tr('Period'),list(periods),format_func=tr,index=2 if page=='Overview' else 0,key='period_'+page)
    start=today-timedelta(days=periods[period]-1) if periods[period] else date.min; end=today
    if period=='Custom Date':
        a,b=st.columns(2); start=a.date_input(tr('Start'),today-timedelta(days=6)); end=b.date_input(tr('End'),today)
    if start>end: st.error(tr('Invalid date range')); st.stop()
    confirmed=sorted([e for e in E if e.get('confirmed') and start.isoformat()<=e['date']<=end.isoformat()],key=lambda e:(e['date'],e.get('time','')))
    if page=='Player Comparison':
        kind=st.selectbox(tr('Competition Type'),['Guild League','All Competitions','Guild War','Mirror World'],format_func=tr)
        if kind!='All Competitions': confirmed=[e for e in confirmed if e.get('type','Guild League')==kind]
    ids={e['id'] for e in confirmed}; allrows=[r for r in get('player_statistics',[]) if r['match'] in ids]
    field=st.radio(tr('Battlefield'),['All Fields','Main','Secondary'],format_func=tr,horizontal=True)
    rows=[r for r in allrows if field=='All Fields' or r['battlefield']==field]
    attendance=[r for e in confirmed for r in e.get('attendance',[])]
    def totals(rs,avg=False):
        n=len({r['match'] for r in rs}); return {m:sum(r['values'].get(m,0) or 0 for r in rs)/(n if avg and n else 1) for m in METRICS} if n else {}
    def trend(metric,mid=None):
        return {match_label(e):sum(r['values'].get(metric,0) or 0 for r in rr) if rr else None for e in confirmed for rr in [[r for r in rows if r['match']==e['id'] and (mid is None or r['member']==mid)]]}
    power=statistical_power(confirmed,allrows,today,get('power_weights',{}),start,end)
    def member_power(m):
        vals=role_scores(m['id'],None if field=='All Fields' else field,power); return max(vals.values()) if vals else None
    if page=='Overview':
        scored=[e for e in confirmed if e.get('score') and len(e['score'])==2]
        wins=sum(e['score'][0]>e['score'][1] for e in scored); losses=sum(e['score'][0]<e['score'][1] for e in scored)
        present=sum(r['status']=='Present' for r in attendance)
        attended=[e for e in confirmed if e.get('attendance')]
        streak=0
        for e in reversed(scored):
            if e['score'][0]<=e['score'][1]: break
            streak+=1
        def markup(body): st.markdown(body,unsafe_allow_html=True)
        def navigate(menu_name,page_name,match=None):
            nav_select(menu_name,page_name); st.session_state['nav_collapsed']=False
            st.session_state.pop('calendar_open',None); st.session_state.pop('calendar_match',None)
            if match is not None:
                st.session_state['calendar_match']=match
                st.session_state['calendar_open']='Match Comparison' if next(e for e in E if e['id']==match).get('confirmed') else 'Match Results'
        def line_chart(data,label,color='#C3AB7C',percent=False):
            fig=go.Figure(go.Scatter(x=list(data),y=list(data.values()),mode='lines+markers',line=dict(color=color,width=3),marker=dict(size=6),name=label,connectgaps=False))
            fig.update_layout(height=260,margin=dict(l=12,r=12,t=12,b=12),showlegend=False,xaxis=dict(type='category',tickangle=-20),yaxis=dict(ticksuffix='%' if percent else '',rangemode='tozero'),hovermode='x unified')
            fig.update_layout(font_family="Noto Sans Thai"); st.plotly_chart(fig,use_container_width=True)
        with st.container(border=True):
            st.subheader(tr('Guild Overview'))
            cards=[('Active Members',str(len(active)),'Guild members'),('Competitions',str(len(confirmed)),'Completed matches'),('Win Rate',f'{wins/len(scored):.0%}' if scored else tr('N/A'),f'{wins}W / {losses}L / {len(scored)-wins-losses}D'),('Attendance Rate',f'{present/len(attendance):.1%}' if attendance else tr('N/A'),'Confirmed attendance'),('Average Attendance',f'{present/len(attended):.0f} / {len(attendance)/len(attended):.0f}' if attended else tr('N/A'),'Players per match'),('Win Streak',str(streak),'Consecutive victories')]
            for i in (0,3):
                for c,(label,value,detail) in zip(st.columns(3),cards[i:i+3]):
                    with c:
                        with st.container(border=True):
                            st.caption(label); markup(f'<div style="font-size:30px;font-weight:650;line-height:1.3">{value}</div>'); st.caption(detail)
            st.caption(tr('Recent Form'))
            form=[]
            for e in scored[-10:]:
                a,b=e['score']; letter,color=('W','#16803c') if a>b else ('L','#dc2626') if a<b else ('D','#64748b')
                form.append(f'<div style="flex:1;background:{color};color:white;text-align:center;padding:7px;border-radius:5px;font-weight:600">{letter}</div>')
            if form: markup('<div style="display:flex;gap:7px">'+''.join(form)+'</div>')
            else: st.caption(tr('No confirmed matches'))
        with st.container(border=True):
            st.subheader(tr('Next Competition'))
            upcoming=sorted([e for e in E if not e.get('confirmed') and e['date']>=today.isoformat()],key=lambda e:(e['date'],e.get('time','')))
            if upcoming:
                e=upcoming[0]; st.caption(f"{e.get('type','Guild League')} · {display_date(e['date'])} · {e.get('time','')}")
                def shield(letter,color): return f'<svg width="64" height="72" viewBox="0 0 80 90"><path d="M8 5 H72 V49 Q72 69 40 85 Q8 69 8 49 Z" fill="#20252e" stroke="{color}" stroke-width="3"/><text x="40" y="56" font-size="43" font-weight="bold" fill="{color}" text-anchor="middle">{escape(letter)}</text></svg>'
                markup(f'<div style="display:flex;align-items:center;text-align:center;justify-content:space-around;padding:16px"><div>{shield("T","#C3AB7C")}<br><b>Thuglife</b></div><b style="font-size:24px">VS</b><div>{shield(e["opponent"][:1].upper(),"#94a3b8")}<br><b>{escape(e["opponent"])}</b></div></div>')
                parties=get('match_lineups',{}).get(str(e['id']),[]); counts={f:sum(slot['member'] is not None for p in parties if p['field']==f for slot in p['slots']) for f in ('Main','Secondary')}
                for label,n,cap in [('Main Field',counts['Main'],60),('Secondary Field',counts['Secondary'],90),('Total Lineup',sum(counts.values()),150)]:
                    markup(f'<div style="display:flex;justify-content:space-between"><span>{label}</span><b>{n} / {cap}</b></div><div style="height:7px;background:#8883;border-radius:8px;margin:7px 0 14px"><div style="height:7px;background:#C3AB7C;border-radius:8px;width:{min(n/cap,1)*100}%"></div></div>')
                st.button(tr('View Competition'),use_container_width=True,on_click=navigate,args=('Competitions','Calendar'))
            else: st.info(tr('No upcoming competition'))
        with st.container(border=True):
            c,d=st.columns([2,1]); c.subheader(tr('Performance Trend')); metric=d.selectbox('Metric',METRICS,key='dash_trend',label_visibility='collapsed'); line_chart(trend(metric),metric)
        with st.container(border=True):
            st.subheader(tr('Class Distribution')); counts={j:sum(m.get('job')==j for m in active) for j in JOBS}; maximum=max(1,*counts.values())
            for job,n in counts.items():
                markup(f'<div style="display:grid;grid-template-columns:125px 1fr 32px;align-items:center;gap:12px;margin:9px 0;font-size:14px"><span>{escape(job)}</span><div style="height:13px;background:#8882;border-radius:4px"><div style="background:{JOB_STYLE[job][1]};width:{n/maximum*100}%;height:13px;border-radius:4px"></div></div><span style="text-align:right">{n}</span></div>')
            st.divider(); st.write(f'Total Active Members: **{len(active)}**')
        # Role rankings share the dashboard's confirmed-match date and field filters.
        TH.update({'Role Top Performers':'ผู้เล่นโดดเด่นตามบทบาท', 'Role Player Ranking':'อันดับผู้เล่นตามบทบาท', 'Role ranking description':'วิเคราะห์จากสถิติการแข่งขันที่ยืนยันแล้วในช่วงวันที่และสนามที่เลือก', 'Role ranking empty':'ไม่มีข้อมูลเพียงพอสำหรับจัดอันดับบทบาท', 'Rank':'อันดับ', 'Character':'ตัวละคร', 'Class':'อาชีพ', 'Role':'บทบาท', 'Power / 20':'คะแนน / 20', 'Select role':'เลือกบทบาท', 'No player statistics':'ไม่มีสถิติผู้เล่น'})
        weight_config=get('power_weights',{})
        valid_roles=[]
        for role in roles:
            settings=weight_config.get(role,{k:{'weight':v*100,'lower':False} for k,v in DEFAULT_POWER_WEIGHTS.get(role,{}).items()})
            if settings and abs(sum(o.get('weight',0) for o in settings.values())-100)<1e-6 and all(k in METRICS and o.get('weight',0)>=0 for k,o in settings.items()):
                valid_roles.append(role)
        selected_field=None if field=='All Fields' else field
        ranked_by_role={r:[] for r in valid_roles}
        played_ids={r['member'] for r in rows}
        for m in M:
            if m['id'] not in played_ids: continue
            scores=role_scores(m['id'],selected_field,power)
            for r in valid_roles:
                if r in scores:
                    ranked_by_role[r].append((m,scores[r]))
        for ranking_rows in ranked_by_role.values():
            ranking_rows.sort(key=lambda item:(-item[1],item[0]['name'].casefold(),str(item[0]['id'])))
        with st.container(border=True):
            st.subheader(tr('Role Top Performers'))
            st.caption(tr('Role ranking description'))
            TH.update({'Rank 1':'อันดับ 1','No ranked player':'ยังไม่มีผู้เล่นที่ได้รับการจัดอันดับ'})
            for r in valid_roles:
                label=escape(str(role_label(r)))
                en=escape(str(role_meta.get(r,{}).get('en') or r))
                subtitle=f'<div style="opacity:.72;font-size:14px;margin-top:3px">{en}</div>' if label!=en else ''
                if ranked_by_role[r]:
                    m,score=ranked_by_role[r][0]
                    width=max(0,min(100,float(score)*5))
                    name=escape(str(m['name']))
                    job=escape(str(m.get('job','')))
                    detail=f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-top:12px"><span style="font-weight:650"><span style="color:#D4AF37">&#127942;</span> {name} <small style="opacity:.7;font-weight:400">{job}</small></span><span style="opacity:.8;font-size:14px">{escape(tr("Rank 1"))}</span></div><div style="height:8px;background:#8883;border-radius:8px;margin-top:10px;overflow:hidden"><div style="height:100%;width:{width:.2f}%;background:#C3AB7C;border-radius:8px"></div></div>'
                    value=f'{score:.1f} / 20'
                else:
                    value='— / 20'
                    detail=f'<div style="opacity:.7;margin-top:12px">{escape(tr("No ranked player"))}</div>'
                markup(f'<div style="border:1px solid #8885;border-radius:10px;padding:16px;margin:0 0 12px;background:#8881"><div style="display:flex;justify-content:space-between;align-items:center;gap:12px"><div style="min-width:0;overflow-wrap:anywhere"><div style="font-size:18px;font-weight:650">{label}</div>{subtitle}</div><div style="color:#D4AF37;font-size:18px;font-weight:650;white-space:nowrap">{value}</div></div>{detail}</div>')
            if not valid_roles: st.info(tr('Role ranking empty'))
        with st.container(border=True):
            c,d=st.columns([2,1]); c.subheader(tr('Role Player Ranking'))
            if valid_roles:
                selected_role=d.selectbox(tr('Select role'),valid_roles,format_func=role_label,key='dash_role_rank',label_visibility='collapsed')
                ranked=ranked_by_role[selected_role][:5]
                if ranked: st.dataframe([{tr('Rank'):i+1,tr('Character'):m['name'],tr('Class'):m.get('job',''),tr('Power / 20'):round(score,2)} for i,(m,score) in enumerate(ranked)],hide_index=True,use_container_width=True)
                else: st.info(tr('Role ranking empty'))
            else: st.info(tr('Role ranking empty'))
        with st.container(border=True):
            c,d=st.columns([2,1]); c.subheader(tr('Player Ranking')); metric=d.selectbox(tr('Ranking metric'),METRICS,format_func=tr,key='dash_rank',label_visibility='collapsed')
            ranking=[{'Character':m['name'],'Class':m.get('job'),metric:totals([r for r in rows if r['member']==m['id']]).get(metric)} for m in M]; ranking=sorted([r for r in ranking if r[metric] is not None],key=lambda r:r[metric],reverse=metric!='Deaths')[:5]
            if ranking: st.dataframe([{tr('Rank'):i+1,**{tr(k):v for k,v in r.items()}} for i,r in enumerate(ranking)],hide_index=True,use_container_width=True)
            else: st.caption(tr('No player statistics'))
            st.button(tr('Compare Players'),use_container_width=True,on_click=navigate,args=('Player Comparison','Player Comparison'))
        with st.container(border=True):
            st.subheader(tr('Recent Competitions'))
            for e in reversed(scored[-5:]):
                a,b=e['score']; result,color=('VICTORY','#16a34a') if a>b else ('DEFEAT','#dc2626') if a<b else ('DRAW','#64748b')
                c,d,f=st.columns([5,3,1]); c.caption(f"{display_date(e['date'])} · {e.get('type','Guild League')}"); c.markdown(f'**Thuglife vs {escape(e["opponent"])}**')
                with d: markup(f'<div style="text-align:center;font-size:21px;font-weight:650">{a:g}% : {b:g}%</div><div style="text-align:center;color:{color};font-size:12px;font-weight:600">{result}</div>')
                f.button('›',key=f'dash_match_{e["id"]}',on_click=navigate,args=('Competitions','Calendar',e['id'])); st.divider()
            st.button(tr('View All Competitions'),use_container_width=True,on_click=navigate,args=('Competitions','Calendar'))
        with st.container(border=True):
            st.subheader(tr('Attendance Overview')); segments=[]
            for c,(status,label,color) in zip(st.columns(3),[('Present','Present','#16a34a'),('On Leave','Leave','#eab308'),('Absent','Absent','#dc2626')]):
                n=sum(r['status']==status for r in attendance); c.caption(label)
                with c: markup(f'<div style="font-size:30px;font-weight:650;color:{color}">{n:,}</div>')
                if attendance: segments.append(f'<div style="width:{n/len(attendance)*100}%;background:{color}"></div>')
            if segments: markup('<div style="display:flex;height:14px;border-radius:8px;overflow:hidden;margin:12px 0">'+''.join(segments)+'</div>')
            st.caption(tr('Attendance Trend')); line_chart({match_label(e):100*sum(r['status']=='Present' for r in e['attendance'])/len(e['attendance']) for e in attended},'Attendance','#16a34a',True)
    else:
        avg=st.radio(tr('Statistics'),['Total Statistics','Average per Match'],format_func=tr,horizontal=True)=='Average per Match'
        if len(M)<2: st.info(tr('At least two players required')); st.stop()
        chosen=[]; values=[]
        for i,c in enumerate(st.columns(2)):
            with c:
                mid=st.selectbox(tr(f'Player {chr(65+i)}'),list(names),index=i,format_func=lambda x:names[x]); m=next(m for m in M if m['id']==mid); chosen.append(mid); rs=[r for r in rows if r['member']==mid]; values.append(totals(rs,avg))
                with st.container(border=True):
                    st.subheader(m['name']); st.caption(m.get('job',''))
                    st.caption(tr('Preferred Role'))
                    st.write(', '.join(role_label(r) for r in member_roles(m)) or tr('Not specified'))
                    st.caption(tr('Assigned Role'))
                    history=assigned_history(mid,start,end,None if field=='All Fields' else field,ids)
                    st.write(history[0][tr('Assigned Role')] if history else tr('No assigned role recorded'))
                    if history:
                        st.caption(display_date(history[0][tr('Date')])+' · '+history[0][tr('Opponent')])
                        with st.expander(tr('Assigned role history')):
                            st.dataframe(history,hide_index=True,use_container_width=True)
                    scores=role_scores(mid,None if field=='All Fields' else field,power)
                    st.caption(tr('Recommended Role'))
                    st.write(role_label(max(scores,key=scores.get)) if scores else tr('Insufficient data'))
                    st.metric(tr('Matches Played'),len({r['match'] for r in rs}))
                    v=max(scores.values()) if scores else None
                    st.metric(tr('Player Power'),f'{v:.1f} / 20' if v is not None else tr('N/A'))
        st.subheader(tr('Head-to-Head Statistics')); radar=[[],[]]
        comparison_bars([(m,values[0].get(m),values[1].get(m)) for m in METRICS],names[chosen[0]],names[chosen[1]],avg)
        for metric in METRICS:
            a,b=[v.get(metric) for v in values]
            if a is None or b is None: radar[0].append(None); radar[1].append(None); continue
            mx=max(a,b,1)
            for j,v in enumerate([a,b]): radar[j].append(100*(1-v/mx) if metric=='Deaths' else 100*v/mx)
        st.subheader(tr('Radar Comparison')); fig=go.Figure()
        for j,color in enumerate(['#f59e0b','#3b82f6']):
            raw=[values[j].get(m) for m in METRICS]
            fig.add_trace(go.Scatterpolar(r=radar[j]+radar[j][:1],theta=[tr(m) for m in METRICS+METRICS[:1]],customdata=raw+raw[:1],fill='toself',name=names[chosen[j]],line=dict(color=color,width=2),fillcolor=['rgba(245,158,11,0.16)','rgba(59,130,246,0.16)'][j],hovertemplate='%{theta}: %{customdata:,.1f}<br>'+tr('Score')+': %{r:.1f}<extra>%{fullData.name}</extra>'))
        fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(color='#e2e8f0'),polar=dict(bgcolor='rgba(0,0,0,0)',gridshape='linear',radialaxis=dict(range=[0,100],tickvals=[20,40,60,80,100],gridcolor='#475569',linecolor='#475569',tickfont=dict(color='#94a3b8',size=10)),angularaxis=dict(gridcolor='#475569',linecolor='#475569',tickfont=dict(color='#e2e8f0',size=12),rotation=90,direction='clockwise')),height=550,margin=dict(l=90,r=90,t=45,b=75),legend=dict(orientation='h',x=0.5,xanchor='center',y=-0.12,yanchor='top')); fig.update_layout(font_family="Noto Sans Thai"); st.plotly_chart(fig,use_container_width=True)
        st.subheader(tr('Performance Trend')); metric=st.selectbox(tr('Metric'),METRICS,format_func=tr,key='player_trend'); st.line_chart(pd.DataFrame({f'{names[mid]} ({chr(65+i)})':trend(metric,mid) for i,mid in enumerate(chosen)}))
        st.subheader(tr('Attendance Comparison')); data={}
        for i,mid in enumerate(chosen):
            rr=[r for r in attendance if r['member']==mid]; n=sum(r['status']=='Present' for r in rr); data[f'{names[mid]} ({chr(65+i)})']=[len(rr),n,sum(r['status']=='On Leave' for r in rr),sum(r['status']=='Absent' for r in rr),f'{n/len(rr):.1%}' if rr else tr('N/A')]
        st.table(pd.DataFrame(data,index=[tr(k) for k in ['Scheduled Matches','Present','Leave','Absent','Attendance Rate']]))
elif page == 'Members':
    start,end=analysis_period('admin_members')
    scorer=statistical_power(E,get('player_statistics',[]),end,get('power_weights',{}),start,end)
    table=[]
    for m in M:
        scores=role_scores(m['id'],scorer=scorer)
        history=assigned_history(m['id'],start,end)
        table.append({tr('id'):m['id'],tr('Job'):m.get('job',''),tr('Character name'):m['name'],tr('Preferred Role'):', '.join(role_label(r) for r in member_roles(m)) or tr('Not specified'),tr('Latest assigned role'):history[0][tr('Assigned Role')] if history else '—',tr('Recommended Role'):role_label(max(scores,key=scores.get)) if scores else tr('Insufficient data'),tr('Player Power'):round(max(scores.values()),1) if scores else None,tr('Status'):tr(m['status']),tr('Joined date'):display_date(m.get('joined_date',''))})
    st.dataframe(table,hide_index=True)
    if admin:
        if st.button(tr('Add member') if not st.session_state.get('show_add_member') else tr('Cancel'), key='toggle_add_member'):
            st.session_state['show_add_member'] = not st.session_state.get('show_add_member', False)
        if st.session_state.get('show_add_member', False):
            with st.form('add'):
                n = st.text_input(tr('Character name'), key='new_member_name')
                rr = st.multiselect(tr('Preferred Role'), roles, default=[], format_func=role_label, key='new_member_roles', placeholder=tr('Select roles'))
                job = st.selectbox(tr('Job'), ['Unknown job']+JOBS, format_func=tr)
                go = st.form_submit_button(tr('Add member'))
            if go:
                n = n.strip()
                if not n:
                    st.error(tr('Character name is required'))
                elif any(m['name'].casefold() == n.casefold() for m in M):
                    st.error(tr('Character name already exists'))
                else:
                    M.append(dict(id=max(names, default=0)+1, name=n, role=(rr or ['Flexible'])[0], roles=rr, job=job, status='Active', power=None, pin=None, joined_date=str(datetime.now(timezone(timedelta(hours=7))).date())))
                    put('members', M)
                    st.session_state['show_add_member'] = False
                    st.rerun()
        mid = st.selectbox(tr('Manage member'), list(names), format_func=lambda mid: names[mid], key='manage_member_id')
        m = next((x for x in M if x['id']==mid),None)
        if m is None:
            st.info('ยังไม่มีสมาชิก กรุณาเพิ่มสมาชิกก่อน' if st.session_state.get('language', 'ไทย') in ('th', 'ไทย') else 'No members yet. Please add a member first.')
            st.stop()
        behavior_summary(m['id'])
        role_analysis(m['id'],start,end)
        job_options=['Unknown job']+JOBS
        if m.get('job','Unknown job') not in job_options: job_options.append(m['job'])
        selected_job=st.selectbox(tr('Job'),job_options,index=job_options.index(m.get('job','Unknown job')),format_func=tr,key=f'job_{m["id"]}')
        if st.button(tr('Update job')):
            m['job']=selected_job; put('members',M); st.rerun()
        with st.form(f'edit_member_roles_{m["id"]}'):
            selected_roles=st.multiselect(tr('Preferred Role'),roles,default=[r for r in member_roles(m) if r in roles],format_func=role_label,key=f'roles_{m["id"]}',placeholder=tr('Select roles'))
            save_roles=st.form_submit_button(tr('Save roles'))
        if save_roles:
            try:
                save_preferred(m['id'],selected_roles)
            except Exception:
                st.error(tr('Role save failed'))
            else:
                st.session_state['member_roles_saved']=m['id']
                st.rerun()
        if st.session_state.pop('member_roles_saved',None)==m['id']:
            st.success(tr('Saved'))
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
    import calendar
    today=datetime.now(timezone(timedelta(hours=7))).date()
    current_month=st.session_state.get('calendar_month',today.replace(day=1))
    a,b,c=st.columns([1,5,1])
    if a.button('‹',key='prev_month'):
        st.session_state.calendar_month=(current_month-timedelta(days=1)).replace(day=1); st.rerun()
    b.markdown(f"### {current_month:%B %Y}")
    if c.button('›',key='next_month'):
        st.session_state.calendar_month=(current_month+timedelta(days=32)).replace(day=1); st.rerun()
    st.markdown("""<style>
    .st-key-calendar_grid [data-testid="stHorizontalBlock"] {flex-wrap:nowrap !important; gap:4px !important;}
    .st-key-calendar_grid [data-testid="stColumn"] {min-width:0 !important; width:0 !important; flex:1 1 0 !important;}
    .st-key-calendar_grid [data-testid="stButton"] button {padding:4px 0 !important; height:54px; min-height:54px; width:100%; border-radius:8px;}
    .st-key-calendar_grid [data-testid="stButton"] button p {font-size:14px; line-height:1.2; text-align:center;}
    .st-key-calendar_grid [data-testid="stButton"] button[kind="primary"] {background:#c3ab7c22; border:1px solid #c3ab7c; color:inherit;}
    @media(max-width:600px) {.st-key-calendar_grid [data-testid="stButton"] button p {font-size:12px;} }
    .calendar-score {display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 0;font-size:18px;font-weight:600;}
    .calendar-score span:first-child {overflow-wrap:anywhere;min-width:0;}
    .calendar-score span:last-child {white-space:nowrap;font-variant-numeric:tabular-nums;}
    </style>""",unsafe_allow_html=True)
    def calendar_status(e,day):
        score=e.get('score'); locked=e.get('confirmed',False)
        return ('Victory' if score[0]>score[1] else 'Defeat' if score[0]<score[1] else 'Draw') if locked and score else 'Draft Results' if score and admin else 'Upcoming' if day>=today else 'Pending Results'
    def open_calendar_match(e):
        st.session_state.calendar_match=e['id']; st.session_state.calendar_open='Match Comparison' if e.get('confirmed') else 'Match Results'; st.rerun()
    selected=st.session_state.get('calendar_selected_day',today)
    if selected.month!=current_month.month or selected.year!=current_month.year: selected=current_month
    dots={'Victory':'🟢','Defeat':'🔴','Draw':'⚪','Upcoming':'🔵','Pending Results':'🟡','Draft Results':'🟡'}
    colors={'Victory':'#22c55e','Defeat':'#ef4444','Draw':'#9ca3af','Upcoming':'#60a5fa','Pending Results':'#eab308','Draft Results':'#eab308'}
    with st.container(key='calendar_grid'):
        for col,weekday in zip(st.columns(7),['Sun','Mon','Tue','Wed','Thu','Fri','Sat']):
            col.markdown(f'<div style="text-align:center;font-size:12px;color:#9ca3af">{weekday}</div>',unsafe_allow_html=True)
        for week in calendar.Calendar(6).monthdatescalendar(current_month.year,current_month.month):
            for col,day in zip(st.columns(7),week):
                matches=[e for e in E if e['date']==day.isoformat()] if day.month==current_month.month else []
                marks=list(dict.fromkeys(dots[calendar_status(e,day)] for e in matches))
                label=str(day.day)+('  \n'+''.join(marks[:3]) if marks else '')
                if col.button(label,key=f'calendar_day_{day.isoformat()}',disabled=day.month!=current_month.month,type='primary' if day==selected else 'secondary',use_container_width=True):
                    st.session_state.calendar_selected_day=day; st.rerun()
    st.caption('🟢 Victory · 🔴 Defeat · ⚪ Draw · 🔵 Upcoming · 🟡 Pending')
    st.divider()
    st.markdown(f'### {selected:%A, %d %B %Y}')
    matches=sorted((e for e in E if e['date']==selected.isoformat()),key=lambda e:e.get('time',''))
    if not matches: st.caption(tr('No scheduled competitions'))
    for e in matches:
        status=calendar_status(e,selected); score=e.get('score'); locked=e.get('confirmed',False)
        with st.container(border=True):
            st.markdown(f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px"><span style="color:#9ca3af">Guild League · {html.escape(e.get("time", "")[:5])}</span><strong style="color:{colors[status]}">{status.upper()}</strong></div>',unsafe_allow_html=True)
            for i,guild in enumerate(['Thuglife',e['opponent']]):
                value=f'{score[i]:.2f}%' if locked and score else '—'
                color='#22c55e' if locked and score and score[i]>score[1-i] else 'inherit'
                st.markdown(f'<div class="calendar-score"><span>{html.escape(str(guild))}</span><span style="color:{color}">{value}</span></div>',unsafe_allow_html=True)
                if i==0: st.markdown('<div style="border-top:1px solid #64748b44"></div>',unsafe_allow_html=True)
            if locked: st.caption('🔒 Confirmed Results · Read-only')
            if st.button('View Match History' if locked else 'Record Match Results' if admin else 'View Competition',key=f'calendar_match_{e["id"]}',use_container_width=True): open_calendar_match(e)
    if admin:
        with st.expander('Create Match'):
            d=st.date_input('Date',key='cal_date'); t=st.time_input('Time',time(20),key='cal_time'); o=guild_name_input(E,'calendar')
            if st.button(tr('Create Match'),key='cal_create') and o:
                E.append(dict(id=max([e['id'] for e in E],default=0)+1,date=str(d),time=str(t),opponent=o)); put('events',E); st.rerun()
elif page == 'Match Comparison':
    import pandas as pd
    import plotly.graph_objects as go
    from html import escape
    e=choose_event()
    if e:
        guild=e['opponent']
        st.caption(tr('Confirmed result' if e.get('confirmed') else 'Pending confirmation'))
        if 'score' in e:
            for col,label,value in zip(st.columns(2),['Thuglife',guild],e['score']):
                col.metric(label,f'{value:.2f}%')
        field=st.radio(tr('Battlefield'),['All','Main','Secondary'],format_func=tr,horizontal=True,key='cmp_field')
        metrics=st.multiselect(tr('Performance Metrics'),METRICS,format_func=tr,default=METRICS,key='cmp_metrics')
        fields=e.get('field_stats',{})
        recorded=e.get('stats',[]) if field=='All' else fields.get(field,[])
        if field=='All' and not recorded and all(fields.get(f) for f in ('Main','Secondary')):
            recorded=[{'Metric':m,**{g:sum(next(r[g] for r in fields[f] if r['Metric']==m) for f in ('Main','Secondary')) for g in ('THUGLIFE','Opponent')}} for m in METRICS]
        lookup={r['Metric']:r for r in recorded}
        own=[r for r in get('player_statistics',[]) if r['match']==e['id'] and (field=='All' or r['battlefield']==field)]
        values=[]
        for m in metrics:
            row=lookup.get(m,{})
            x=row.get('THUGLIFE'); y=row.get('Opponent')
            if x is None and own: x=sum(r['values'].get(m,0) for r in own)
            values.append((m,x,y))
        st.subheader(tr('Head-to-Head Statistics'))
        comparison_bars(values,'Thuglife',guild)
        comparable=[(m,x,y) for m,x,y in values if x is not None and y is not None]
        if len(comparable)<len(values): st.info(tr('N/A: guild statistics not recorded for this field. Enter field totals in Match Results.'))
        if len(comparable)>=3:
            st.subheader(tr('Guild Performance Radar'))
            labels=[tr(m) for m,x,y in comparable]; scores=[[],[]]
            for m,x,y in comparable:
                pair=[50,50] if x+y==0 else [100*x/(x+y),100*y/(x+y)]
                if m=='Deaths': pair=pair[::-1]
                for j in range(2): scores[j].append(pair[j])
            fig=go.Figure()
            for j,(name,color) in enumerate(zip(['Thuglife',guild],['#C3AB7C','#60a5fa'])):
                raw=[r[j+1] for r in comparable]
                fig.add_trace(go.Scatterpolar(r=scores[j]+scores[j][:1],theta=labels+labels[:1],customdata=raw+raw[:1],fill='toself',name=name,line=dict(color=color,width=2),fillcolor='rgba(245,158,11,0.16)' if j==0 else 'rgba(59,130,246,0.16)',hovertemplate='%{theta}: %{customdata:,.0f}<br>'+tr('Share')+': %{r:.1f}%<extra>%{fullData.name}</extra>'))
            fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(color='#e2e8f0'),polar=dict(bgcolor='rgba(0,0,0,0)',gridshape='linear',radialaxis=dict(range=[0,100],tickvals=[20,40,60,80,100],gridcolor='#475569',linecolor='#475569',tickfont=dict(color='#94a3b8',size=10)),angularaxis=dict(gridcolor='#475569',linecolor='#475569',tickfont=dict(color='#e2e8f0',size=12),rotation=90,direction='clockwise')),height=550,margin=dict(l=90,r=90,t=45,b=75),legend=dict(orientation='h',x=0.5,xanchor='center',y=-0.12,yanchor='top'))
            fig.update_layout(font_family="Noto Sans Thai"); st.plotly_chart(fig,use_container_width=True)
            st.caption(tr('Relative share of both guilds in this match; Deaths reversed; equal zero values = 50.'))
        st.subheader(tr('Player Comparison'))
        def aggregate_players(records, enemy=False):
            result={}
            for r in records:
                if r['match']!=e['id'] or (field!='All' and r['battlefield']!=field): continue
                label=r['name'] if enemy else names.get(r['member'],str(r['member']))
                key=label.casefold() if enemy else r['member']
                item=result.setdefault(key,{'name':label,'values':{}})
                for m,v in r['values'].items():
                    if v is not None: item['values'][m]=item['values'].get(m,0)+v
            return result
        left_players=aggregate_players(get('player_statistics',[]))
        right_players=aggregate_players(get('opponent_player_statistics',[]),True)
        if not right_players: st.info(tr('No player statistics for this guild in this field.')+' '+guild)
        for idx,default in enumerate(['Kill']):
            st.subheader(tr('Top Comparison'))
            prefix=f'pc_{e["id"]}_{field}_{idx}'
            criterion=st.selectbox(tr('Ranking metric'),METRICS,format_func=tr,index=METRICS.index(default),key=prefix+'_metric')
            selected=[]
            for col,team,players,side in zip(st.columns(2),['Thuglife',guild],[left_players,right_players],['a','b']):
                col.markdown('**'+escape(team)+'**')
                ranked=sorted(players,key=lambda k:(players[k]['values'].get(criterion) is None, (1 if criterion=='Deaths' else -1)*players[k]['values'].get(criterion,0),players[k]['name']))
                if ranked:
                    chosen=col.selectbox(tr('Character'),ranked,format_func=lambda k,p=players:p[k]['name'],key=prefix+'_'+criterion+'_'+side)
                    selected.append(players[chosen]['values'])
                else:
                    col.caption(tr('N/A')); selected.append({})
            comparison_bars([(m,selected[0].get(m),selected[1].get(m)) for m in metrics],'Thuglife',guild)
        if values:
            detail=pd.DataFrame(values,columns=['Metric','THUGLIFE',guild])
            st.download_button(tr('Export CSV'),detail.to_csv(index=False).encode('utf-8-sig'),file_name=f'match_{e["id"]}_{field}.csv')
elif page == 'Match Results':
    e = choose_event()
    if e:
        import pandas as pd
        import io
        eid=e['id']
        own=get('player_statistics',[])
        enemy=get('opponent_player_statistics',[])
        def sync_totals():
            fields={}
            for f in ('Main','Secondary'):
                sides=[[r for r in get(k,[]) if r['match']==eid and r['battlefield']==f] for k in ('player_statistics','opponent_player_statistics')]
                if all(sides):
                    fields[f]=[{'Metric':m,'THUGLIFE':sum(r['values'][m] for r in sides[0]),'Opponent':sum(r['values'][m] for r in sides[1])} for m in METRICS]
            e['field_stats']=fields
            e['stats']=[{'Metric':m,**{k:sum(r[k] for rows in fields.values() for r in rows if r['Metric']==m) for k in ('THUGLIFE','Opponent')}} for m in METRICS] if len(fields)==2 else []
            put('events',E)
        if admin and not e.get('confirmed'):
            st.subheader(tr('Match score'))
            with st.form(f'score_{eid}'):
                c,d=st.columns(2)
                a=c.number_input('Thuglife %',0.,100.,float(e.get('score',[100,100])[0]))
                b=d.number_input(e['opponent']+' %',0.,100.,float(e.get('score',[100,100])[1]))
                if st.form_submit_button(tr('Save score')):
                    e['score']=[a,b]; put('events',E); st.rerun()
            st.subheader(tr('Import player statistics'))
            side=st.radio(tr('Guild'),['Thuglife',e['opponent']],horizontal=True,key=f'import_side_{eid}')
            field=st.radio('Battlefield',['Main','Secondary'],horizontal=True,key=f'import_field_{eid}')
            is_own=side=='Thuglife'
            key='player_statistics' if is_own else 'opponent_player_statistics'
            tag=f'{eid}_{is_own}_{field}'
            method=st.radio(tr('Input method'),['Upload Excel / CSV / TXT','Paste data','Manual entry'],horizontal=True,key='method_'+tag)
            lookup={}
            for mid,n in names.items(): lookup.setdefault(n.strip().casefold(),[]).append(mid)
            def save_rows(rows):
                identity=lambda r:r['member'] if is_own else r['name'].strip().casefold()
                ids={identity(r) for r in rows}
                old=[r for r in get(key,[]) if not (r['match']==eid and r['battlefield']==field and identity(r) in ids)]
                put(key,old+rows); sync_totals()
            def make_row(n,values):
                row=dict(match=eid,battlefield=field,values=values)
                if is_own:
                    matches=lookup.get(n.strip().casefold(),[])
                    if len(matches)!=1: raise ValueError('Unknown or ambiguous guild member: '+n)
                    row['member']=matches[0]
                else: row['name']=n.strip()
                return row
            if method=='Manual entry':
                n=st.selectbox('Character',list(names.values()),key='manual_name_'+tag) if is_own and names else st.text_input('Character name',key='manual_name_'+tag)
                previous=next((r['values'] for r in get(key,[]) if r['match']==eid and r['battlefield']==field and (names.get(r.get('member'),'') if is_own else r.get('name','')).casefold()==n.casefold()),{}) if n else {}
                with st.form('manual_'+tag+str(n)):
                    vals={m:st.number_input(m,min_value=0,value=int(previous.get(m,0))) for m in METRICS}
                    if st.form_submit_button(tr('Save player')):
                        try:
                            if not n.strip(): raise ValueError('Enter character name')
                            save_rows([make_row(n,vals)]); st.rerun()
                        except ValueError as ex: st.error(str(ex))
            else:
                df=None
                try:
                    if method.startswith('Upload'):
                        f=st.file_uploader(tr('Select file'),type=['xlsx','csv','txt','tsv'],key='upload_'+tag)
                        if f:
                            df=pd.read_excel(f,dtype=str) if f.name.lower().endswith('.xlsx') else pd.read_csv(f,sep=None,engine='python',dtype=str,encoding='utf-8-sig')
                    else:
                        raw=st.text_area(tr('Paste data including column headers'),height=180,key='paste_'+tag)
                        if raw.strip(): df=pd.read_csv(io.StringIO(raw),sep=None,engine='python',dtype=str)
                    if df is not None:
                        df.columns=[str(c).strip() for c in df.columns]
                        if 'Guild' in df: df=df[df['Guild'].fillna('').str.strip().str.casefold()==side.strip().casefold()]
                        namecol=next((c for c in ('Player','Character','Character Name','Name') if c in df),None)
                        if not namecol or any(m not in df for m in METRICS): raise ValueError('Required columns: Player and '+', '.join(METRICS))
                        if df.empty: raise ValueError('No rows for selected guild')
                        rows=[]; seen=set()
                        for _,r in df.iterrows():
                            n=str(r[namecol]).strip()
                            if not n or pd.isna(r[namecol]) or n.casefold() in seen: raise ValueError('Missing or duplicate player: '+n)
                            seen.add(n.casefold()); vals={}
                            for m in METRICS:
                                v=str(r[m]).strip().replace(',','')
                                if not v.isdigit(): raise ValueError(f'Invalid {m}: {n}')
                                vals[m]=int(v)
                            rows.append(make_row(n,vals))
                        st.caption(f'{len(rows)} players ready to import. Existing matching players will be updated; other players retained.')
                        st.dataframe(df,use_container_width=True)
                        if st.button(tr('Import statistics'),key='commit_'+tag):
                            save_rows(rows); st.success(tr('Imported successfully')); st.rerun()
                except Exception as ex: st.error(str(ex))
        st.subheader(tr('Import summary'))
        counts=[]
        for f in ('Main','Secondary'):
            counts.append({'Battlefield':f,'Thuglife':sum(r['match']==eid and r['battlefield']==f for r in own),e['opponent']:sum(r['match']==eid and r['battlefield']==f for r in enemy)})
        st.dataframe(counts,use_container_width=True)
        if e.get('stats'):
            with st.expander('Calculated guild totals'):
                st.dataframe(e['stats'],use_container_width=True)
        if admin and not e.get('confirmed'):
            complete=st.checkbox('Verify all player statistics are complete',key=f'complete_{eid}')
            if st.button(tr('Confirm & Lock'),disabled=not complete,key=f'confirm_match_{eid}'):
                if 'score' not in e or not all(r['Thuglife'] and r[e['opponent']] for r in counts): st.error('Save score and import all four datasets first')
                elif pairing_issues(get('match_lineups',{}).get(str(eid),[]),pairing_groups(),{m['id'] for m in M if m['status']=='Active'}-{l['member'] for l in L if l['start']<=e['date']<=l['end']},restricted_members()): st.error(tr('Pairing conflict'))
                else:
                    sync_totals()
                    e['attendance']=build_attendance(e,M,L,own,get('membership_history',[]))
                    e['confirmed']=True; e['confirmed_at']=datetime.now(timezone.utc).isoformat(); put('events',E); st.rerun()
        elif e.get('confirmed'): st.info('Confirmed — locked')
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
    saved = get('match_lineups', {})
    history = sorted([e for e in E if saved.get(str(e['id']))], key=lambda e: (e['date'], e.get('time','')), reverse=True)
    if not history:
        st.info(tr('No saved lineup'))
    else:
        e = st.selectbox(tr('Match'), history, index=None, format_func=match_label, placeholder=tr('Match'), key='history_match_select')
        if e is not None:
            field = st.radio(tr('Battlefield'), ['All','Main','Secondary'], format_func=tr, horizontal=True, key='history_field_select')
            visible = [p for p in saved[str(e['id'])] if field=='All' or p['field']==field]
            slots = [s for p in visible for s in p['slots']]
            for col,label,value in zip(st.columns(4),['Parties','Assigned players','Locked players','Vacant slots'],[len(visible),sum(s['member'] is not None for s in slots),sum(s['lock'] for s in slots),sum(s['member'] is None for s in slots)]):
                col.metric(tr(label),value)
            history_score=weekly_party_power(E,get('player_statistics',[]),date.fromisoformat(e['date']),get('power_weights',{}),saved)
            for battlefield in ['Main','Secondary']:
                if field!='All' and field!=battlefield: continue
                st.header(tr(battlefield))
                field_parties=[p for p in visible if p['field']==battlefield]
                for raid in dict.fromkeys(p['raid'] for p in field_parties):
                    st.subheader(raid)
                    group=[p for p in field_parties if p['raid']==raid]
                    for i in range(0,len(group),3):
                        for col,p in zip(st.columns(3),group[i:i+3]):
                            with col:
                                with st.expander(p['name'], expanded=True):
                                    scores=[history_score(slot['member'],slot.get('roles',[slot['role']]),battlefield) for slot in p['slots']]
                                    known=[v for v in scores if v is not None]
                                    st.caption(tr('Party Power (7D)')+': '+(f'{sum(known):.1f} / 100' if known else 'N/A')+f' ({len(known)}/5)')
                                    class_rows(p['slots'],M)
elif page == 'Guild League Management':
    if admin:
        with st.expander(tr('Create match'), expanded=not E):
            with st.form('league_create'):
                d=st.date_input(tr('Date'))
                t=st.time_input(tr('Time'),time(20))
                o=guild_name_input(E, 'league')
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
    def pair_errors(parties): return pairing_issues(parties,pairing_groups(),eligible_ids,restricted_members())
    def save_lineup(parties):
        if pair_errors(parties): st.error(tr('Pairing conflict')); st.stop()
        if main_violations(parties):
            st.error('Main Field restriction: remove restricted members first.'); st.stop()
        if lineup_key is None: put('parties',parties)
        else:
            lineups = get('match_lineups',{})
            lineups[lineup_key] = parties
            put('match_lineups',lineups)
    P = get('match_lineups',{}).get(lineup_key,[]) if lineup_key else get('parties',[])
    if admin:
        import os
        import urllib.request
        import urllib.error
        from urllib.parse import urlsplit
        with st.expander('Discord Lineup Publication'):
            def snapshot(parties):
                result={}
                for party in parties:
                    for slot in party['slots']:
                        mid=slot.get('member')
                        if mid is None: continue
                        result[str(mid)]={'name':names.get(mid,str(mid)), 'field':party['field'], 'raid':party['raid'], 'party':party['name'], 'roles':sorted(slot.get('roles',[slot.get('role','Flexible')])), 'party_roles':sorted(party.get('party_roles',[]))}
                return result
            def location(row):
                if not row: return 'Unassigned'
                return ' / '.join(str(row[k]) for k in ('field','raid','party'))+' | '+', '.join(row['roles'])+' | Party role: '+', '.join(row['party_roles'])
            publications=get('discord_publications',{})
            previous=publications.get(lineup_key,{})
            before=previous.get('snapshot',{})
            after=snapshot(P)
            changed=[k for k in sorted(set(before)|set(after)) if before.get(k)!=after.get(k)]
            st.caption(f"Last published: {previous.get('at','Not published yet')} | Revision {previous.get('revision',0):02d}")
            st.write(f'{len(changed)} changed members')
            full=st.checkbox(tr('Republish full lineup'),key=f'discord_full_{eid}',value=not bool(previous))
            if changed and previous and not full:
                st.dataframe([{'Character':(after.get(k) or before[k])['name'],'Previous':location(before.get(k)),'New':location(after.get(k))} for k in changed],hide_index=True,use_container_width=True)
            webhook=os.environ.get('DISCORD_WEBHOOK_URL','')
            if not webhook:
                try: webhook=st.secrets.get('DISCORD_WEBHOOK_URL','')
                except Exception: pass
            u=urlsplit(webhook)
            valid=u.scheme=='https' and u.netloc=='discord.com' and bool(re.fullmatch(r'/api/webhooks/[0-9]+/[A-Za-z0-9_-]+',u.path)) and not u.query and not u.fragment
            if not valid: st.info('Configure DISCORD_WEBHOOK_URL in server secrets.')
            if pair_errors(P): st.error(tr('Pairing conflict'))
            if main_violations(P): st.error('Restricted members assigned to Main Field. Correct lineup before publishing.')
            if st.button('Publish Full Lineup to Discord' if full or not previous else f'Publish Changes to Discord ({len(changed)})',key=f'discord_send_{eid}',disabled=bool(pair_errors(P)) or bool(main_violations(P)) or not valid or not after and not before or not (changed or full)):
                fresh=get('match_lineups',{}).get(lineup_key,[])
                if pair_errors(fresh) or main_violations(fresh) or snapshot(fresh)!=after or not any(x['id']==eid and not x.get('confirmed') for x in get('events',[])):
                    st.error('Lineup changed or match locked. Reload before publishing.')
                elif get('discord_publications',{}).get(lineup_key,{})!=previous:
                    st.error('Publication changed. Reload before publishing.')
                else:
                    revision_no=previous.get('revision',0)+1
                    heading=f"{'FULL LINEUP' if full or not previous else 'LINEUP UPDATE'} | Thuglife vs {e['opponent']} | {e['date']} {e['time']} (GMT+7) | Revision {revision_no:02d}"
                    lines=[]
                    if full or not previous:
                        for field in ('Main','Secondary'):
                            lines.append(f'**{field.upper()} FIELD**')
                            for party in fresh:
                                if party['field']!=field: continue
                                lines.append(f"**{party['raid']} / {party['name']}**")
                                for slot in party['slots']:
                                    mid=slot.get('member'); row=after.get(str(mid))
                                    lines.append((row['name']+' | '+', '.join(row['roles'])) if row else 'Empty Slot')
                    else:
                        for k in changed:
                            lines.append(f"**{(after.get(k) or before[k])['name']}**\nBefore: {location(before.get(k))}\nAfter: {location(after.get(k))}")
                    chunks=[]; body=''
                    for line in lines:
                        for offset in range(0,len(line),1200):
                            part=line[offset:offset+1200]
                            if len(body)+len(part)>1400: chunks.append(body); body=''
                            body+=part+'\n'
                    if body: chunks.append(body)
                    sent=0
                    try:
                        for i,body in enumerate(chunks):
                            payload={'content':(heading[:350]+f' ({i+1}/{len(chunks)})\n'+body).strip(),'allowed_mentions':{'parse':[]}}
                            req=urllib.request.Request(webhook+'?wait=true',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','User-Agent':'ThuglifeAnalytics/1.0'},method='POST')
                            with urllib.request.urlopen(req,timeout=15) as response: response.read()
                            sent+=1
                            clock.sleep(.5)
                        publications=get('discord_publications',{})
                        publications[lineup_key]={'snapshot':after,'revision':revision_no,'at':datetime.now(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M')}
                        put('discord_publications',publications)
                        st.success(f'Published {sent} messages to Discord.')
                    except Exception:
                        st.error(f'Discord publication incomplete ({sent}/{len(chunks)} messages). Snapshot not updated; retry may duplicate sent messages.')
    if admin:
        sources=get('match_lineups',{})
        source_ids=[i for i in emap if i!=eid and sources.get(str(i))]
        if source_ids:
            with st.expander(tr('Copy lineup from another match')):
                src=st.selectbox(tr('Match'),source_ids,format_func=lambda i:match_label(emap[i]),key='copy_source')
                confirm=st.checkbox(tr('Replace current lineup'),key='copy_confirm') if P else True
                if st.button(tr('Copy lineup'),disabled=not confirm or any(p.get('party_lock') for p in P)):
                    copied=copy_lineup(sources[str(src)],active,L,e['date'])
                    for p in copied:
                        if p['field']=='Main':
                            for slot in p['slots']:
                                if slot['member'] in restricted_members(): slot.update(member=None,lock=False)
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
            restricted=restricted_members()
            for p in P:
                for slot in p['slots']:
                    if not p.get('party_lock') and not slot.get('lock'): slot['member']=None
            try:
                used=place_pairs(P,pairing_groups(),{m['id'] for m in eligible},restricted,{m['id']:m for m in eligible})
            except ValueError as exc:
                st.error(str(exc)); st.stop()
            for p,s in sorted([(p,s) for p in P for s in p['slots'] if not s['lock'] and not p.get('party_lock') and s['member'] is None], key=lambda pair: pair[1]['role'] == 'Flexible'):
                candidates = [m for m in eligible if m['id'] not in used and (p['field']!='Main' or m['id'] not in restricted)]
                candidates.sort(key=lambda m: suitability(m,[r for r in s.get('roles',[s['role']]) if r!='Flexible'],p['field']),reverse=True)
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
    weekly_score=stat_score
    for p in view:
        scores=[weekly_score(slot['member'],slot.get('roles',[slot['role']]),p['field']) for slot in p['slots'] if slot['member'] is not None]
        known=[v for v in scores if v is not None]
        p['weekly_power']=round(sum(known),1) if known else None
        p['power_coverage']=len(known)

        for slot in p['slots']:
            m=lookup.get(slot['member'],{}); job=m.get('job','Unknown job')
            icon,color=JOB_STYLE.get(job,('·','#94a3b8'))
            slot['power']=weekly_score(slot['member'],slot.get('roles',[slot['role']]),p['field'])
            slot['role_id']=slot['role']
            slot['role_color']=None
            slot.update(name=m.get('name',tr('Vacant'))+next((' 🔗 '+g['name'] for g in pairing_groups() if slot['member'] in g['members']),'')+(' · '+tr('On Leave') if slot['member'] in on_leave else ''),job=tr(job),icon=icon,color=color,eligible=slot['member'] is None or slot['member'] in eligible_ids,role=' · '.join(role_label(r) for r in slot.get('roles',[slot['role']])))
    assigned={s['member'] for p in P for s in p['slots']}
    pool=[dict(id=m['id'],name=m['name'],job=m.get('job',''),role=', '.join(role_label(r) for r in member_roles(m))) for m in active if m['id'] in eligible_ids and m['id'] not in assigned]
    if st.session_state.get('board_error'): st.error(st.session_state.pop('board_error'))
    action=None
    TH.update({'Party Role':'หน้าที่ปาร์ตี้','Edit slot':'แก้ไขตำแหน่ง','Save changes':'บันทึกการแก้ไข','Move / swap':'ย้าย / สลับ','Keep current player':'คงผู้เล่นเดิม','Select destination':'เลือกตำแหน่งปลายทาง','Add raid':'เพิ่มปาร์ตี้ใหญ่','Add party':'เพิ่มปาร์ตี้ย่อย','Changes saved':'บันทึกสำเร็จ'})
    def request(op, **data):
        return dict(op=op,revision=revision,nonce=secrets.token_hex(16),**data)
    st.session_state.pop('board_saved',False)
    TH.update({'Select / move':'เลือก / ย้าย','Cancel selection':'ยกเลิกการเลือก','Selected source':'ต้นทางที่เลือก','Save slot':'บันทึกตำแหน่ง','Remove player':'นำผู้เล่นออก','No role / Flexible':'ไม่กำหนดหน้าที่','Choose unassigned player':'เลือกสมาชิกที่ยังไม่มีทีม'})
    selection_key=f'board_selection_{eid}_{revision}'
    source=st.session_state.get(selection_key)
    action=_party_board(parties=view,raids=raids,pool=pool,admin=admin,revision=revision,
        role_options=[dict(id=r,label=role_label(r)) for r in roles],
        leave_names=[names.get(i,str(i)) for i in on_leave],
        labels=dict(power='พลังปาร์ตี้ (7 วัน)' if st.session_state.get('language')=='ไทย' else 'Party Power (7D)',pool=tr('Unassigned players'),search=tr('Search players'),leave=tr('On Leave'),Main=tr('Main'),Secondary=tr('Secondary'),raid=tr('Add raid'),party=tr('Add party'),rename=tr('Rename'),rename_save='บันทึก' if st.session_state.get('language')=='ไทย' else 'Save',edit=tr('Edit slot'),save=tr('Save changes'),assign=tr('Assign player'),vacant=tr('Vacant'),lock=tr('Lock party'),unlock=tr('Unlock party'),partyrole=tr('Party Role')),
        generation=st.session_state.get(f'board_generation_{eid}',0), key=f"compact_board_v8_{eid}",default=None)
    if admin and isinstance(action,dict) and action.get('nonce')!=st.session_state.get(f'board_nonce_{eid}'):
        st.session_state[f'board_nonce_{eid}']=action.get('nonce')
        generation_key=f'board_generation_{eid}'
        st.session_state[generation_key]=st.session_state.get(generation_key,0)+1
        print('[THUGLIFE] received:', action.get('op'), action.get('nonce'), flush=True)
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
            before_violations=main_violations(current)
            groups=pairing_groups(); restricted=restricted_members()
            before_pairs=pairing_issues(current,groups,eligible,restricted)
            paired_action(current,current_raids,action,eligible,roles,groups,restricted)
            if pairing_issues(current,groups,eligible,restricted)-before_pairs: raise ValueError(tr('Pairing conflict'))
            if main_violations(current)-before_violations: raise ValueError("Main Field restricted")
            fresh[lineup_key]=current; all_raids[lineup_key]=current_raids
            db.executemany('INSERT OR REPLACE INTO state VALUES (?,?)', [('match_lineups',json.dumps(fresh,ensure_ascii=False)),('board_raids',json.dumps(all_raids,ensure_ascii=False))]); db.commit()
        except (ValueError,KeyError,IndexError,TypeError,psycopg.Error) as exc:
            db.rollback(); print('[THUGLIFE] rejected:', repr(exc), flush=True); st.session_state['board_error']=tr('Swap blocked')+' ('+str(exc)+')'; st.rerun()
        else:
            print('[THUGLIFE] committed:', action.get('op'), flush=True)
            st.session_state.pop(selection_key,None)
            st.session_state['board_saved']=True
            for k in list(st.session_state):
                if k.startswith(f'ui_137_{lineup_key}_'): del st.session_state[k]
            st.rerun()
elif page == 'My Profile' and member:
    st.subheader(member['name'])
    with st.form(f"preferred_{member['id']}"):
        chosen=st.multiselect(tr('Preferred Role'),roles,default=member_roles(member),format_func=role_label,placeholder=tr('Select roles'))
        submit=st.form_submit_button(tr('Save roles'))
    if submit:
        try: save_preferred(member['id'],chosen)
        except Exception: st.error(tr('Role save failed'))
        else:
            st.session_state['preferred_saved']=member['id']; st.rerun()
    if st.session_state.pop('preferred_saved',None)==member['id']: st.success(tr('Saved'))
    start,end=analysis_period('member_profile')
    role_analysis(member['id'],start,end)
elif page == 'Role Management' and admin:
    TH.update({'Select role to edit weights':'เลือกบทบาทเพื่อแก้ไขน้ำหนัก','Edit weights below and save when the total is 100%.':'แก้ไขน้ำหนักด้านล่าง แล้วบันทึกเมื่อผลรวมเท่ากับ 100%','Manage role names':'จัดการชื่อบทบาท'})
    TH.update({'Role name already exists or is reserved (Flexible), or exceeds 60 characters.':'ชื่อบทบาทซ้ำ เป็นชื่อสงวน Flexible หรือยาวเกิน 60 ตัวอักษร'})
    st.caption('Role editor • 2026-12-04 R3')
    pending_role=st.session_state.pop('role_editor_pending',None)
    if pending_role in roles:
        st.session_state['weight_role_selector']=pending_role
        st.session_state['role_name_selector']=pending_role
    st.divider()
    st.subheader(tr('Manage role names'))
    st.dataframe([{tr('Role'):role_label(r)} for r in roles],hide_index=True,use_container_width=True)
    TH.update({'Role saved successfully':'บันทึกบทบาทสำเร็จ','Role save conflict':'บันทึกไม่สำเร็จ กรุณาลองใหม่','Select role to edit':'เลือกบทบาทที่ต้องการแก้ไข'})
    saved_role=st.session_state.pop('role_saved_notice',None)
    if saved_role: st.success(tr('Role saved successfully')+' — '+role_label(saved_role))
    target=st.selectbox(tr('Select role to edit'),['']+roles,format_func=lambda r:role_label(r) if r else tr('Add role'),key='role_name_selector')
    meta=role_meta.get(target,{})
    with st.form('role_editor_'+target,clear_on_submit=False):
        english=st.text_input(tr('English name'),value=meta.get('en',target)).strip()
        thai=st.text_input(tr('Thai name'),value=meta.get('th',TH.get(target,''))).strip()
        if target: st.caption(tr('Role Code')+': '+target)
        go=st.form_submit_button(tr('Save roles'))
    if go:
        if not english or not thai:
            st.error(tr('Both language names are required'))
        else:
            try:
                db.execute('BEGIN IMMEDIATE')
                actor=account(st.session_state.get('admin_username',''))
                if not actor or actor[1]!=st.session_state.get('admin_token'): raise PermissionError()
                custom=get('custom_roles',[])
                metadata=get('role_meta',{})
                existing=list(dict.fromkeys(NEW_ASSIGNED_ROLES+[r for r in custom if r.casefold() != 'flexible']))
                role_name=target or english
                if len(english)>60 or len(thai)>60 or (not target and (english.casefold() in {r.casefold() for r in existing+['Flexible']})) or (target and target not in existing) or any(r!=target and (english.casefold()==metadata.get(r,{}).get('en',r).casefold() or thai.casefold()==(metadata.get(r,{}).get('th') or TH.get(r,r)).casefold()) for r in existing):
                    raise ValueError('duplicate')
                if not target:
                    db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('custom_roles',json.dumps(custom+[role_name],ensure_ascii=False)))
                if not target:
                    config=get('power_weights',{})
                    config.setdefault(role_name,{k:{'weight':0.0,'lower':k=='Deaths'} for k in METRICS})
                    db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('power_weights',json.dumps(config,ensure_ascii=False)))
                metadata[role_name]=dict(en=english,th=thai)
                db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('role_meta',json.dumps(metadata,ensure_ascii=False)))
                db.commit()
                db.refresh()
                if get('role_meta',{}).get(role_name)!=dict(en=english,th=thai) or (not target and role_name not in get('custom_roles',[])):
                    raise RuntimeError('Role verification failed')
            except ValueError as exc:
                db.rollback()
                st.error(tr('Role name already exists or is reserved (Flexible), or exceeds 60 characters.') if str(exc)=='duplicate' else tr('Role save conflict')+' ('+type(exc).__name__+')')
            except Exception as exc:
                db.rollback()
                st.error(tr('Role save conflict')+' ('+type(exc).__name__+')')
                print('[Role save]',type(exc).__name__,getattr(exc,'code',''),flush=True)
            else:
                st.session_state['role_editor_pending']=role_name
                st.session_state['role_saved_notice']=role_name
                st.rerun()
    st.divider()
    st.subheader(tr('Performance Metrics'))
    target=st.selectbox(tr('Select role to edit weights'),roles,format_func=role_label,key='weight_role_selector') if roles else None
    if target:
        st.caption(tr('Edit weights below and save when the total is 100%.'))
        defaults={k:{'weight':v*100,'lower':k=='Deaths'} for k,v in DEFAULT_POWER_WEIGHTS.get(target,{}).items()}
        initial=get('power_weights',{}).get(target,defaults)
        if st.session_state.pop('weight_saved',None)==target:
            st.success(tr('Saved'))
        if st.button(tr('Restore defaults'),key='restore_weights_'+target):
            for k in METRICS:
                st.session_state['weight_v2_'+target+'_'+k]=float(defaults.get(k,{}).get('weight',0))
                st.session_state['direction_v2_'+target+'_'+k]=bool(defaults.get(k,{}).get('lower',k=='Deaths'))
        settings={}
        for k in METRICS:
            a,b=st.columns([2,1])
            w=a.number_input(tr(k)+' — '+tr('Weight (%)'),min_value=0.0,max_value=100.0,value=float(initial.get(k,{}).get('weight',0)),step=1.0,key='weight_v2_'+target+'_'+k)
            lower=b.checkbox(tr('Lower is better'),value=bool(initial.get(k,{}).get('lower',k=='Deaths')),key='direction_v2_'+target+'_'+k)
            settings[k]={'weight':w,'lower':lower}
        total=sum(v['weight'] for v in settings.values())
        valid=abs(total-100)<0.00001
        st.metric(tr('Total weight'),f'{total:.2f}% / 100%')
        if not valid: st.warning(tr('Weight must total 100%'))
        if st.button(tr('Save performance metrics'),key='save_power_v2_'+target,disabled=not valid):
            try:
                db.execute('BEGIN IMMEDIATE')
                actor=account(st.session_state.get('admin_username',''))
                if not actor or actor[1]!=st.session_state.get('admin_token'): raise ValueError('Permission denied')
                config=get('power_weights',{})
                config[target]=settings
                put('power_weights',config)
                db.refresh()
                if get('power_weights',{}).get(target)!=settings: raise RuntimeError('Weight verification failed')
            except Exception as exc:
                db.rollback()
                st.error(tr('Weight save failed')+' ('+type(exc).__name__+')')
            else:
                st.session_state['weight_saved']=target
                st.rerun()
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
            except psycopg.IntegrityError:
                st.error(tr('Username already exists'))
    if current[2]:
        targets = [u for u, owner in rows if not owner]
        if targets:
            st.subheader(tr('Reset Admin Password'))
            with st.form('reset_admin_password', clear_on_submit=True):
                target = st.selectbox(tr('Select admin'), targets)
                new = st.text_input(tr('New password'), type='password')
                confirm = st.text_input(tr('Confirm password'), type='password')
                reset = st.form_submit_button(tr('Reset Admin Password'))
            if reset:
                actor = account(current[0])
                if not actor or not actor[2] or actor[1] != st.session_state.get('admin_token'):
                    st.error(tr('Admin only'))
                elif len(new)<9:
                    st.error(tr('Invalid username or password (minimum 9 characters)'))
                elif new!=confirm:
                    st.error(tr('Passwords do not match'))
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
            issue_session('admin',current[0],token)
            st.session_state.admin_token = token
            st.rerun()
            st.success(tr('Changed'))
        else:
            st.error(tr('Password mismatch or invalid current password'))
