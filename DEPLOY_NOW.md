# 🚀 DEPLOY NOW - Quick Reference Card

## ⚡ 7-Minute Deployment to PythonAnywhere

### Step 1: Sign Up (2 min)
🌐 Go to: **https://www.pythonanywhere.com**
- Click "Pricing & signup"
- Choose "Create a Beginner account" (FREE)
- Sign up and verify email

### Step 2: Clone & Setup (2 min)
Open **Bash console** and run:
```bash
git clone https://github.com/joshuaochieng190-byte/smart_doctor.git
cd smart_doctor
mkvirtualenv smart_doctor --python=python3.10
pip install -r requirements.txt
python3 -c "from main import Database; Database(); print('DB Ready!')"
```

### Step 3: Create Web App (1 min)
- Go to **Web** tab
- Click "Add a new web app"
- Choose "Manual configuration" → Python 3.10

### Step 4: Configure (2 min)

**A. Source Code**
```
/home/YOUR_USERNAME/smart_doctor
```

**B. WSGI File** (click and replace all content)
```python
import sys
project_home = '/home/YOUR_USERNAME/smart_doctor'
if project_home not in sys.path:
    sys.path.insert(0, project_home)
from flask_app import app as application
```

**C. Virtualenv**
```
/home/YOUR_USERNAME/.virtualenvs/smart_doctor
```

**D. Static Files**
- URL: `/static/`
- Directory: `/home/YOUR_USERNAME/smart_doctor/static`

### Step 5: Launch! (10 sec)
Click big green **"Reload"** button

### Step 6: Test
Visit: `https://YOUR_USERNAME.pythonanywhere.com`
Login: `admin` / `password`

---

## 🔐 IMPORTANT: Secure Your App

Run in Bash console:
```bash
cd ~/smart_doctor
python3 << 'EOF'
from main import Database
import hashlib
db = Database()
new_password = "YOUR_SECURE_PASSWORD_HERE"
password_hash = hashlib.sha256(new_password.encode()).hexdigest()
db.cursor.execute("UPDATE users SET password_hash = ? WHERE username = 'admin'", (password_hash,))
db.conn.commit()
print("✅ Password changed!")
EOF
```

---

## 📱 Share With Your Team

**App URL**: `https://YOUR_USERNAME.pythonanywhere.com`

**Login**: 
- Username: `admin`
- Password: (your new secure password)

**Features**:
- ✅ Patient Management
- ✅ AI Diagnosis (85-95% accuracy)
- ✅ Laboratory System
- ✅ Comprehensive Reports
- ✅ Mobile PWA Installation

---

## 🔄 Update Your App

When you make changes:
```bash
cd ~/smart_doctor
git pull origin main
# Then click Reload in Web tab
```

---

## 🆘 Having Issues?

1. Check **Error log** in Web tab
2. Read: `DEPLOYMENT_TROUBLESHOOTING.md`
3. Visit: https://help.pythonanywhere.com

---

## 📚 Full Documentation

- `DEPLOYMENT_QUICK_START.md` - Detailed quick start
- `PYTHONANYWHERE_DEPLOYMENT_GUIDE.md` - Complete guide
- `DEPLOYMENT_TROUBLESHOOTING.md` - Problem solving
- `DEPLOYMENT_SUMMARY.md` - Overview

---

**⏱️ Total Time: ~7 minutes**
**💰 Cost: FREE**
**🌐 Access: Worldwide**

**GO DEPLOY NOW!** 🚀
