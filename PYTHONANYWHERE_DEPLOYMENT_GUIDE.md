# 🚀 PythonAnywhere Deployment Guide for SMART DOCTOR

## Overview

This guide will help you deploy SMART DOCTOR to PythonAnywhere, making it accessible online from anywhere in the world.

## 📋 Prerequisites

1. **PythonAnywhere Account**
   - Go to: https://www.pythonanywhere.com
   - Sign up for a free account (or paid if you need more resources)
   - Free account includes: 512MB storage, 1 web app, HTTPS

2. **GitHub Repository**
   - Your code is already on GitHub: https://github.com/joshuaochieng190-byte/smart_doctor.git
   - Make sure all latest changes are pushed

## 🔧 Step-by-Step Deployment

### Step 1: Create PythonAnywhere Account

1. Go to https://www.pythonanywhere.com
2. Click "Pricing & signup"
3. Choose "Create a Beginner account" (Free)
4. Fill in your details:
   - Username: Choose your username (e.g., `joshuaochieng`)
   - Email: Your email address
   - Password: Create a strong password
5. Verify your email

### Step 2: Open Bash Console

1. Log in to PythonAnywhere
2. Click on "Consoles" tab
3. Click "Bash" to open a new bash console
4. You'll see a terminal like this:
   ```
   ~$
   ```

### Step 3: Clone Your Repository

In the bash console, run these commands:

```bash
# Clone your repository
git clone https://github.com/joshuaochieng190-byte/smart_doctor.git

# Navigate to the project directory
cd smart_doctor

# List files to confirm
ls -la
```

You should see all your project files.

### Step 4: Create Virtual Environment

```bash
# Create virtual environment
mkvirtualenv smart_doctor --python=python3.10

# The virtual environment will be automatically activated
# You'll see (smart_doctor) in your prompt
```

### Step 5: Install Dependencies

```bash
# Make sure you're in the project directory
cd ~/smart_doctor

# Install required packages
pip install -r requirements.txt

# Verify installation
pip list
```

You should see Flask and Werkzeug installed.

### Step 6: Initialize Database

```bash
# Run Python to initialize the database
python3 << EOF
from main import Database
db = Database()
print("Database initialized successfully!")
EOF
```

This creates the `smart_doctor.db` file with all tables.

### Step 7: Create Web App

1. Go to the "Web" tab in PythonAnywhere
2. Click "Add a new web app"
3. Click "Next" (for free domain)
4. Choose "Manual configuration"
5. Select "Python 3.10"
6. Click "Next"

### Step 8: Configure Web App

On the Web tab, you'll see your web app configuration:

#### A. Set Source Code Directory

1. Find "Code" section
2. Click on "Source code" link
3. Enter: `/home/YOUR_USERNAME/smart_doctor`
4. Replace `YOUR_USERNAME` with your actual PythonAnywhere username

#### B. Set Working Directory

1. Find "Working directory"
2. Enter: `/home/YOUR_USERNAME/smart_doctor`

#### C. Configure WSGI File

1. Find "Code" section
2. Click on the WSGI configuration file link (e.g., `/var/www/YOUR_USERNAME_pythonanywhere_com_wsgi.py`)
3. Delete all existing content
4. Replace with this code:

```python
import sys
import os

# Add your project directory to the sys.path
project_home = '/home/YOUR_USERNAME/smart_doctor'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set environment variable for database path
os.environ['DATABASE_PATH'] = '/home/YOUR_USERNAME/smart_doctor/smart_doctor.db'

# Import Flask app
from flask_app import app as application

# This is required for PythonAnywhere
if __name__ == "__main__":
    application.run()
```

5. Replace `YOUR_USERNAME` with your actual username (2 places)
6. Click "Save"

#### D. Configure Virtual Environment

1. Find "Virtualenv" section
2. Click "Enter path to a virtualenv"
3. Enter: `/home/YOUR_USERNAME/.virtualenvs/smart_doctor`
4. Replace `YOUR_USERNAME` with your actual username

#### E. Configure Static Files

1. Find "Static files" section
2. Click "Enter URL" and "Enter path"
3. Add these mappings:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/YOUR_USERNAME/smart_doctor/static` |

Replace `YOUR_USERNAME` with your actual username.

### Step 9: Reload Web App

1. Scroll to the top of the Web tab
2. Click the big green "Reload" button
3. Wait for the reload to complete

### Step 10: Test Your Deployment

1. Find your web app URL at the top (e.g., `https://YOUR_USERNAME.pythonanywhere.com`)
2. Click on it to open your app
3. You should see the SMART DOCTOR login page
4. Login with: `admin` / `password`

## 🔐 Security Configuration

### Change Secret Key

1. Open bash console
2. Edit flask_app.py:

```bash
cd ~/smart_doctor
nano flask_app.py
```

3. Find this line:
```python
app.secret_key = 'your-secret-key-here-change-in-production'
```

4. Change it to a random string:
```python
app.secret_key = 'your-very-long-random-secret-key-here-make-it-unique'
```

5. Save: Press `Ctrl+X`, then `Y`, then `Enter`
6. Reload web app

### Change Default Password

1. Open bash console
2. Run Python:

```bash
cd ~/smart_doctor
python3
```

3. Change admin password:

```python
from main import Database
import hashlib

db = Database()
new_password = "YOUR_NEW_SECURE_PASSWORD"
password_hash = hashlib.sha256(new_password.encode()).hexdigest()

db.cursor.execute("UPDATE users SET password_hash = ? WHERE username = 'admin'", (password_hash,))
db.conn.commit()
print("Password updated successfully!")
exit()
```

