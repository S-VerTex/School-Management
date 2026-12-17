#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مدیریت مدرسه ساده؛ اجرا با Python و بدون نیاز به نصب کتابخانه خارجی."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sqlite3
import threading
import webbrowser
from contextlib import contextmanager

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "school_manager.db"
HOST = "127.0.0.1"
PORT = 8000

HTML = r'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>مدیریت مدرسه</title>
<style>
:root{--bg:#f4f6fb;--paper:#fff;--ink:#17243a;--muted:#718096;--line:#e7ebf2;--blue:#4668e8;--blue2:#eef1ff;--green:#13866b;--red:#d94b55;--shadow:0 10px 30px rgba(27,43,78,.06)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:Tahoma,"Segoe UI",sans-serif;font-size:14px}
button,input,select{font:inherit}button{cursor:pointer;border:0}
.topbar{height:74px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 5vw}
.brand{display:flex;align-items:center;gap:12px;font-size:19px;font-weight:700}.brandmark{width:40px;height:40px;border-radius:13px;background:var(--blue2);color:var(--blue);display:grid;place-items:center;font-size:22px}
.topnote{color:var(--muted);font-size:12px}
.wrap{max-width:1180px;margin:30px auto;padding:0 22px}
.welcome{display:flex;justify-content:space-between;align-items:end;margin-bottom:22px;gap:14px}.welcome h1{font-size:23px;margin:0 0 7px}.welcome p{margin:0;color:var(--muted)}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px}.stat{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:17px 19px;box-shadow:var(--shadow)}.stat-label{color:var(--muted);font-size:12px}.stat-value{font-size:25px;font-weight:700;margin-top:8px}.stat-icon{float:left;font-size:18px;color:var(--blue)}
.layout{display:grid;grid-template-columns:255px minmax(0,1fr);gap:18px;align-items:start}.panel{background:var(--paper);border:1px solid var(--line);border-radius:17px;box-shadow:var(--shadow)}
.side{padding:18px}.section-title{font-size:14px;font-weight:700;margin:2px 0 14px}.class-list{display:flex;flex-direction:column;gap:7px;margin-bottom:17px}.class-item{width:100%;text-align:right;background:transparent;color:var(--ink);padding:11px 12px;border-radius:10px;display:flex;align-items:center;justify-content:space-between}.class-item:hover{background:#f6f7fc}.class-item.active{background:var(--blue2);color:var(--blue);font-weight:700}.class-count{font-size:11px;color:var(--muted)}
.add-class{display:flex;gap:7px;border-top:1px solid var(--line);padding-top:16px}.field{width:100%;min-width:0;border:1px solid #dfe4ed;border-radius:10px;padding:11px 12px;background:#fff;color:var(--ink);outline:none}.field:focus{border-color:var(--blue);box-shadow:0 0 0 3px rgba(70,104,232,.10)}.add-class .field{font-size:12px}.btn{border-radius:10px;padding:10px 14px;font-weight:700;white-space:nowrap}.btn-primary{background:var(--blue);color:#fff}.btn-primary:hover{background:#3557d5}.btn-soft{background:var(--blue2);color:var(--blue)}.btn-soft:hover{background:#e2e7ff}.btn-danger{background:#fff1f1;color:var(--red);padding:7px 10px}
.content{padding:20px}.content-head{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:17px}.content-head h2{margin:0 0 5px;font-size:17px}.content-head p{margin:0;color:var(--muted);font-size:12px}.tools{display:flex;gap:9px;margin-bottom:14px}.search{max-width:290px}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px}table{width:100%;border-collapse:collapse;min-width:520px}th{background:#f8f9fc;color:var(--muted);font-size:11px;font-weight:700;text-align:right;padding:13px 15px}td{padding:14px 15px;border-top:1px solid var(--line);font-size:13px}tbody tr:hover{background:#fbfcff}.student-name{font-weight:700}.type-pill{display:inline-block;background:#f0f3f8;color:#526078;padding:5px 9px;border-radius:20px;font-size:11px}.average{font-weight:700;color:var(--green)}.empty{text-align:center;padding:44px 15px;color:var(--muted)}.empty .symbol{font-size:30px;margin-bottom:10px}.empty strong{display:block;color:var(--ink);margin-bottom:6px}
.modal-backdrop{position:fixed;inset:0;background:rgba(16,25,44,.42);display:none;align-items:center;justify-content:center;padding:18px;z-index:5}.modal-backdrop.show{display:flex}.modal{width:100%;max-width:440px;background:#fff;border-radius:18px;padding:23px;box-shadow:0 22px 70px rgba(0,0,0,.2)}.modal h3{margin:0 0 7px;font-size:18px}.modal .hint{color:var(--muted);font-size:12px;margin:0 0 18px}.form-grid{display:grid;gap:12px}.form-group label{display:block;font-size:12px;font-weight:700;margin-bottom:7px}.form-actions{display:flex;gap:8px;justify-content:flex-start;margin-top:18px}.toast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%);background:#1d2b42;color:#fff;padding:12px 18px;border-radius:10px;box-shadow:var(--shadow);display:none;z-index:9}.toast.show{display:block}.footer{text-align:center;color:#9aa4b4;font-size:11px;padding:22px 0 8px}
@media(max-width:760px){.topbar{padding:0 18px}.topnote{display:none}.wrap{margin:22px auto;padding:0 13px}.welcome{align-items:flex-start;flex-direction:column}.stats{gap:8px}.stat{padding:13px}.stat-value{font-size:21px}.layout{grid-template-columns:1fr}.side{padding:15px}.class-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.add-class{max-width:420px}.content{padding:14px}.content-head{align-items:flex-start;flex-direction:column}.tools{flex-direction:column}.search{max-width:none}}
@media(max-width:380px){.stats{grid-template-columns:1fr}.class-list{grid-template-columns:1fr}}
</style>
</head>
<body>
<header class="topbar"><div class="brand"><div class="brandmark">▦</div><span>مدیریت مدرسه</span></div><div class="topnote">سامانه ساده ثبت کلاس و دانش‌آموز</div></header>
<main class="wrap">
  <div class="welcome"><div><h1>داشبورد مدرسه</h1><p>کلاس‌ها و اطلاعات دانش‌آموزان را یک‌جا مدیریت کن.</p></div><button class="btn btn-primary" onclick="openStudentModal()">＋ افزودن دانش‌آموز</button></div>
  <section class="stats">
    <div class="stat"><span class="stat-icon">▤</span><div class="stat-label">تعداد کلاس‌ها</div><div class="stat-value" id="classTotal">۰</div></div>
    <div class="stat"><span class="stat-icon">♙</span><div class="stat-label">تعداد دانش‌آموزان</div><div class="stat-value" id="studentTotal">۰</div></div>
    <div class="stat"><span class="stat-icon">٪</span><div class="stat-label">معدل کل</div><div class="stat-value" id="overallAverage">—</div></div>
  </section>
  <div class="layout">
    <aside class="panel side">
      <div class="section-title">کلاس‌ها</div>
      <div class="class-list" id="classList"><div class="empty">هنوز کلاسی ثبت نشده است.</div></div>
      <form class="add-class" id="classForm"><input class="field" id="className" placeholder="نام کلاس، مثلاً نهم ۱" maxlength="40" required><button class="btn btn-soft" type="submit">افزودن</button></form>
    </aside>
    <section class="panel content">
      <div class="content-head"><div><h2 id="listTitle">همه دانش‌آموزان</h2><p id="listSubtitle">فهرست دانش‌آموزان ثبت‌شده</p></div><span class="class-count" id="visibleCount">۰ دانش‌آموز</span></div>
      <div class="tools"><input class="field search" id="searchInput" placeholder="جست‌وجوی نام دانش‌آموز..."><button class="btn btn-soft" onclick="openStudentModal()">＋ ثبت دانش‌آموز</button></div>
      <div class="table-wrap" id="tableWrap"><table><thead><tr><th>نام دانش‌آموز</th><th>نوع دانش‌آموز</th><th>معدل</th><th>عملیات</th></tr></thead><tbody id="studentRows"></tbody></table></div>
      <div class="empty" id="emptyState" style="display:none"><div class="symbol">♙</div><strong>هنوز دانش‌آموزی ثبت نشده</strong><span>برای شروع، دانش‌آموز جدید اضافه کن.</span></div>
    </section>
  </div>
  <div class="footer">اطلاعات به‌صورت خودکار روی همین دستگاه ذخیره می‌شود.</div>
</main>
<div class="modal-backdrop" id="studentModal" onclick="if(event.target===this)closeStudentModal()"><div class="modal"><h3>افزودن دانش‌آموز</h3><p class="hint">مشخصات دانش‌آموز را وارد کن.</p>
<form id="studentForm"><div class="form-grid">
<div class="form-group"><label for="studentName">نام و نام خانوادگی</label><input class="field" id="studentName" maxlength="70" placeholder="مثلاً علی رضایی" required></div>
<div class="form-group"><label for="studentClass">کلاس</label><select class="field" id="studentClass" required><option value="">ابتدا یک کلاس بساز</option></select></div>
<div class="form-group"><label for="studentType">نوع دانش‌آموز</label><select class="field" id="studentType"><option>عادی</option><option>ممتاز</option><option>انتقالی</option><option>مهمان</option><option>سایر</option></select></div>
<div class="form-group"><label for="studentAverage">معدل (از ۲۰)</label><input class="field" id="studentAverage" type="number" min="0" max="20" step="0.01" placeholder="مثلاً ۱۸٫۷۵" required></div>
</div><div class="form-actions"><button class="btn btn-primary" type="submit">ذخیره دانش‌آموز</button><button class="btn btn-soft" type="button" onclick="closeStudentModal()">انصراف</button></div></form>
</div></div>
<div class="toast" id="toast"></div>
<script>
let state={classes:[],students:[],selectedClass:null};
const fa=n=>new Intl.NumberFormat('fa-IR',{maximumFractionDigits:2}).format(n);
function toast(msg){const t=document.getElementById('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2500)}
async function api(url,method='GET',data=null){const opt={method,headers:{'Content-Type':'application/json'}};if(data)opt.body=JSON.stringify(data);const r=await fetch(url,opt);const j=await r.json();if(!r.ok)throw new Error(j.error||'خطایی رخ داد');return j}
async function load(){try{const selected=state.selectedClass;const fresh=await api('/api/data');state=fresh;state.selectedClass=selected!==null&&state.classes.some(c=>c.id===selected)?selected:null;render()}catch(e){toast(e.message)}}
function render(){
 document.getElementById('classTotal').textContent=fa(state.classes.length);
 document.getElementById('studentTotal').textContent=fa(state.students.length);
 const avg=state.students.length?state.students.reduce((s,x)=>s+x.average,0)/state.students.length:null;
 document.getElementById('overallAverage').textContent=avg===null?'—':fa(avg.toFixed(2));
 const list=document.getElementById('classList');list.innerHTML='';
 const all=document.createElement('button');all.className='class-item '+(state.selectedClass===null?'active':'');all.innerHTML='<span>همه دانش‌آموزان</span><span class="class-count">'+fa(state.students.length)+'</span>';all.onclick=()=>{state.selectedClass=null;render()};list.appendChild(all);
 state.classes.forEach(c=>{const b=document.createElement('button');b.className='class-item '+(state.selectedClass===c.id?'active':'');const count=state.students.filter(s=>s.class_id===c.id).length;b.innerHTML='<span></span><span class="class-count"></span>';b.children[0].textContent=c.name;b.children[1].textContent=fa(count);b.onclick=()=>{state.selectedClass=c.id;render()};list.appendChild(b)});
 const select=document.getElementById('studentClass');const previous=select.value;select.innerHTML='';state.classes.forEach(c=>{const o=document.createElement('option');o.value=c.id;o.textContent=c.name;select.appendChild(o)});if(previous&&state.classes.some(c=>String(c.id)===previous))select.value=previous;
 const current=state.classes.find(c=>c.id===state.selectedClass);document.getElementById('listTitle').textContent=current?current.name:'همه دانش‌آموزان';document.getElementById('listSubtitle').textContent=current?'فهرست دانش‌آموزان این کلاس':'فهرست تمام دانش‌آموزان ثبت‌شده';
 drawStudents();
}
function drawStudents(){const q=document.getElementById('searchInput').value.trim().toLocaleLowerCase();let rows=state.students.filter(s=>(state.selectedClass===null||s.class_id===state.selectedClass)&&s.name.toLocaleLowerCase().includes(q));document.getElementById('visibleCount').textContent=fa(rows.length)+' دانش‌آموز';const tbody=document.getElementById('studentRows');tbody.innerHTML='';rows.forEach(s=>{const tr=document.createElement('tr');const td1=document.createElement('td');td1.className='student-name';td1.textContent=s.name;const td2=document.createElement('td');const pill=document.createElement('span');pill.className='type-pill';pill.textContent=s.student_type;td2.appendChild(pill);const td3=document.createElement('td');td3.className='average';td3.textContent=fa(s.average);const td4=document.createElement('td');const del=document.createElement('button');del.className='btn btn-danger';del.textContent='حذف';del.onclick=()=>deleteStudent(s.id,s.name);td4.appendChild(del);tr.append(td1,td2,td3,td4);tbody.appendChild(tr)});const empty=rows.length===0;document.getElementById('tableWrap').style.display=empty?'none':'block';document.getElementById('emptyState').style.display=empty?'block':'none';if(empty){document.querySelector('#emptyState strong').textContent=state.students.length?'موردی پیدا نشد':'هنوز دانش‌آموزی ثبت نشده';document.querySelector('#emptyState span').textContent=state.students.length?'عبارت جست‌وجو یا کلاس انتخابی را تغییر بده.':'برای شروع، دانش‌آموز جدید اضافه کن.'}}
document.getElementById('searchInput').addEventListener('input',drawStudents);
document.getElementById('classForm').addEventListener('submit',async e=>{e.preventDefault();const name=document.getElementById('className').value.trim();if(!name)return;try{const result=await api('/api/classes','POST',{name});document.getElementById('className').value='';state.selectedClass=result.id;await load();toast('کلاس اضافه شد')}catch(err){toast(err.message)}});
function openStudentModal(){if(!state.classes.length){toast('ابتدا از بخش کلاس‌ها یک کلاس اضافه کن.');document.getElementById('className').focus();return}document.getElementById('studentModal').classList.add('show');document.getElementById('studentName').focus()}
function closeStudentModal(){document.getElementById('studentModal').classList.remove('show')}
document.getElementById('studentForm').addEventListener('submit',async e=>{e.preventDefault();const average=Number(document.getElementById('studentAverage').value);if(!Number.isFinite(average)||average<0||average>20){toast('معدل باید بین ۰ تا ۲۰ باشد.');return}try{const classId=Number(document.getElementById('studentClass').value);await api('/api/students','POST',{name:document.getElementById('studentName').value.trim(),class_id:classId,student_type:document.getElementById('studentType').value,average});document.getElementById('studentForm').reset();closeStudentModal();state.selectedClass=classId;await load();toast('دانش‌آموز ثبت شد')}catch(err){toast(err.message)}});
async function deleteStudent(id,name){if(!confirm('دانش‌آموز «'+name+'» حذف شود؟'))return;try{await api('/api/students/'+id,'DELETE');await load();toast('دانش‌آموز حذف شد')}catch(e){toast(e.message)}}
load();
</script>
</body></html>'''


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("""CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        class_id INTEGER NOT NULL,
        student_type TEXT NOT NULL DEFAULT 'عادی',
        average REAL NOT NULL CHECK(average >= 0 AND average <= 20),
        FOREIGN KEY(class_id) REFERENCES classes(id)
    )""")
    conn.commit()
    return conn


@contextmanager
def db_session():
    conn = connect_db()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def send_json(handler, payload, status=200):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(data)


class SchoolHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # درخواست‌ها در ترمینال به شکل خلاصه نمایش داده می‌شوند.
        print("[مدرسه] " + (fmt % args))

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise ValueError("حجم درخواست بیش از حد مجاز است.")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8")) if raw else {}

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/data":
            with db_session() as conn:
                classes = [dict(r) for r in conn.execute("SELECT id, name FROM classes ORDER BY id DESC")]
                students = [dict(r) for r in conn.execute(
                    "SELECT id, name, class_id, student_type, average FROM students ORDER BY id DESC")]
            return send_json(self, {"classes": classes, "students": students, "selectedClass": None})
        send_json(self, {"error": "صفحه پیدا نشد."}, 404)

    def do_POST(self):
        try:
            data = self.read_json()
            with db_session() as conn:
                if self.path == "/api/classes":
                    name = str(data.get("name", "")).strip()
                    if not name or len(name) > 40:
                        return send_json(self, {"error": "نام کلاس را درست وارد کن."}, 400)
                    try:
                        cur = conn.execute("INSERT INTO classes(name) VALUES (?)", (name,))
                    except sqlite3.IntegrityError:
                        return send_json(self, {"error": "این کلاس قبلاً ثبت شده است."}, 409)
                    return send_json(self, {"id": cur.lastrowid, "name": name}, 201)
                if self.path == "/api/students":
                    name = str(data.get("name", "")).strip()
                    student_type = str(data.get("student_type", "عادی")).strip() or "عادی"
                    try:
                        class_id = int(data.get("class_id"))
                        average = float(data.get("average"))
                    except (TypeError, ValueError):
                        return send_json(self, {"error": "کلاس یا معدل معتبر نیست."}, 400)
                    if not name or len(name) > 70:
                        return send_json(self, {"error": "نام دانش‌آموز را درست وارد کن."}, 400)
                    if not 0 <= average <= 20:
                        return send_json(self, {"error": "معدل باید بین ۰ تا ۲۰ باشد."}, 400)
                    if not conn.execute("SELECT 1 FROM classes WHERE id=?", (class_id,)).fetchone():
                        return send_json(self, {"error": "کلاس انتخاب‌شده وجود ندارد."}, 400)
                    cur = conn.execute(
                        "INSERT INTO students(name,class_id,student_type,average) VALUES (?,?,?,?)",
                        (name, class_id, student_type[:30], average))
                    return send_json(self, {"id": cur.lastrowid}, 201)
            send_json(self, {"error": "درخواست نامعتبر است."}, 404)
        except (ValueError, json.JSONDecodeError):
            send_json(self, {"error": "اطلاعات ارسالی معتبر نیست."}, 400)
        except Exception as exc:
            send_json(self, {"error": "خطای داخلی: " + str(exc)}, 500)

    def do_DELETE(self):
        if self.path.startswith("/api/students/"):
            try:
                student_id = int(self.path.rsplit("/", 1)[1])
            except ValueError:
                return send_json(self, {"error": "شناسه معتبر نیست."}, 400)
            with db_session() as conn:
                cur = conn.execute("DELETE FROM students WHERE id=?", (student_id,))
                if cur.rowcount == 0:
                    return send_json(self, {"error": "دانش‌آموز پیدا نشد."}, 404)
            return send_json(self, {"ok": True})
        send_json(self, {"error": "درخواست نامعتبر است."}, 404)


def main():
    connect_db().close()
    server = ThreadingHTTPServer((HOST, PORT), SchoolHandler)
    url = f"http://{HOST}:{PORT}"
    print("\nمدیریت مدرسه اجرا شد.")
    print("این نشانی را در مرورگر باز کن:", url)
    print("برای بستن برنامه، در پنجره پایتون Ctrl+C را بزن.\n")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nبرنامه بسته شد.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
