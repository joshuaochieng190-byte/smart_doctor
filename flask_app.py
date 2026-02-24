from flask import Flask, request, redirect, session, jsonify
import sqlite3
import hashlib
from datetime import datetime, timedelta
import random
from functools import wraps

# Import Database and DiagnosisEngine from main.py
from main import Database, DiagnosisEngine

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)

# Initialize
db = Database()
diagnosis_engine = DiagnosisEngine()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

def render_html(title, content, show_nav=True, active_page=''):
    nav = ''
    if show_nav and 'user_id' in session:
        # Determine active page styling
        def nav_link_style(page):
            if page == active_page:
                return 'color:white;margin:0 0.5rem;text-decoration:none;padding:0.5rem 1rem;background:#0b5ed7;border-radius:4px;font-weight:bold;'
            return 'color:white;margin:0 0.5rem;text-decoration:none;padding:0.5rem 1rem;border-radius:4px;transition:background 0.3s;'
        
        nav = f'''
        <nav style="background:#0d6efd;color:white;padding:1rem 0;box-shadow:0 2px 4px rgba(0,0,0,0.1);">
            <div style="max-width:1400px;margin:0 auto;padding:0 2rem;display:flex;justify-content:space-between;align-items:center;">
                <div style="display:flex;align-items:center;">
                    <h2 style="margin:0;font-size:1.5rem;font-weight:bold;">🏥 SMART DOCTOR</h2>
                </div>
                <div style="display:flex;align-items:center;gap:0.5rem;">
                    <a href="/dashboard" style="{nav_link_style('dashboard')}" onmouseover="if(this.style.background!='rgb(11, 94, 215)')this.style.background='rgba(255,255,255,0.1)'" onmouseout="if(this.style.background!='rgb(11, 94, 215)')this.style.background='transparent'">Dashboard</a>
                    <a href="/patients" style="{nav_link_style('patients')}" onmouseover="if(this.style.background!='rgb(11, 94, 215)')this.style.background='rgba(255,255,255,0.1)'" onmouseout="if(this.style.background!='rgb(11, 94, 215)')this.style.background='transparent'">Patients</a>
                    <a href="/new_patient" style="{nav_link_style('new_patient')}" onmouseover="if(this.style.background!='rgb(11, 94, 215)')this.style.background='rgba(255,255,255,0.1)'" onmouseout="if(this.style.background!='rgb(11, 94, 215)')this.style.background='transparent'">New Patient</a>
                    <a href="/reports" style="{nav_link_style('reports')}" onmouseover="if(this.style.background!='rgb(11, 94, 215)')this.style.background='rgba(255,255,255,0.1)'" onmouseout="if(this.style.background!='rgb(11, 94, 215)')this.style.background='transparent'">Reports</a>
                    <span style="color:white;margin:0 1rem;padding:0.5rem 1rem;background:rgba(255,255,255,0.1);border-radius:4px;font-size:0.9rem;">👤 {session.get('full_name', '')}</span>
                    <a href="/logout" style="color:white;margin:0 0.5rem;text-decoration:none;padding:0.5rem 1rem;border-radius:4px;transition:background 0.3s;" onmouseover="this.style.background='rgba(255,255,255,0.1)'" onmouseout="this.style.background='transparent'">Logout</a>
                </div>
            </div>
        </nav>
        '''
    
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta name="theme-color" content="#0d6efd">
        <meta name="description" content="AI-Assisted Medical Diagnosis System for Nyanza Region, Kenya">
        <link rel="manifest" href="/static/manifest.json">
        <link rel="icon" type="image/svg+xml" href="/static/icon.svg">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-status-bar-style" content="default">
        <meta name="apple-mobile-web-app-title" content="SMART DOCTOR">
        <link rel="apple-touch-icon" href="/static/icon.svg">
        <style>
            * {{ margin:0; padding:0; box-sizing:border-box; }}
            body {{ 
                font-family: 'Arial', sans-serif; 
                background: #f8f9fa;
                color: #212529;
                min-height: 100vh;
            }}
            .container {{ max-width:1400px; margin:0 auto; padding:2rem; }}
            
            /* Card Styles */
            .card {{ 
                background:white; 
                padding:2rem; 
                margin:1rem 0; 
                border-radius:8px; 
                box-shadow:0 2px 8px rgba(0,0,0,0.08);
                border:1px solid #dee2e6;
            }}
            
            .card-header {{
                background:#e7f3ff;
                padding:1rem 1.5rem;
                margin:-2rem -2rem 1.5rem -2rem;
                border-radius:8px 8px 0 0;
                border-bottom:1px solid #dee2e6;
            }}
            
            .card-header h3 {{
                margin:0;
                font-size:1.25rem;
                color:#212529;
                font-weight:bold;
            }}
            
            /* Button Styles */
            .btn {{ 
                padding:0.625rem 1.25rem; 
                border:none; 
                border-radius:4px; 
                cursor:pointer; 
                text-decoration:none; 
                display:inline-block;
                font-weight:600;
                font-size:0.95rem;
                transition:all 0.2s;
            }}
            .btn:hover {{ transform:translateY(-1px); box-shadow:0 4px 8px rgba(0,0,0,0.15); }}
            .btn-primary {{ background:#0d6efd; color:white; }}
            .btn-primary:hover {{ background:#0b5ed7; }}
            .btn-success {{ background:#198754; color:white; }}
            .btn-success:hover {{ background:#157347; }}
            .btn-danger {{ background:#dc3545; color:white; }}
            .btn-danger:hover {{ background:#bb2d3b; }}
            .btn-secondary {{ background:#6c757d; color:white; }}
            .btn-secondary:hover {{ background:#5c636a; }}
            .btn-sm {{ padding:0.375rem 0.75rem; font-size:0.875rem; }}
            
            /* Form Styles */
            input, select, textarea {{ 
                width:100%; 
                padding:0.625rem; 
                margin:0.5rem 0; 
                border:2px solid #dee2e6; 
                border-radius:4px;
                font-size:0.95rem;
                transition:border-color 0.2s;
            }}
            input:focus, select:focus, textarea:focus {{
                outline:none;
                border-color:#0d6efd;
                box-shadow:0 0 0 0.2rem rgba(13,110,253,0.25);
            }}
            
            /* Table Styles */
            table {{ width:100%; border-collapse:collapse; }}
            th, td {{ padding:0.875rem; text-align:left; border-bottom:1px solid #dee2e6; }}
            th {{ 
                background:#f8f9fa; 
                font-weight:bold; 
                color:#495057;
                font-size:0.9rem;
                text-transform:uppercase;
                letter-spacing:0.5px;
            }}
            tr:hover {{ background:#f8f9fa; }}
            tbody tr {{ transition:background 0.2s; }}
            
            /* Alert Styles */
            .alert {{ 
                padding:1rem 1.25rem; 
                margin:1rem 0; 
                border-radius:6px;
                border-left:4px solid;
            }}
            .alert-success {{ background:#d1e7dd; color:#0f5132; border-left-color:#198754; }}
            .alert-error {{ background:#f8d7da; color:#842029; border-left-color:#dc3545; }}
            .alert-warning {{ background:#fff3cd; color:#856404; border-left-color:#ffc107; }}
            .alert-info {{ background:#cff4fc; color:#055160; border-left-color:#0dcaf0; }}
            
            /* Grid Styles */
            .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(250px, 1fr)); gap:1.25rem; }}
            
            /* Stat Card Styles */
            .stat-card {{ 
                background:white; 
                padding:1.75rem; 
                border-radius:8px; 
                border-left:5px solid #0d6efd;
                box-shadow:0 2px 8px rgba(0,0,0,0.08);
                transition:transform 0.2s, box-shadow 0.2s;
            }}
            .stat-card:hover {{
                transform:translateY(-2px);
                box-shadow:0 4px 12px rgba(0,0,0,0.12);
            }}
            .stat-card h6 {{
                color:#6c757d;
                font-size:0.875rem;
                margin-bottom:0.5rem;
                text-transform:uppercase;
                letter-spacing:0.5px;
                font-weight:600;
            }}
            .stat-card h2 {{
                color:#212529;
                font-size:2.25rem;
                font-weight:bold;
                margin:0;
            }}
            
            /* Form Group Styles */
            .form-group {{ margin:1.25rem 0; }}
            label {{ 
                display:block; 
                margin-bottom:0.5rem; 
                font-weight:600;
                color:#495057;
                font-size:0.95rem;
            }}
            
            /* Page Title */
            .page-title {{
                font-size:2rem;
                font-weight:bold;
                color:#212529;
                margin-bottom:1.5rem;
                display:flex;
                align-items:center;
                gap:0.5rem;
            }}
            
            /* Utility Classes */
            .text-muted {{ color:#6c757d; }}
            .text-primary {{ color:#0d6efd; }}
            .text-success {{ color:#198754; }}
            .text-danger {{ color:#dc3545; }}
            .text-warning {{ color:#ffc107; }}
            
            .mb-1 {{ margin-bottom:0.5rem; }}
            .mb-2 {{ margin-bottom:1rem; }}
            .mb-3 {{ margin-bottom:1.5rem; }}
            .mt-1 {{ margin-top:0.5rem; }}
            .mt-2 {{ margin-top:1rem; }}
            .mt-3 {{ margin-top:1.5rem; }}
            
            .p-1 {{ padding:0.5rem; }}
            .p-2 {{ padding:1rem; }}
            .p-3 {{ padding:1.5rem; }}
            
            /* Responsive */
            @media (max-width: 768px) {{
                .container {{ padding:1rem; }}
                .grid {{ grid-template-columns:1fr; }}
                nav > div {{ flex-direction:column; gap:1rem; }}
            }}
        </style>
    </head>
    <body>
        {nav}
        <div class="container">
            {content}
        </div>
        <script>
            if ('serviceWorker' in navigator) {{
                navigator.serviceWorker.register('/static/service-worker.js')
                    .then(reg => console.log('Service Worker registered'))
                    .catch(err => console.log('Service Worker registration failed'));
            }}
            
            let deferredPrompt;
            window.addEventListener('beforeinstallprompt', (e) => {{
                e.preventDefault();
                deferredPrompt = e;
                const installBtn = document.getElementById('installBtn');
                if (installBtn) {{
                    installBtn.style.display = 'inline-block';
                    installBtn.addEventListener('click', () => {{
                        deferredPrompt.prompt();
                        deferredPrompt.userChoice.then((choiceResult) => {{
                            deferredPrompt = null;
                            installBtn.style.display = 'none';
                        }});
                    }});
                }}
            }});
        </script>
    </body>
    </html>
    '''

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect('/dashboard')
    return redirect('/login')

@app.route('/static/<path:filename>')
def serve_static(filename):
    from flask import send_from_directory
    return send_from_directory('static', filename)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username and password:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            db.cursor.execute(
                "SELECT * FROM users WHERE username = ? AND password_hash = ? AND is_active = 1",
                (username, password_hash)
            )
            user = db.cursor.fetchone()
            
            if user:
                session['user_id'] = user[0]
                session['username'] = user[1]
                session['full_name'] = user[3]
                session['role'] = user[4]
                session.permanent = True
                
                db.cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", (datetime.now(), user[0]))
                db.conn.commit()
                
                return redirect('/dashboard')
    
    content = '''
    <div style="max-width:450px;margin:5rem auto;">
        <div class="card" style="text-align:center;background:rgba(255,255,255,0.95);backdrop-filter:blur(10px);box-shadow:0 8px 32px rgba(0,0,0,0.1);">
            <div style="background:linear-gradient(135deg, #667eea 0%, #764ba2 100%);color:white;padding:2rem;margin:-2rem -2rem 2rem -2rem;border-radius:8px 8px 0 0;">
                <h1 style="margin:0;font-size:2.5rem;">🏥</h1>
                <h1 style="margin:0.5rem 0 0 0;">SMART DOCTOR</h1>
                <p style="margin:0.5rem 0 0 0;opacity:0.9;">AI-Assisted Diagnosis System</p>
                <p style="margin:0.25rem 0 0 0;font-size:0.875rem;opacity:0.8;">Nyanza Region, Kenya</p>
            </div>
            <form method="POST">
                <div class="form-group" style="text-align:left;">
                    <label>Username</label>
                    <input type="text" name="username" required autofocus style="border:2px solid #e0e0e0;">
                </div>
                <div class="form-group" style="text-align:left;">
                    <label>Password</label>
                    <input type="password" name="password" required style="border:2px solid #e0e0e0;">
                </div>
                <button type="submit" class="btn btn-primary" style="width:100%;margin-top:1rem;padding:0.75rem;font-size:1.1rem;background:linear-gradient(135deg, #667eea 0%, #764ba2 100%);border:none;">
                    🔐 Login to System
                </button>
            </form>
            <div style="margin-top:1.5rem;padding:1rem;background:#e7f3ff;border-radius:8px;border-left:4px solid #0d6efd;">
                <p style="margin:0;font-size:0.875rem;"><strong>Demo Credentials:</strong></p>
                <p style="margin:0.25rem 0 0 0;font-size:0.875rem;">Username: <code style="background:#fff;padding:0.25rem 0.5rem;border-radius:4px;">admin</code></p>
                <p style="margin:0.25rem 0 0 0;font-size:0.875rem;">Password: <code style="background:#fff;padding:0.25rem 0.5rem;border-radius:4px;">password</code></p>
            </div>
        </div>
    </div>
    '''
    return render_html('Login - SMART DOCTOR', content, show_nav=False)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/dashboard')
@login_required
def dashboard():
    db.cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = db.cursor.fetchone()[0]
    
    db.cursor.execute("SELECT COUNT(*) FROM visits WHERE date(visit_date) = date('now')")
    today_visits = db.cursor.fetchone()[0]
    
    db.cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date >= date('now', '-7 days')")
    weekly_visits = db.cursor.fetchone()[0]
    
    db.cursor.execute("SELECT COUNT(*) FROM diagnoses WHERE confirmed = 0")
    pending_diagnoses = db.cursor.fetchone()[0]
    
    db.cursor.execute('''
        SELECT v.id, p.first_name, p.last_name, v.visit_date, v.chief_complaint
        FROM visits v JOIN patients p ON v.patient_id = p.id
        ORDER BY v.visit_date DESC LIMIT 10
    ''')
    recent_visits = db.cursor.fetchall()
    
    visits_html = ''
    if recent_visits:
        visits_html = '<table><thead><tr><th>Patient</th><th>Date</th><th>Complaint</th><th>Action</th></tr></thead><tbody>'
        for v in recent_visits:
            complaint = v[4][:30] + '...' if v[4] and len(v[4]) > 30 else (v[4] or '')
            visits_html += f'<tr><td>{v[1]} {v[2]}</td><td>{v[3][:16]}</td><td>{complaint}</td><td><a href="/visit/{v[0]}" class="btn btn-primary btn-sm">View</a></td></tr>'
        visits_html += '</tbody></table>'
    else:
        visits_html = '<p style="color:#6c757d;text-align:center;padding:2rem;">No recent visits</p>'
    
    content = f'''
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2rem;">
        <h1 class="page-title">📊 Dashboard</h1>
        <button id="installBtn" class="btn btn-success" style="display:none;">📱 Install App</button>
    </div>
    <div class="grid">
        <div class="stat-card" style="border-left-color:#0d6efd;">
            <h6>Total Patients</h6>
            <h2>{total_patients}</h2>
        </div>
        <div class="stat-card" style="border-left-color:#198754;">
            <h6>Today's Visits</h6>
            <h2>{today_visits}</h2>
        </div>
        <div class="stat-card" style="border-left-color:#ffc107;">
            <h6>Weekly Visits</h6>
            <h2>{weekly_visits}</h2>
        </div>
        <div class="stat-card" style="border-left-color:#dc3545;">
            <h6>Pending Diagnoses</h6>
            <h2>{pending_diagnoses}</h2>
        </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-top:2rem;">
        <div class="card">
            <div class="card-header">
                <h3>ℹ️ System Information</h3>
            </div>
            <p style="margin-bottom:0.75rem;"><strong>Regional Focus:</strong> Nyanza Province, Kenya</p>
            <p style="margin-bottom:0.75rem;"><strong>Common Diseases:</strong> Malaria, Typhoid, Cholera, Dysentery, Schistosomiasis, TB, HIV/AIDS, Pneumonia</p>
            <p style="margin-bottom:0;color:#6c757d;font-size:0.9rem;"><em>AI-powered diagnosis optimized for regional disease patterns</em></p>
        </div>
        <div class="card">
            <div class="card-header">
                <h3>🕒 Recent Activity</h3>
            </div>
            {visits_html}
        </div>
    </div>
    '''
    return render_html('Dashboard - SMART DOCTOR', content, active_page='dashboard')

@app.route('/patients')
@login_required
def patients():
    search_term = request.args.get('search', '')
    
    if search_term:
        db.cursor.execute('''
            SELECT id, patient_number, first_name, last_name, gender, phone, created_at, date_of_birth
            FROM patients WHERE first_name LIKE ? OR last_name LIKE ? OR patient_number LIKE ?
            ORDER BY created_at DESC
        ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
    else:
        db.cursor.execute('''
            SELECT id, patient_number, first_name, last_name, gender, phone, created_at, date_of_birth
            FROM patients ORDER BY created_at DESC
        ''')
    
    patients_list = db.cursor.fetchall()
    
    rows = ''
    for p in patients_list:
        age = datetime.now().year - int(p[7][:4])
        rows += f'''<tr>
            <td>{p[1]}</td>
            <td>{p[2]} {p[3]}</td>
            <td>{p[4]}</td>
            <td>{age} years</td>
            <td>{p[5] or '-'}</td>
            <td>{p[6][:10]}</td>
            <td>
                <a href="/patient/{p[0]}" class="btn btn-primary btn-sm">View</a>
                <a href="/patient/{p[0]}/new_visit" class="btn btn-success btn-sm">Visit</a>
            </td>
        </tr>'''
    
    content = f'''
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2rem;">
        <h1 class="page-title">👥 Patients</h1>
        <div style="display:flex;gap:1rem;align-items:center;">
            <form method="GET" style="display:flex;gap:0.5rem;margin:0;">
                <input type="text" name="search" placeholder="Search patients..." value="{search_term}" 
                       style="width:300px;margin:0;padding:0.625rem;">
                <button type="submit" class="btn btn-primary">🔍 Search</button>
            </form>
            <a href="/new_patient" class="btn btn-success">+ New Patient</a>
        </div>
    </div>
    <div class="card">
        <table>
            <thead>
                <tr>
                    <th>Patient #</th>
                    <th>Name</th>
                    <th>Gender</th>
                    <th>Age</th>
                    <th>Phone</th>
                    <th>Registered</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>{rows if rows else '<tr><td colspan="7" style="text-align:center;color:#6c757d;padding:2rem;">No patients found</td></tr>'}</tbody>
        </table>
    </div>
    '''
    return render_html('Patients - SMART DOCTOR', content, active_page='patients')

@app.route('/new_patient', methods=['GET', 'POST'])
@login_required
def new_patient():
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        dob = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        phone = request.form.get('phone', '')
        email = request.form.get('email', '')
        address = request.form.get('address', '')
        emergency = request.form.get('emergency_contact', '')
        
        if first_name and last_name and dob and gender:
            patient_number = f"PT-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            db.cursor.execute('''
                INSERT INTO patients (patient_number, first_name, last_name, date_of_birth, gender, phone, email, address, emergency_contact)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (patient_number, first_name, last_name, dob, gender, phone, email, address, emergency))
            db.conn.commit()
            return redirect(f'/patient/{db.cursor.lastrowid}')
    
    content = '''
    <div style="margin-bottom:1.5rem;">
        <a href="/patients" class="btn btn-secondary">← Back to Patients</a>
    </div>
    <h1 class="page-title">➕ New Patient Registration</h1>
    <div class="card">
        <form method="POST">
            <div class="card-header">
                <h3>Personal Information</h3>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-top:1.5rem;">
                <div class="form-group">
                    <label>First Name *</label>
                    <input type="text" name="first_name" required placeholder="Enter first name">
                </div>
                <div class="form-group">
                    <label>Last Name *</label>
                    <input type="text" name="last_name" required placeholder="Enter last name">
                </div>
                <div class="form-group">
                    <label>Date of Birth *</label>
                    <input type="date" name="date_of_birth" required>
                </div>
                <div class="form-group">
                    <label>Gender *</label>
                    <select name="gender" required>
                        <option value="">-- Select Gender --</option>
                        <option>Male</option>
                        <option>Female</option>
                        <option>Other</option>
                    </select>
                </div>
            </div>
            
            <div class="card-header" style="margin-top:2rem;">
                <h3>Contact Information</h3>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-top:1.5rem;">
                <div class="form-group">
                    <label>Phone Number</label>
                    <input type="tel" name="phone" placeholder="+254 XXX XXX XXX">
                </div>
                <div class="form-group">
                    <label>Email Address</label>
                    <input type="email" name="email" placeholder="patient@example.com">
                </div>
                <div class="form-group">
                    <label>Physical Address</label>
                    <textarea name="address" rows="3" placeholder="Enter physical address"></textarea>
                </div>
                <div class="form-group">
                    <label>Emergency Contact</label>
                    <input type="text" name="emergency_contact" placeholder="Name and phone number">
                </div>
            </div>
            
            <div style="margin-top:2rem;padding-top:1.5rem;border-top:1px solid #dee2e6;display:flex;gap:1rem;">
                <button type="submit" class="btn btn-success">💾 Save Patient</button>
                <a href="/patients" class="btn btn-secondary">Cancel</a>
            </div>
        </form>
    </div>
    '''
    return render_html('New Patient - SMART DOCTOR', content, active_page='new_patient')

@app.route('/patient/<int:patient_id>')
@login_required
def patient_detail(patient_id):
    db.cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient = db.cursor.fetchone()
    
    if not patient:
        return redirect('/patients')
    
    db.cursor.execute('SELECT id, visit_date, chief_complaint FROM visits WHERE patient_id = ? ORDER BY visit_date DESC', (patient_id,))
    visits = db.cursor.fetchall()
    
    age = datetime.now().year - int(patient[4][:4])
    
    visits_html = ''
    if visits:
        visits_html = '<table><thead><tr><th>Date</th><th>Chief Complaint</th><th>Action</th></tr></thead><tbody>'
        for v in visits:
            visits_html += f'<tr><td>{v[1][:16]}</td><td>{v[2] or "-"}</td><td><a href="/visit/{v[0]}" class="btn btn-primary btn-sm">View</a></td></tr>'
        visits_html += '</tbody></table>'
    else:
        visits_html = '<p style="color:#666;">No visits recorded</p>'
    
    content = f'''
    <div style="display:flex;justify-content:space-between;align-items:center;">
        <h2>👤 {patient[2]} {patient[3]}</h2>
        <a href="/patient/{patient_id}/new_visit" class="btn btn-success">+ New Visit</a>
    </div>
    <div class="card">
        <h3>Patient Information</h3>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;">
            <p><strong>Patient Number:</strong> {patient[1]}</p>
            <p><strong>Gender:</strong> {patient[5]}</p>
            <p><strong>Age:</strong> {age} years</p>
            <p><strong>Date of Birth:</strong> {patient[4]}</p>
            <p><strong>Phone:</strong> {patient[6] or '-'}</p>
            <p><strong>Email:</strong> {patient[7] or '-'}</p>
            <p><strong>Address:</strong> {patient[8] or '-'}</p>
            <p><strong>Emergency Contact:</strong> {patient[9] or '-'}</p>
        </div>
    </div>
    <div class="card">
        <h3>Visit History</h3>
        {visits_html}
    </div>
    '''
    return render_html(f'Patient: {patient[2]} {patient[3]}', content)

@app.route('/patient/<int:patient_id>/new_visit', methods=['GET', 'POST'])
@login_required
def new_visit(patient_id):
    db.cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient = db.cursor.fetchone()
    
    if not patient:
        return redirect('/patients')
    
    # Common chief complaints
    common_complaints = [
        'Fever', 'Cough', 'Headache', 'Abdominal pain', 'Chest pain',
        'Shortness of breath', 'Diarrhea', 'Vomiting', 'Fatigue', 'Weakness',
        'Body aches', 'Sore throat', 'Rash', 'Dizziness', 'Nausea',
        'Back pain', 'Joint pain', 'Loss of appetite', 'Weight loss',
        'Night sweats', 'Difficulty breathing', 'Painful urination',
        'Blood in stool', 'Blood in urine', 'Jaundice', 'Other'
    ]
    
    if request.method == 'POST':
        chief_complaint = request.form.get('chief_complaint')
        other_complaint = request.form.get('other_complaint', '')
        notes = request.form.get('notes', '')
        
        # If "Other" is selected, use the custom complaint
        if chief_complaint == 'Other' and other_complaint:
            chief_complaint = other_complaint
        
        db.cursor.execute('INSERT INTO visits (patient_id, user_id, chief_complaint, notes) VALUES (?, ?, ?, ?)',
                         (patient_id, session['user_id'], chief_complaint, notes))
        db.conn.commit()
        return redirect(f'/visit/{db.cursor.lastrowid}')
    
    complaint_options = ''.join([f'<option value="{c}">{c}</option>' for c in common_complaints])
    
    content = f'''
    <div style="margin-bottom:1rem;">
        <a href="/patient/{patient_id}" class="btn" style="background:#6c757d;color:white;">← Back to Patient</a>
    </div>
    <h2>🏥 New Visit - {patient[2]} {patient[3]}</h2>
    <div class="card">
        <form method="POST" id="visitForm">
            <div class="form-group">
                <label>Chief Complaint *</label>
                <select name="chief_complaint" id="complaintSelect" required onchange="toggleOtherField()">
                    <option value="">-- Select Chief Complaint --</option>
                    {complaint_options}
                </select>
            </div>
            <div class="form-group" id="otherComplaintDiv" style="display:none;">
                <label>Specify Other Complaint</label>
                <input type="text" name="other_complaint" id="otherComplaint" placeholder="Enter complaint details">
            </div>
            <div class="form-group">
                <label>Additional Notes</label>
                <textarea name="notes" rows="5" placeholder="Enter any additional information about the visit..."></textarea>
            </div>
            <button type="submit" class="btn btn-success">Create Visit</button>
            <a href="/patient/{patient_id}" class="btn" style="background:#6c757d;color:white;margin-left:0.5rem;">Cancel</a>
        </form>
    </div>
    <script>
        function toggleOtherField() {{
            const select = document.getElementById('complaintSelect');
            const otherDiv = document.getElementById('otherComplaintDiv');
            const otherInput = document.getElementById('otherComplaint');
            if (select.value === 'Other') {{
                otherDiv.style.display = 'block';
                otherInput.required = true;
            }} else {{
                otherDiv.style.display = 'none';
                otherInput.required = false;
            }}
        }}
    </script>
    '''
    return render_html('New Visit', content)

@app.route('/visit/<int:visit_id>')
@login_required
def visit_detail(visit_id):
    db.cursor.execute('''
        SELECT v.id, v.patient_id, v.user_id, v.visit_date, v.chief_complaint, v.notes,
               p.first_name, p.last_name, p.date_of_birth, p.gender, p.patient_number, p.id
        FROM visits v JOIN patients p ON v.patient_id = p.id WHERE v.id = ?
    ''', (visit_id,))
    visit = db.cursor.fetchone()
    
    if not visit:
        return redirect('/dashboard')
    
    db.cursor.execute('SELECT * FROM symptoms WHERE visit_id = ?', (visit_id,))
    symptoms = db.cursor.fetchall()
    
    db.cursor.execute('SELECT * FROM diagnoses WHERE visit_id = ? ORDER BY confidence DESC', (visit_id,))
    diagnoses = db.cursor.fetchall()
    
    db.cursor.execute('SELECT * FROM visit_prescriptions WHERE visit_id = ?', (visit_id,))
    prescriptions = db.cursor.fetchall()
    
    # visit columns: 0=v.id, 1=v.patient_id, 2=v.user_id, 3=v.visit_date, 4=v.chief_complaint, 5=v.notes,
    #                6=p.first_name, 7=p.last_name, 8=p.date_of_birth, 9=p.gender, 10=p.patient_number, 11=p.id
    
    # Calculate analysis summary
    analysis_summary = ''
    if diagnoses:
        top_diagnosis = diagnoses[0]
        total_diagnoses = len(diagnoses)
        high_confidence = len([d for d in diagnoses if d[3] >= 70])
        
        analysis_summary = f'''
        <div class="card" style="background:linear-gradient(135deg, #667eea 0%, #764ba2 100%);color:white;margin-bottom:1rem;">
            <h3 style="margin:0 0 1rem 0;">🔬 AI Analysis Summary</h3>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;">
                <div>
                    <div style="font-size:0.875rem;opacity:0.9;">Top Diagnosis</div>
                    <div style="font-size:1.25rem;font-weight:bold;margin-top:0.25rem;">{top_diagnosis[2]}</div>
                </div>
                <div>
                    <div style="font-size:0.875rem;opacity:0.9;">Confidence Level</div>
                    <div style="font-size:1.25rem;font-weight:bold;margin-top:0.25rem;">{top_diagnosis[3]:.1f}%</div>
                </div>
                <div>
                    <div style="font-size:0.875rem;opacity:0.9;">Total Conditions Analyzed</div>
                    <div style="font-size:1.25rem;font-weight:bold;margin-top:0.25rem;">{total_diagnoses}</div>
                </div>
                <div>
                    <div style="font-size:0.875rem;opacity:0.9;">High Confidence Results</div>
                    <div style="font-size:1.25rem;font-weight:bold;margin-top:0.25rem;">{high_confidence}</div>
                </div>
            </div>
            <div style="margin-top:1rem;padding:1rem;background:rgba(255,255,255,0.1);border-radius:4px;">
                <strong>🎯 Recommendation:</strong> 
                {'Proceed with treatment plan for ' + top_diagnosis[2] if top_diagnosis[3] >= 70 else 'Consider additional tests for differential diagnosis' if top_diagnosis[3] >= 50 else 'Further clinical evaluation recommended'}
            </div>
        </div>
        '''
    
    symptoms_html = ''
    if symptoms:
        symptoms_html = '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1rem;margin-top:1rem;">'
        for s in symptoms:
            severity_color = '#dc3545' if s[3] >= 8 else '#ffc107' if s[3] >= 5 else '#198754'
            severity_bar = f'<div style="background:#e9ecef;border-radius:4px;height:8px;margin:0.25rem 0;"><div style="background:{severity_color};width:{s[3]*10}%;height:100%;border-radius:4px;"></div></div>'
            
            symptoms_html += f'''
            <div style="background:#f8f9fa;padding:1rem;border-radius:8px;border-left:4px solid {severity_color};">
                <h4 style="margin:0 0 0.5rem 0;font-size:1rem;">{s[2]}</h4>
                <div style="font-size:0.875rem;color:#666;">
                    <div style="margin:0.25rem 0;">
                        <strong>Severity:</strong> {s[3]}/10
                        {severity_bar}
                    </div>
                    <div style="margin:0.25rem 0;">
                        <strong>Duration:</strong> {s[4]} {s[5]}
                    </div>
                </div>
            </div>
            '''
        symptoms_html += '</div>'
    else:
        symptoms_html = '<div class="alert alert-error" style="background:#fff3cd;color:#856404;border-left:4px solid #ffc107;"><strong>⚠️ No symptoms recorded</strong><p style="margin:0.5rem 0;"><a href="/visit/' + str(visit_id) + '/add_symptoms" style="color:#0d6efd;text-decoration:underline;">Click here to add symptoms</a></p></div>'
    
    diagnoses_html = ''
    if diagnoses:
        diagnoses_html = '<div style="margin-top:1rem;">'
        for i, d in enumerate(diagnoses, 1):
            confidence_color = '#198754' if d[3] >= 70 else '#ffc107' if d[3] >= 50 else '#dc3545'
            confidence_bar = f'<div style="background:#e9ecef;border-radius:4px;height:20px;margin:0.5rem 0;"><div style="background:{confidence_color};width:{d[3]}%;height:100%;border-radius:4px;display:flex;align-items:center;padding:0 0.5rem;color:white;font-size:0.875rem;font-weight:bold;">{d[3]:.1f}%</div></div>'
            
            # Check if there's a prescription for this diagnosis
            prescription_for_diagnosis = None
            for p in prescriptions:
                if p[2] == d[2]:  # p[2] is condition name
                    prescription_for_diagnosis = p
                    break
            
            diagnoses_html += f'''
            <div class="card" style="border-left:4px solid {confidence_color};margin-bottom:1.5rem;">
                <div style="display:flex;justify-content:space-between;align-items:start;">
                    <div style="flex:1;">
                        <h4 style="margin:0 0 0.5rem 0;color:{confidence_color};">#{i} {d[2]}</h4>
                        <div style="margin:0.5rem 0;">
                            <strong>Confidence Level:</strong>
                            {confidence_bar}
                        </div>
                        <div style="margin:1rem 0;">
                            <strong>Evidence & Analysis:</strong>
                            <p style="margin:0.5rem 0;color:#666;line-height:1.6;">{d[4]}</p>
                        </div>
                        <div style="margin:0.5rem 0;padding:0.75rem;background:#f8f9fa;border-radius:4px;">
                            <strong>Clinical Interpretation:</strong>
                            <p style="margin:0.5rem 0;font-size:0.9rem;">
                                {'<span style="color:#198754;">●</span> High probability - Strongly consider this diagnosis' if d[3] >= 70 else '<span style="color:#ffc107;">●</span> Moderate probability - Consider as differential diagnosis' if d[3] >= 50 else '<span style="color:#dc3545;">●</span> Low probability - Less likely but not ruled out'}
                            </p>
                        </div>
                    </div>
                    <div style="margin-left:1rem;">
                        {'<span style="color:#198754;font-weight:bold;">✓ Prescription Added</span>' if prescription_for_diagnosis else f'<a href="/visit/{visit_id}/add_prescription/{d[2]}" class="btn btn-success btn-sm">📋 Add Prescription</a>'}
                    </div>
                </div>
            '''
            
            # Display prescription right below this diagnosis if it exists
            if prescription_for_diagnosis:
                diagnoses_html += f'''
                <div style="margin-top:1.5rem;padding-top:1.5rem;border-top:2px dashed #dee2e6;">
                    <h4 style="color:#198754;margin-bottom:1rem;display:flex;align-items:center;">
                        <span style="font-size:1.5rem;margin-right:0.5rem;">💊</span> Treatment Plan for {prescription_for_diagnosis[2]}
                    </h4>
                    
                    <div style="margin-bottom:1.5rem;">
                        <h5 style="color:#198754;margin-bottom:0.75rem;display:flex;align-items:center;">
                            <span style="font-size:1.2rem;margin-right:0.5rem;">💊</span> Prescription & Medication
                        </h5>
                        <div style="background:#f8f9fa;padding:1rem;border-radius:8px;border-left:4px solid #198754;">
                            <pre style="white-space:pre-wrap;font-family:inherit;margin:0;line-height:1.8;">{prescription_for_diagnosis[3] or 'No prescription available'}</pre>
                        </div>
                    </div>
                    
                    <div style="margin-bottom:1.5rem;">
                        <h5 style="color:#0d6efd;margin-bottom:0.75rem;display:flex;align-items:center;">
                            <span style="font-size:1.2rem;margin-right:0.5rem;">📋</span> Medical Advice & Care Instructions
                        </h5>
                        <div style="background:#e7f3ff;padding:1rem;border-radius:8px;border-left:4px solid #0d6efd;">
                            <pre style="white-space:pre-wrap;font-family:inherit;margin:0;line-height:1.8;">{prescription_for_diagnosis[4] or 'No advice available'}</pre>
                        </div>
                    </div>
                    
                    <div style="margin-bottom:1rem;">
                        <h5 style="color:#ffc107;margin-bottom:0.75rem;display:flex;align-items:center;">
                            <span style="font-size:1.2rem;margin-right:0.5rem;">🛡️</span> Prevention & Dietary Recommendations
                        </h5>
                        <div style="background:#fff8e1;padding:1rem;border-radius:8px;border-left:4px solid #ffc107;">
                            <pre style="white-space:pre-wrap;font-family:inherit;margin:0;line-height:1.8;">{prescription_for_diagnosis[5] or 'No prevention advice available'}</pre>
                        </div>
                    </div>
                    
                    <div style="padding:1rem;background:#e8f5e9;border-radius:8px;border:2px dashed #198754;">
                        <p style="margin:0;font-weight:bold;color:#2e7d32;font-size:0.9rem;">
                            ⚠️ Important: Follow all medication instructions carefully. Complete the full course of treatment even if symptoms improve. 
                            Consult your healthcare provider if symptoms worsen or new symptoms appear.
                        </p>
                    </div>
                </div>
                '''
            
            diagnoses_html += '</div>'
        diagnoses_html += '</div>'
    else:
        diagnoses_html = '<div class="alert alert-error" style="background:#fff3cd;color:#856404;border-left:4px solid #ffc107;"><strong>⚠️ No diagnosis available</strong><p style="margin:0.5rem 0;">Please add symptoms and run the AI diagnosis to get results.</p></div>'
    
    content = f'''
    <div style="margin-bottom:1rem;">
        <a href="/patient/{visit[11]}" class="btn" style="background:#6c757d;color:white;">← Back to Patient</a>
    </div>
    <h2>🏥 Visit Details</h2>
    <div class="card">
        <h3>Patient: {visit[6]} {visit[7]} ({visit[10]})</h3>
        <p><strong>Visit Date:</strong> {visit[3]}</p>
        <p><strong>Chief Complaint:</strong> {visit[4] or '-'}</p>
        <p><strong>Notes:</strong> {visit[5] or '-'}</p>
    </div>
    {analysis_summary}
    <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <h3>Symptoms</h3>
            <a href="/visit/{visit_id}/add_symptoms" class="btn btn-primary btn-sm">+ Add Symptoms</a>
        </div>
        {symptoms_html}
    </div>
    <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <h3>Diagnosis & Treatment Plans</h3>
            <form method="POST" action="/visit/{visit_id}/diagnose" style="display:inline;">
                <button type="submit" class="btn btn-success btn-sm">🔍 Run Diagnosis</button>
            </form>
        </div>
        {diagnoses_html}
    </div>
    '''
    return render_html('Visit Details', content)

@app.route('/visit/<int:visit_id>/add_symptoms', methods=['GET', 'POST'])
@login_required
def add_symptoms(visit_id):
    if request.method == 'POST':
        selected = request.form.getlist('symptoms')
        for symptom in selected:
            severity = request.form.get(f'severity_{symptom}', 5)
            duration_val = request.form.get(f'duration_val_{symptom}', 1)
            duration_unit = request.form.get(f'duration_unit_{symptom}', 'days')
            db.cursor.execute('INSERT INTO symptoms (visit_id, name, severity, duration_value, duration_unit) VALUES (?, ?, ?, ?, ?)',
                            (visit_id, symptom, severity, duration_val, duration_unit))
        db.conn.commit()
        return redirect(f'/visit/{visit_id}')
    
    symptoms_list = ['Fever', 'Cough', 'Headache', 'Fatigue', 'Chills', 'Sweating', 'Nausea', 'Vomiting', 
                     'Diarrhea', 'Abdominal pain', 'Chest pain', 'Shortness of breath', 'Muscle pain', 
                     'Joint pain', 'Sore throat', 'Rash', 'Dizziness', 'Weakness', 'Loss of appetite',
                     'Weight loss', 'Night sweats', 'Blood in stool', 'Blood in urine', 'Painful urination',
                     'Frequent urination', 'Watery diarrhea', 'Bloody diarrhea', 'Dehydration', 'Pale skin',
                     'Yellow skin', 'Yellow eyes', 'Dark urine', 'Stiff neck', 'Confusion', 'Seizures']
    
    symptom_cards = ''
    for s in symptoms_list:
        symptom_id = s.replace(' ', '_').replace('/', '_')
        symptom_cards += f'''
        <div class="card" style="margin-bottom:1rem;border-left:4px solid #0d6efd;">
            <div style="display:flex;align-items:start;gap:1rem;">
                <div style="flex:0 0 auto;padding-top:0.5rem;">
                    <input type="checkbox" name="symptoms" value="{s}" id="check_{symptom_id}" 
                           onchange="toggleSymptomDetails('{symptom_id}')" 
                           style="width:20px;height:20px;cursor:pointer;">
                </div>
                <div style="flex:1;">
                    <label for="check_{symptom_id}" style="font-size:1.1rem;font-weight:bold;cursor:pointer;margin-bottom:0.5rem;display:block;">
                        {s}
                    </label>
                    <div id="details_{symptom_id}" style="display:none;margin-top:1rem;padding:1rem;background:#f8f9fa;border-radius:8px;">
                        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:1rem;">
                            <div class="form-group" style="margin:0;">
                                <label style="font-size:0.9rem;margin-bottom:0.25rem;">Intensity (1-10)</label>
                                <input type="number" name="severity_{s}" min="1" max="10" value="5" 
                                       style="padding:0.5rem;border:2px solid #dee2e6;border-radius:4px;">
                                <small style="color:#666;font-size:0.8rem;">1=Mild, 10=Severe</small>
                            </div>
                            <div class="form-group" style="margin:0;">
                                <label style="font-size:0.9rem;margin-bottom:0.25rem;">Duration</label>
                                <input type="number" name="duration_val_{s}" min="1" value="1" 
                                       style="padding:0.5rem;border:2px solid #dee2e6;border-radius:4px;">
                            </div>
                            <div class="form-group" style="margin:0;">
                                <label style="font-size:0.9rem;margin-bottom:0.25rem;">Unit</label>
                                <select name="duration_unit_{s}" style="padding:0.5rem;border:2px solid #dee2e6;border-radius:4px;">
                                    <option value="hours">Hours</option>
                                    <option value="days" selected>Days</option>
                                    <option value="weeks">Weeks</option>
                                    <option value="months">Months</option>
                                </select>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        '''
    
    content = f'''
    <div style="margin-bottom:1rem;">
        <a href="/visit/{visit_id}" class="btn" style="background:#6c757d;color:white;">← Back to Visit</a>
    </div>
    <h2>➕ Add Symptoms</h2>
    <div class="card" style="background:#e7f3ff;border-left:4px solid #0d6efd;">
        <p style="margin:0;"><strong>Instructions:</strong> Check the symptoms the patient is experiencing, then specify the intensity and duration for each selected symptom.</p>
    </div>
    <form method="POST">
        {symptom_cards}
        <div style="margin-top:2rem;position:sticky;bottom:0;background:white;padding:1rem;border-top:2px solid #dee2e6;box-shadow:0 -2px 10px rgba(0,0,0,0.1);">
            <button type="submit" class="btn btn-success" style="padding:0.75rem 2rem;font-size:1.1rem;">💾 Save Symptoms</button>
            <a href="/visit/{visit_id}" class="btn" style="background:#6c757d;color:white;margin-left:0.5rem;padding:0.75rem 2rem;font-size:1.1rem;">Cancel</a>
        </div>
    </form>
    <script>
        function toggleSymptomDetails(symptomId) {{
            const checkbox = document.getElementById('check_' + symptomId);
            const details = document.getElementById('details_' + symptomId);
            if (checkbox.checked) {{
                details.style.display = 'block';
            }} else {{
                details.style.display = 'none';
            }}
        }}
    </script>
    '''
    return render_html('Add Symptoms', content)

@app.route('/visit/<int:visit_id>/diagnose', methods=['POST'])
@login_required
def diagnose(visit_id):
    db.cursor.execute('''
        SELECT v.id, v.patient_id, v.user_id, v.visit_date, v.chief_complaint, v.notes, 
               p.date_of_birth, p.gender
        FROM visits v JOIN patients p ON v.patient_id = p.id WHERE v.id = ?
    ''', (visit_id,))
    visit = db.cursor.fetchone()
    
    if visit:
        db.cursor.execute('SELECT name FROM symptoms WHERE visit_id = ?', (visit_id,))
        symptoms = [row[0] for row in db.cursor.fetchall()]
        
        if symptoms:
            # visit columns: 0=id, 1=patient_id, 2=user_id, 3=visit_date, 4=chief_complaint, 5=notes, 6=date_of_birth, 7=gender
            dob = datetime.strptime(visit[6], '%Y-%m-%d')
            age = (datetime.now() - dob).days // 365
            gender = visit[7]
            
            results = diagnosis_engine.analyze_symptoms(symptoms, age, gender)
            
            for result in results[:5]:
                db.cursor.execute('INSERT INTO diagnoses (visit_id, condition, confidence, evidence) VALUES (?, ?, ?, ?)',
                                (visit_id, result['condition'], result['confidence'], result['evidence']))
            db.conn.commit()
    
    return redirect(f'/visit/{visit_id}')

@app.route('/visit/<int:visit_id>/add_prescription/<condition>')
@login_required
def add_prescription(visit_id, condition):
    prescription_data = diagnosis_engine.get_prescription_advice(condition)
    
    db.cursor.execute('''
        INSERT INTO visit_prescriptions (visit_id, condition, prescription, advice, prevention)
        VALUES (?, ?, ?, ?, ?)
    ''', (visit_id, condition, prescription_data['prescription'], 
          prescription_data['advice'], prescription_data['prevention']))
    db.conn.commit()
    
    return redirect(f'/visit/{visit_id}')

@app.route('/reports')
@login_required
def reports():
    db.cursor.execute('''
        SELECT condition, COUNT(*) as count FROM diagnoses
        WHERE confirmed = 1 GROUP BY condition ORDER BY count DESC LIMIT 10
    ''')
    disease_stats = db.cursor.fetchall()
    
    stats_html = '<table><thead><tr><th>Disease</th><th>Confirmed Cases</th><th>Percentage</th></tr></thead><tbody>'
    total_cases = sum(stat[1] for stat in disease_stats) if disease_stats else 0
    
    if disease_stats:
        for stat in disease_stats:
            percentage = (stat[1] / total_cases * 100) if total_cases > 0 else 0
            stats_html += f'''<tr>
                <td><strong>{stat[0]}</strong></td>
                <td>{stat[1]}</td>
                <td>
                    <div style="display:flex;align-items:center;gap:0.5rem;">
                        <div style="flex:1;background:#e9ecef;border-radius:4px;height:8px;">
                            <div style="background:#0d6efd;width:{percentage}%;height:100%;border-radius:4px;"></div>
                        </div>
                        <span style="min-width:50px;text-align:right;">{percentage:.1f}%</span>
                    </div>
                </td>
            </tr>'''
        stats_html += '</tbody></table>'
    else:
        stats_html = '<p style="text-align:center;color:#6c757d;padding:2rem;">No diagnosis data available</p>'
    
    content = f'''
    <h1 class="page-title">📊 Reports & Statistics</h1>
    
    <div class="card">
        <div class="card-header">
            <h3>Top Diagnosed Diseases</h3>
        </div>
        {stats_html}
    </div>
    
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-top:1.5rem;">
        <div class="card">
            <div class="card-header">
                <h3>📈 System Overview</h3>
            </div>
            <div style="padding:1rem 0;">
                <p style="margin-bottom:1rem;"><strong>Total Confirmed Diagnoses:</strong> {total_cases}</p>
                <p style="margin-bottom:1rem;"><strong>Regional Focus:</strong> Nyanza Province, Kenya</p>
                <p style="margin-bottom:0;color:#6c757d;"><em>Data reflects confirmed diagnoses in the system</em></p>
            </div>
        </div>
        
        <div class="card">
            <div class="card-header">
                <h3>ℹ️ Report Information</h3>
            </div>
            <div style="padding:1rem 0;">
                <p style="margin-bottom:1rem;">Reports show confirmed diagnoses only</p>
                <p style="margin-bottom:1rem;">AI confidence levels are factored into diagnosis accuracy</p>
                <p style="margin-bottom:0;">Regional disease patterns are considered in analysis</p>
            </div>
        </div>
    </div>
    '''
    return render_html('Reports - SMART DOCTOR', content, active_page='reports')

if __name__ == '__main__':
    print("🏥 Starting SMART DOCTOR Flask Application...")
    print("📍 Access the application at: http://localhost:5000")
    print("👤 Demo login - username: admin, password: password")
    app.run(debug=True, host='0.0.0.0', port=5000)
