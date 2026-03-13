# ⚡ Quick Start: Deploy to PythonAnywhere

## 5-Minute Deployment Guide

### 1️⃣ Create Account (2 minutes)
- Go to: https://www.pythonanywhere.com
- Click "Pricing & signup" → "Create a Beginner account"
- Sign up (it's FREE!)
- Verify your email

### 2️⃣ Clone Repository (1 minute)
Open Bash console and run:
```bash
git clone https://github.com/joshuaochieng190-byte/smart_doctor.git
cd smart_doctor
```

### 3️⃣ Setup Environment (1 minute)
```bash
mkvirtualenv smart_doctor --python=python3.10
pip install -r requirements.txt
```

### 4️⃣ Initialize Database (30 seconds)
```bash
python3 << EOF
from main import Database
db = Database()
print("Database ready!")
EOF
```

### 5️⃣ Create Web App (1 minute)
1. Go to "Web" tab
2. Click "Add a new web app"
3. Choose "Manual configuration" → Python 3.10

### 6️⃣ Configure (2 minutes)

**Source code**: `/home/YOUR_USERNAME/smart_doctor`

**WSGI file** - Click and replace content with:
```python
import sys
project_home = '/home/YOUR_USERNAME/smart_doctor'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from flask_app import app as application
```

**Virtualenv**: `/home/YOUR_USERNAME/.virtualenvs/smart_doctor`

**Static files**: 
- URL: `/static/`
- Directory: `/home/YOUR_USERNAME/smart_doctor/static`

### 7️⃣ Launch! (10 seconds)
Click the big green "Reload" button

### 8️⃣ Test
Visit: `https://YOUR_USERNAME.pythonanywhere.com`
Login: `admin` / `password`

## ✅ Done!

Your app is now live and accessible worldwide!

## 🔐 Important: Change Password

```bash
cd ~/smart_doctor
python3
```

Then:
```python
from main import Database
import hashlib
db = Database()
new_password = "YOUR_SECURE_PASSWORD"
password_hash = hashlib.sha256(new_password.encode()).hexdigest()
db.cursor.execute("UPDATE users SET password_hash = ? WHERE username = 'admin'", (password_hash,))
db.conn.commit()
print("Password changed!")
exit()
```

## 🔄 Update Your App

When you make changes:
```bash
cd ~/smart_doctor
git pull origin main
# Then click Reload in Web tab
```

## 📞 Need Help?

See full guide: `PYTHONANYWHERE_DEPLOYMENT_GUIDE.md`

---

**Total Time: ~7 minutes** ⏱️
