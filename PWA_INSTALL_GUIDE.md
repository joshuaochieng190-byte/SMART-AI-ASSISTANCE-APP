# SMART DOCTOR - PWA Installation Guide

## 🏥 Progressive Web App Features

The SMART DOCTOR web application can now be installed on your device like a native app!

## ✨ Features
- **Offline Support**: Service worker caches essential pages
- **Install on Desktop**: Works on Windows, Mac, Linux
- **Install on Mobile**: Works on Android and iOS devices
- **App-like Experience**: Runs in standalone mode without browser UI
- **Fast Loading**: Cached resources load instantly

## 📱 How to Install

### On Desktop (Chrome, Edge, Brave)
1. Open http://localhost:5000 in your browser
2. Look for the install icon (➕) in the address bar
3. Click "Install" or use the "📱 Install App" button on the dashboard
4. The app will be installed and added to your applications

### On Android (Chrome)
1. Open http://localhost:5000 in Chrome
2. Tap the menu (⋮) in the top right
3. Select "Install app" or "Add to Home screen"
4. Confirm the installation
5. The app icon will appear on your home screen

### On iOS (Safari)
1. Open http://localhost:5000 in Safari
2. Tap the Share button (□↑)
3. Scroll down and tap "Add to Home Screen"
4. Name the app and tap "Add"
5. The app icon will appear on your home screen

## 🔧 Technical Details

### Files Added
- `static/manifest.json` - PWA manifest configuration
- `static/service-worker.js` - Service worker for offline support
- `static/icon.svg` - App icon (scalable vector)

### Manifest Configuration
```json
{
  "name": "SMART DOCTOR - AI Diagnosis System",
  "short_name": "SMART DOCTOR",
  "start_url": "/",
  "display": "standalone",
  "theme_color": "#0d6efd"
}
```

### Service Worker
- Caches essential pages for offline access
- Automatically updates when new version is deployed
- Provides faster loading times

## 🌐 Accessing the App

**Local Network:**
- http://localhost:5000
- http://127.0.0.1:5000
- http://10.111.2.61:5000 (accessible from other devices on same network)

**Demo Credentials:**
- Username: `admin`
- Password: `password`

## 🚀 Production Deployment

For production deployment with HTTPS (required for full PWA features):

1. **Use a production WSGI server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 flask_app:app
   ```

2. **Set up HTTPS** (required for service workers on production):
   - Use Let's Encrypt for free SSL certificates
   - Configure nginx or Apache as reverse proxy
   - PWA features require HTTPS (except on localhost)

3. **Update manifest.json:**
   - Change `start_url` to your production domain
   - Add production icons (PNG format recommended)

## 📋 Browser Support

| Feature | Chrome | Edge | Firefox | Safari |
|---------|--------|------|---------|--------|
| Install | ✅ | ✅ | ✅ | ⚠️ (Add to Home) |
| Service Worker | ✅ | ✅ | ✅ | ✅ |
| Offline Mode | ✅ | ✅ | ✅ | ✅ |
| Standalone Mode | ✅ | ✅ | ✅ | ✅ |

## 🔍 Troubleshooting

**Install button not showing?**
- Make sure you're using HTTPS (or localhost)
- Check browser console for errors
- Try refreshing the page

**Service worker not registering?**
- Check browser console for errors
- Ensure `/static/service-worker.js` is accessible
- Clear browser cache and reload

**App not working offline?**
- Visit the pages you want cached while online first
- Check service worker status in browser DevTools

## 📱 Uninstalling

**Desktop:**
- Right-click app icon → Uninstall
- Or go to browser settings → Apps → Manage apps

**Android:**
- Long-press app icon → Uninstall
- Or Settings → Apps → SMART DOCTOR → Uninstall

**iOS:**
- Long-press app icon → Remove App

## 🎯 Next Steps

1. Access the app at http://localhost:5000
2. Login with demo credentials
3. Click "📱 Install App" button on dashboard
4. Enjoy the native app experience!