4. Replace `YOUR_NEW_SECURE_PASSWORD` with your actual password

## 📁 File Structure on PythonAnywhere

```
/home/YOUR_USERNAME/
└── smart_doctor/
    ├── flask_app.py          # Main Flask application
    ├── main.py               # Database and DiagnosisEngine
    ├── lab_system.py         # Laboratory system
    ├── performance_optimizer.py  # Performance optimization
    ├── wsgi.py               # WSGI configuration
    ├── requirements.txt      # Python dependencies
    ├── smart_doctor.db       # SQLite database
    ├── static/               # Static files (CSS, JS, images)
    │   ├── icon.svg
    │   ├── manifest.json
    │   ├── medical-bg.svg
    │   └── service-worker.js
    └── .git/                 # Git repository
```

## 🔄 Updating Your Deployment

When you make changes to your code:

### Method 1: Git Pull (Recommended)

1. Push changes to GitHub from your local machine
2. Open bash console on PythonAnywhere
3. Run:

```bash
cd ~/smart_doctor
git pull origin main
```

4. Go to Web tab and click "Reload"

### Method 2: Direct Edit

1. Go to "Files" tab in PythonAnywhere
2. Navigate to your file
3. Click "Edit"
4. Make changes
5. Save
6. Go to Web tab and click "Reload"

## 🐛 Troubleshooting

### Error: "Something went wrong"

1. Check error log:
   - Go to Web tab
   - Click on "Error log" link
   - Look for error messages

2. Common issues:
   - Wrong file paths (check username)
   - Missing dependencies (reinstall requirements)
   - Database not initialized (run initialization)

### Error: "Module not found"

```bash
# Reinstall dependencies
cd ~/smart_doctor
pip install -r requirements.txt

# Reload web app
```

### Error: "Database locked"

```bash
# Restart web app
# Go to Web tab → Click Reload
```

### Static Files Not Loading

1. Check static files mapping in Web tab
2. Verify paths are correct
3. Reload web app

### App Not Updating

1. Make sure you saved changes
2. Click "Reload" button (not just refresh browser)
3. Clear browser cache (Ctrl+Shift+R)

## 📊 Monitoring Your App

### View Logs

1. **Error Log**: Shows Python errors
   - Web tab → Error log link
   
2. **Server Log**: Shows HTTP requests
   - Web tab → Server log link

3. **Access Log**: Shows all requests
   - Web tab → Access log link

### Check Resource Usage

1. Go to "Account" tab
2. View CPU usage
3. Monitor disk space
4. Check bandwidth

## 🎯 Performance Tips

### Free Account Limits

- **CPU seconds**: 100 seconds/day
- **Disk space**: 512 MB
- **Bandwidth**: Limited
- **Always-on**: Not available (app sleeps after inactivity)

### Optimization Tips

1. **Database**: Already optimized with indexes
2. **Caching**: Already implemented
3. **Static files**: Served efficiently
4. **Queries**: Optimized with indexes

### Upgrade Options

If you need more resources:
- **Hacker Plan**: $5/month - More CPU, always-on
- **Web Developer**: $12/month - More resources
- **Custom domains**: Available on paid plans

## 🌐 Custom Domain (Optional)

If you have a custom domain:

1. Go to Web tab
2. Find "Domain" section
3. Click "Add a new domain"
4. Follow instructions to configure DNS

## 📱 Mobile Access

Your app is automatically mobile-friendly:
- Responsive design
- PWA installable
- Touch-optimized
- Works on all devices

## 🔒 HTTPS

PythonAnywhere provides free HTTPS:
- Automatic SSL certificate
- Secure connections
- No configuration needed

## 📧 Email Notifications (Future)

To add email notifications:

1. Configure email settings in flask_app.py
2. Use PythonAnywhere's email settings
3. Follow PythonAnywhere email documentation

## 🎓 Best Practices

### Regular Backups

```bash
# Backup database
cd ~/smart_doctor
cp smart_doctor.db smart_doctor_backup_$(date +%Y%m%d).db

# Download backup
# Go to Files tab → Download file
```

### Monitor Errors

- Check error logs daily
- Fix issues promptly
- Update code regularly

### Security

- Change default passwords
- Use strong secret key
- Keep dependencies updated
- Monitor access logs

## 📞 Support

### PythonAnywhere Help

- Help pages: https://help.pythonanywhere.com
- Forums: https://www.pythonanywhere.com/forums/
- Email: support@pythonanywhere.com

### SMART DOCTOR Issues

- Check documentation files
- Review error logs
- Test locally first
- Contact system administrator

## ✅ Deployment Checklist

- [ ] PythonAnywhere account created
- [ ] Repository cloned
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Database initialized
- [ ] Web app created
- [ ] WSGI file configured
- [ ] Virtual environment set
- [ ] Static files mapped
- [ ] Web app reloaded
- [ ] App tested and working
- [ ] Secret key changed
- [ ] Admin password changed
- [ ] Backup created

## 🎉 Success!

Your SMART DOCTOR application is now live and accessible from anywhere!

**Your App URL**: `https://YOUR_USERNAME.pythonanywhere.com`

Share this URL with:
- Hospital staff
- Doctors
- Lab personnel
- Administrators

---

**🏥 SMART DOCTOR - Deployed on PythonAnywhere**  
*Accessible anywhere, anytime, from any device*

*Last Updated: March 4, 2026*
