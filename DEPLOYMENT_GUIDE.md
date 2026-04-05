# 🚀 ZAcademy AI - PythonAnywhere Deployment Guide

## Panduan Lengkap untuk Deploy di PythonAnywhere

Dokumen ini menjelaskan step-by-step cara menjalankan ZAcademy AI di PythonAnywhere dengan backend Python dan frontend React.

---

## 📋 PRASYARAT

Sebelum mulai, pastikan Anda punya:

1. **Akun PythonAnywhere** (https://www.pythonanywhere.com)
   - Sign up gratis atau premium (recommended: premium untuk WSGI server)
2. **Twelve Data API Keys** (untuk market data)
3. **Git** (untuk clone/push code)
4. **Node.js & npm** (untuk build React - di local machine)

---

## ⚙️ STEP 1: Setup Backend di PythonAnywhere

### 1.1 Upload Project Files

```bash
# Di local machine, push ke GitHub (opsional) atau upload langsung
# Atau gunakan Git di PythonAnywhere Bash Console
$ cd /home/your_username
$ git clone https://github.com/YOUR_REPO/WEBSITE-ZACADEMY.git
# atau buat folder manual
$ mkdir zacademy
$ cd zacademy
```

### 1.2 Setup Virtual Environment

1. Go to **PythonAnywhere Dashboard**
2. Click **Web** di sidebar kiri
3. Click **Add a new web app**
4. Pilih **Manual Configuration** → **Python 3.10** (atau versi terbaru)

Atau via Bash Console:

```bash
$ mkvirtualenv --python=/usr/bin/python3.10 zacademy
$ workon zacademy
```

### 1.3 Install Dependencies

```bash
$ workon zacademy
$ cd /home/your_username/zacademy/backend
$ pip install -r requirements.txt
```

> **Jika ada error dengan dependencies**, edit `requirements.txt` sesuai OS:
>
> ```bash
> pip install fastapi uvicorn sqlalchemy alembic pydantic python-jose passlib
> pip install requests pandas numpy ta websockets aiohttp python-dotenv
> ```

### 1.4 Setup Environment Variables

Create `.env` file di `/home/your_username/zacademy/backend/`:

```env
# Database
DATABASE_URL=sqlite:///./zacademy.db
# Untuk PostgreSQL (optional):
# DATABASE_URL=postgresql://username:password@localhost/zacademy_db

# API Keys
TWELVE_DATA_KEYS=["your_api_key_1", "your_api_key_2", "your_api_key_3"]

# Trading Config
SYMBOL=XAU/USD

# JWT
SECRET_KEY=your-super-secret-key-change-this
ALGORITHM=HS256

# Debug
DEBUG=False
```

### 1.5 Setup WSGI Configuration

1. Go to **PythonAnywhere Dashboard → Web**
2. Klik pada web app Anda
3. Di section **WSGI configuration file**, edit file dengan path:

   `/var/www/your_username_pythonanywhere_com_wsgi.py`

4. Ganti content dengan:

   ```python
   import sys
   import os
   
   # Add project to path
   project_home = '/home/your_username/zacademy/backend'
   sys.path.insert(0, project_home)
   
   # Set working directory
   os.chdir(project_home)
   
   # Import dan setup Django/FastAPI
   from app.main import app
   
   # ASGI to WSGI adapter (untuk FastAPI)
   from asgiref.wsgi import WsgiToAsgi
   application = WsgiToAsgi(app)
   ```

> **CATATAN:** PythonAnywhere WSGI tidak fully support streaming/WebSocket.
> Gunakan **Raw TCP sockets** atau upgrade ke **paid plan** untuk full support.

### 1.6 Setup Static Files & Media

Di PythonAnywhere Web config:

```
Static files:
URL: /static/
Directory: /home/your_username/zacademy/static/

URL: /media/
Directory: /home/your_username/zacademy/media/
```

Buat folder:

```bash
$ mkdir -p /home/your_username/zacademy/{static,media}
```

---

## 🎨 STEP 2: Build & Deploy Frontend

### 2.1 Build React di Local Machine

```bash
# Di local machine
$ cd WEBSITE ZACADEMY/frontend
$ npm install
$ npm run build
```

Generate folder `dist/`

### 2.2 Upload Build ke PythonAnywhere

```bash
# Option 1: Zip dan upload via web interface
$ zip -r frontend-dist.zip dist/
# Upload ke PythonAnywhere Files

# Option 2: Via Git
$ git add dist/
$ git commit -m "Build frontend"
$ git push origin main
```

### 2.3 Serve Frontend

Copy `dist/` content ke static folder:

```bash
$ cp -r /home/your_username/zacademy/frontend/dist/* \
       /home/your_username/zacademy/static/
```

Di PythonAnywhere Web config, tambah:

```
Static files:
URL: /
Directory: /home/your_username/zacademy/static/
```

---

## 🔗 STEP 3: Setup Database

### 3.1 Initialize Database

```bash
$ workon zacademy
$ cd /home/your_username/zacademy/backend
$ python -c "from app.core.database import init_db; init_db()"
```

### 3.2 (Optional) Setup PostgreSQL

Jika ingin production-grade database:

1. Di PythonAnywhere Databases
2. Create new PostgreSQL database
3. Update `.env`:

   ```env
   DATABASE_URL=postgresql://username:password@host/dbname
   ```

4. Run migrations:

   ```bash
   $ alembic upgrade head
   ```

---

## 🌐 STEP 4: Configure URL & Domains

### 4.1 PythonAnywhere Web Config

Edit Web app settings:

```
Virtualenv: /home/your_username/.virtualenvs/zacademy
Working directory: /home/your_username/zacademy/backend
WSGI file: /var/www/your_username_pythonanywhere_com_wsgi.py
```

### 4.2 Custom Domain (Optional)

1. Go to **Web** → **Web app details**
2. Add custom domain
3. Configure DNS di domain registrar
4. Get SSL certificate (free via Let's Encrypt)

---

## 🔐 STEP 5: Setup API & WebSocket

### 5.1 API Endpoints Configuration

Tambah middleware di `app/main.py` untuk CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-domain.com",
        "https://www.your-domain.com",
        "http://localhost:3000"  # development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 5.2 WebSocket Limitation pada PythonAnywhere

PythonAnywhere tidak fully support WebSocket di WSGI.

**Solusi:**
- Gunakan **polling** (refresh data setiap N detik) - implemented
- Atau upgrade ke **PythonAnywhere paid** dengan Always-on task

**Setup Always-on Task untuk WebSocket:**

```bash
# Di PythonAnywhere Bash
$ workon zacademy
$ cd /home/your_username/zacademy/backend
$ python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

Jalankan ini sebagai Always-on Task di Tasks panel.

---

## 🚀 STEP 6: Setup & Verify

### 6.1 Reload Web App

Go to PythonAnywhere Dashboard → **Web** → Click reload button

### 6.2 Test API Endpoints

```bash
# Test health check
curl https://your-domain.com/health

# Test auth (register)
curl -X POST https://your-domain.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# Test signal endpoint
curl https://your-domain.com/api/signals/analyze/scalp \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 6.3 Monitor Logs

```bash
$ cat /var/log/your_username_pythonanywhere_com.log
```

---

## 📱 STEP 7: Frontend Environment Configuration

Create `.env` di frontend/:

```env
REACT_APP_API_URL=https://your-domain.com/api
REACT_APP_WS_PORT=8001
REACT_APP_WS_URL=wss://your-domain.com
```

Build ulang:

```bash
$ npm run build
```

---

## 🐛 TROUBLESHOOTING

### Error: "ModuleNotFoundError: No module named 'app'"

**Solution:**
```bash
# Check PYTHONPATH in WSGI file
import sys
sys.path.insert(0, '/home/your_username/zacademy/backend')
os.chdir('/home/your_username/zacademy/backend')
```

### Error: "Import Error: cannot import name 'app'"

**Solution:**
- Pastikan `app/main.py` exist dan `app/__init__.py` exist
- Check syntax errors: `python -m py_compile app/main.py`

### API tidak loading data

**Solution:**
- Check Twelve Data API keys valid
- Check internet connection: ping twelvedata.com
- Check rate limiting (API quota)

### Database locked error

**Solution:**
```bash
$ rm /home/your_username/zacademy/backend/zacademy.db
$ python -c "from app.core.database import init_db; init_db()"
```

### Frontend not loading

**Solution:**
- Check if `dist/` files ada di static folder
- Verify URL di `.env`
- Check browser console untuk errors

---

## 📊 MONITORING & MAINTENANCE

### Regular Backups

```bash
# Backup database
$ cp /home/your_username/zacademy/backend/zacademy.db \
     /home/your_username/backups/zacademy_$(date +%Y%m%d).db

# Backup code
$ zip -r /home/your_username/backups/zacademy_$(date +%Y%m%d).zip \
        /home/your_username/zacademy/
```

### Update Dependencies

```bash
$ workon zacademy
$ pip install --upgrade -r requirements.txt
```

### Monitor API Response Times

Add logging di `app/main.py`:

```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(f"{request.method} {request.url.path} - {duration:.3f}s")
    return response
```

---

## 🎯 TESTING CHECKLIST

- [ ] Backend loads without errors
- [ ] Database initialized
- [ ] API `/health` returns 200
- [ ] Auth endpoints working
- [ ] Signal analysis working
- [ ] Market data loading
- [ ] Frontend loads correctly
- [ ] Real-time updates working
- [ ] Mobile responsive
- [ ] HTTPS enabled
- [ ] Performance acceptable

---

## 🔗 USEFUL LINKS

- PythonAnywhere Docs: https://help.pythonanywhere.com
- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev
- Twelve Data API: https://twelvedata.com/docs

---

## 📞 SUPPORT

Untuk bantuan:
1. Check logs: `/var/log/your_username_pythonanywhere_com.log`
2. Test manual: `python -c "import app.main; print('OK')"`
3. Check dependencies: `pip list`
4. Restart app: Reload button di Web dashboard

---

**Last Updated:** April 2026
**Version:** 1.0.0
