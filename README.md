# 🎯 Activity Guru IoT Dashboard - Flask Email Alert System

A robust IoT dashboard with **Python Flask backend** for reliable email alerts using Gmail SMTP.

## 🚀 **Quick Start (3 Steps)**

### **1. Install Python Dependencies**
```bash
python3 -m pip install -r requirements.txt
```

### **2. Start Flask Server**
```bash
python3 app.py
```

### **3. Open Dashboard**
Navigate to: **http://localhost:5000**

---

## 📧 **Email Alert System**

### **✅ What's New:**
- **Flask Backend** - Replaces unreliable browser-based email
- **Gmail SMTP** - Direct server-side email delivery
- **No CORS Issues** - Reliable email delivery
- **Professional HTML Emails** - Beautiful alert notifications

### **🔧 Configuration:**
- **From Email:** `hellopythonhere@gmail.com`
- **To Email:** `parvathanenimadhu@gmail.com`
- **SMTP Server:** `smtp.gmail.com:587`
- **API Endpoint:** `http://localhost:5000/api/send-alert`

---

## 🛠️ **System Architecture**

```
Dashboard (HTML/JS) → Flask API → Gmail SMTP → Email Delivery
     ↓                    ↓           ↓           ↓
  User Interface    Python Backend  Gmail      Recipient
  (ThingSpeak)     (Email Logic)   Server     Inbox
```

### **📊 Features:**
- **Real-time IoT Data** - ThingSpeak integration
- **Anomaly Detection** - Smart alerting system
- **Email Notifications** - Professional HTML alerts
- **Dashboard Monitoring** - Live sensor readings
- **Historical Data** - Complete data visualization

---

## 🔧 **Installation Options**

### **Option 1: Automatic Setup**
```bash
python3 start_server.py
```
*This script automatically installs dependencies and starts the server*

### **Option 2: Manual Setup**
```bash
# Install dependencies
python3 -m pip install Flask Flask-CORS

# Start server
python3 app.py
```

---

## 📁 **File Structure**
```
activity-guru's/
├── app.py                 # Flask server (main application)
├── requirements.txt       # Python dependencies
├── start_server.py       # Automatic startup script
├── README.md             # This file
└── templates/
    └── dashboard.html    # Dashboard interface
```

---

## 🌐 **API Endpoints**

### **POST /api/send-alert**
Send email alerts for sensor anomalies
```json
{
  "sensor": "gas",
  "severity": "high",
  "message": "Gas sensor reading is outside normal range",
  "value": "850",
  "timestamp": "2024-01-15 10:30:00"
}
```

### **POST /api/test-email**
Test email functionality
```bash
curl -X POST http://localhost:5000/api/test-email
```

### **GET /api/health**
Check server and email configuration status
```bash
curl http://localhost:5000/api/health
```

---

## 🔍 **Troubleshooting**

### **❌ Email Not Sending?**
1. **Check Flask Server** - Is it running on port 5000?
2. **Verify Gmail Credentials** - Check app password
3. **Check Console Logs** - Look for error messages
4. **Test API Endpoint** - Use `/api/test-email`

### **❌ Dashboard Not Loading?**
1. **Check Server Status** - `http://localhost:5000/api/health`
2. **Verify Port 5000** - No other services using it
3. **Check Browser Console** - Look for JavaScript errors

### **❌ Gmail Authentication Issues?**
1. **Enable 2FA** on Gmail account
2. **Generate App Password** (not regular password)
3. **Update credentials** in `app.py`

---

## 🎯 **Usage Examples**

### **Test Email System**
1. Start Flask server: `python3 app.py`
2. Open dashboard: `http://localhost:5000`
3. Click "Test Email" button
4. Check your inbox for test email

### **Monitor Real-time Data**
1. Dashboard automatically fetches ThingSpeak data
2. Alerts are sent when anomalies detected
3. Check email status panel for delivery status
4. View alert history in dashboard

---

## 🔒 **Security Notes**

- **Gmail App Password** - Use app-specific password, not account password
- **Local Development** - Server runs on localhost only
- **Production Deployment** - Add authentication and HTTPS for production use

---

## 📞 **Support**

### **Common Issues:**
- **Port 5000 in use** → Change port in `app.py`
- **Gmail blocked** → Check app password and 2FA settings
- **CORS errors** → Flask-CORS is already configured

### **Need Help?**
1. Check Flask server logs for error messages
2. Verify Gmail credentials are correct
3. Test API endpoints individually
4. Check browser console for JavaScript errors

---

## 🎉 **Success Indicators**

✅ **Flask server running** - `http://localhost:5000` loads  
✅ **Dashboard accessible** - IoT data displays correctly  
✅ **Test email works** - Click "Test Email" button  
✅ **Real alerts sent** - Sensor anomalies trigger emails  
✅ **Professional delivery** - HTML emails arrive in inbox  

---

**🚀 Your IoT dashboard now has bulletproof email alerts powered by Python Flask!**
