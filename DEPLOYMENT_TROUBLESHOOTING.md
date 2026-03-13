# 🔧 PythonAnywhere Deployment Troubleshooting

## Common Issues and Solutions

### Issue 1: "Something went wrong :("

**Symptoms**: White page with error message

**Solution**:
1. Check error log:
   - Web tab → Click "Error log"
   - Look for the actual error message

2. Common causes:
   - Wrong file paths
   - Missing dependencies
   - Import errors

**Fix**:
```bash
cd ~/smart_doctor
pip install -r requirements.txt
# Then reload web app
```

### Issue 2: "ImportError: No module named 'flask_app'"

**Cause**: WSGI file can't find your app

**Solution**:
1. Check WSGI file paths
2. Make sure username is correct
3. Verify source code directory

**Fix WSGI file**:
```python
import sys
project_home = '/home/YOUR_USERNAME/smart_doctor'  # CHECK THIS!
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from flask_app import app as application
```

### Issue 3: "Database is locked"

**Cause**: Multiple processes accessing database

**Solution**:
1. Go to Web tab
2. Click "Reload" button
3. Wait 10 seconds
4. Try again

### Issue 4: Static Files Not Loading (No CSS/Images)

**Symptoms**: Plain HTML, no styling

**Solution**:
1. Check static files mapping in Web tab
2. Verify path: `/home/YOUR_USERNAME/smart_doctor/static`
3. Make sure URL is: `/static/`
4. Reload web app

### Issue 5: "502 Bad Gateway"

**Cause**: App crashed or not responding

**Solution**:
1. Check error log for Python errors
2. Fix any code errors
3. Reload web app

**Common fixes**:
```bash
# Reinstall dependencies
cd ~/smart_doctor
pip install --upgrade -r requirements.txt

# Check Python version
python3 --version  # Should be 3.10

# Reload app from Web tab
```

### Issue 6: Changes Not Appearing

**Cause**: Forgot to reload or browser cache

**Solution**:
1. Save your changes
2. Go to Web tab
3. Click "Reload" button (not just browser refresh!)
4. Clear browser cache: Ctrl+Shift+R

### Issue 7: "Permission denied"

**Cause**: File permissions issue

**Solution**:
```bash
cd ~/smart_doctor
chmod 644 *.py
chmod 755 static/
```

### Issue 8: Virtual Environment Not Working

**Symptoms**: Packages not found

**Solution**:
```bash
# Recreate virtual environment
mkvirtualenv smart_doctor --python=python3.10

# Reinstall packages
cd ~/smart_doctor
pip install -r requirements.txt

# Update virtualenv path in Web tab
# Path: /home/YOUR_USERNAME/.virtualenvs/smart_doctor
```

### Issue 9: Database Not Initialized

**Symptoms**: "No such table" errors

**Solution**:
```bash
cd ~/smart_doctor
python3 << EOF
from main import Database
db = Database()
print("Database initialized!")
EOF
```

### Issue 10: App Sleeps (Free Account)

**Symptoms**: First load is slow

**Explanation**: Free accounts sleep after inactivity

**Solutions**:
- Wait 10-20 seconds for first load
- Upgrade to paid account for always-on
- Use a ping service (not recommended for free tier)

## 🔍 Debugging Steps

### Step 1: Check Error Log
```
Web tab → Error log → Look for red error messages
```

### Step 2: Check Server Log
```
Web tab → Server log → Look for HTTP errors
```

### Step 3: Test Locally
```bash
# On your local machine
python flask_app.py
# If it works locally, issue is with deployment
```

### Step 4: Verify Files
```bash
cd ~/smart_doctor
ls -la
# Make sure all files are present
```

### Step 5: Test Imports
```bash
cd ~/smart_doctor
python3
>>> from flask_app import app
>>> print("Success!")
```

## 📋 Verification Checklist

- [ ] Username correct in all paths
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] Database file exists
- [ ] WSGI file configured correctly
- [ ] Static files mapped
- [ ] Web app reloaded
- [ ] Error log checked

## 🆘 Still Having Issues?

### Get Help

1. **PythonAnywhere Forums**
   - https://www.pythonanywhere.com/forums/
   - Search for similar issues
   - Post your error log

2. **PythonAnywhere Help**
   - https://help.pythonanywhere.com
   - Comprehensive documentation
   - Step-by-step guides

3. **Email Support**
   - support@pythonanywhere.com
   - Include error log
   - Describe what you tried

### Provide This Information

When asking for help, include:
- Your username
- Error log content
- What you were trying to do
- What you've already tried
- Screenshots if helpful

## 💡 Pro Tips

### Tip 1: Always Check Error Log First
Most issues show clear error messages in the error log.

### Tip 2: Reload After Every Change
Changes don't apply until you click "Reload".

### Tip 3: Use Bash Console for Testing
Test commands in bash before adding to code.

### Tip 4: Keep Local Copy
Always have a working local version to compare.

### Tip 5: Git Commit Often
Commit working versions so you can roll back if needed.

## 🔄 Reset and Start Over

If everything is broken:

```bash
# Backup database
cd ~/smart_doctor
cp smart_doctor.db ~/smart_doctor_backup.db

# Delete and reclone
cd ~
rm -rf smart_doctor
git clone https://github.com/joshuaochieng190-byte/smart_doctor.git
cd smart_doctor

# Reinstall
mkvirtualenv smart_doctor --python=python3.10
pip install -r requirements.txt

# Restore database
cp ~/smart_doctor_backup.db smart_doctor.db

# Reconfigure web app (follow deployment guide)
```

## 📞 Emergency Contacts

- **PythonAnywhere Status**: https://status.pythonanywhere.com
- **Support Email**: support@pythonanywhere.com
- **Forums**: https://www.pythonanywhere.com/forums/

---

**🏥 SMART DOCTOR - Troubleshooting Guide**  
*Get your deployment working smoothly*

*Last Updated: March 4, 2026*
