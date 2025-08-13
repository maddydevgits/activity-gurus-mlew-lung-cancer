from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import logging
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})  # Enable CORS for API routes only

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Gmail SMTP Configuration
GMAIL_CONFIG = {
    'email': 'hellopythonhere@gmail.com',
    'password': 'uhex ufof seya lxuz',
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'to_email': 'parvathanenimadhu@gmail.com',
    'to_name': 'Madhu'
}

def send_email_alert(alert_data):
    """Send email alert using Gmail SMTP"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = GMAIL_CONFIG['email']
        msg['To'] = GMAIL_CONFIG['to_email']
        msg['Subject'] = f"IoT Sensor Alert - {alert_data.get('severity', 'MEDIUM').upper()} Alert"
        
        # Create HTML body
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background-color: #ef4444; color: white; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="margin: 0; font-size: 24px;">🚨 IoT Sensor Alert Detected!</h2>
            </div>
            
            <div style="margin-bottom: 20px;">
                <h3 style="color: #ef4444; margin-bottom: 15px;">Alert Details</h3>
                <table style="width: 100%; border-collapse: collapse; border: 1px solid #e5e7eb;">
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; width: 120px; background-color: #f9fafb;">Sensor:</td>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{alert_data.get('sensor', 'UNKNOWN').upper()}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; background-color: #f9fafb;">Severity:</td>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; color: #ef4444;">{alert_data.get('severity', 'MEDIUM').upper()}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; background-color: #f9fafb;">Message:</td>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{alert_data.get('message', 'No message provided')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; background-color: #f9fafb;">Value:</td>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; color: #ef4444;">{alert_data.get('value', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb; font-weight: bold; background-color: #f9fafb;">Timestamp:</td>
                        <td style="padding: 8px; border-bottom: 1px solid #e5e7eb;">{alert_data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}</td>
                    </tr>
                </table>
            </div>
            
            <div style="background-color: #f3f4f6; padding: 15px; border-radius: 8px; margin-top: 20px;">
                <p style="margin: 0; color: #6b7280; font-size: 14px;">
                    This is an automated alert from your <strong>Activity Guru IoT Dashboard</strong>.<br>
                    Please check your system immediately to ensure proper operation.
                </p>
            </div>
            
            <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid #e5e7eb; text-align: center; color: #6b7280; font-size: 12px;">
                <p>Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(GMAIL_CONFIG['smtp_server'], GMAIL_CONFIG['smtp_port'])
        server.starttls()  # Enable TLS
        
        # Login to Gmail
        server.login(GMAIL_CONFIG['email'], GMAIL_CONFIG['password'])
        
        # Send email
        text = msg.as_string()
        server.sendmail(GMAIL_CONFIG['email'], GMAIL_CONFIG['to_email'], text)
        server.quit()
        
        logger.info(f"Email alert sent successfully to {GMAIL_CONFIG['to_email']}")
        return True, "Email sent successfully"
        
    except Exception as e:
        logger.error(f"Failed to send email alert: {str(e)}")
        return False, str(e)

@app.route('/')
def index():
    """Serve the dashboard HTML"""
    try:
        return render_template('dashboard.html')
    except Exception as e:
        logger.error(f"Error rendering dashboard: {e}")
        return f"Error loading dashboard: {str(e)}", 500

@app.route('/dashboard')
def dashboard():
    """Alternative route for dashboard"""
    return render_template('dashboard.html')

@app.route('/test')
def test_page():
    """Test connection page"""
    return render_template('test_connection.html')

@app.route('/api/send-alert', methods=['POST'])
def send_alert():
    """API endpoint to send email alerts"""
    try:
        logger.info(f"Received alert request: {request.method} {request.url}")
        logger.info(f"Request headers: {dict(request.headers)}")
        
        data = request.get_json()
        logger.info(f"Request data: {data}")
        
        if not data:
            logger.warning("No data provided in request")
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['sensor', 'severity', 'message']
        for field in required_fields:
            if field not in data:
                logger.warning(f"Missing required field: {field}")
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        logger.info("Sending email alert...")
        # Send email alert
        success, message = send_email_alert(data)
        
        if success:
            logger.info("Email alert sent successfully")
            return jsonify({
                'success': True,
                'message': 'Alert sent successfully',
                'timestamp': datetime.now().isoformat()
            })
        else:
            logger.error(f"Failed to send email alert: {message}")
            return jsonify({
                'success': False,
                'error': f'Failed to send alert: {message}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in send_alert endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/api/test-email', methods=['POST'])
def test_email():
    """Test endpoint to verify email functionality"""
    try:
        test_alert = {
            'sensor': 'TEST_SENSOR',
            'severity': 'MEDIUM',
            'message': 'This is a test email to verify the email alert system is working correctly.',
            'value': 'TEST_VALUE',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        success, message = send_email_alert(test_alert)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Test email sent successfully',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Test email failed: {message}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in test_email endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'email_config': {
            'from': GMAIL_CONFIG['email'],
            'to': GMAIL_CONFIG['to_email'],
            'smtp_server': GMAIL_CONFIG['smtp_server'],
            'smtp_port': GMAIL_CONFIG['smtp_port']
        }
    })

@app.route('/api/test', methods=['GET'])
def test_connection():
    """Simple test endpoint to verify connection"""
    return jsonify({
        'message': 'Flask API is working!',
        'timestamp': datetime.now().isoformat(),
        'endpoint': '/api/test'
    })

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Move dashboard.html to templates folder
    if os.path.exists('dashboard.html'):
        import shutil
        shutil.move('dashboard.html', 'templates/dashboard.html')
        print("Moved dashboard.html to templates folder")
    
    print("Starting Flask server...")
    print(f"Email configuration: {GMAIL_CONFIG['email']} -> {GMAIL_CONFIG['to_email']}")
    print("Server will be available at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=8000)
