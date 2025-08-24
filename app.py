from flask import Flask, render_template, request, redirect, flash, send_file, jsonify
from encryption import encrypt_file, decrypt_file
from storage import save_file, get_file
from ml_model import predict_threat
from access_logger import log_access, get_user_files
import io
import os

app = Flask(__name__)
app.secret_key = 'supersecret_change_in_production'  # Change this in production!

# Custom Jinja2 filters
@app.template_filter('file_size_format')
def file_size_format(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

@app.template_filter('datetime_format')
def datetime_format(date_str):
    """Format ISO datetime string for display"""
    if not date_str:
        return "Unknown"
    
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %I:%M %p")
    except:
        return date_str

# ----- Web Routes -----

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files or 'user_id' not in request.form:
            flash('Missing file or user ID', 'danger')
            return redirect(request.url)

        file = request.files['file']
        user_id = request.form['user_id']

        if not file or not file.filename:
            flash('No file selected', 'danger')
            return redirect(request.url)

        try:
            # Encrypt and save file
            filename, encrypted_data = encrypt_file(file)
            save_file(filename, encrypted_data)
            
            # Log the access
            log_access(user_id, filename, action="upload")

            flash(f"File '{filename}' uploaded and encrypted successfully!", 'success')
            return redirect('/upload')
        
        except Exception as e:
            flash(f"Upload failed: {str(e)}", 'danger')
            return redirect(request.url)

    return render_template('upload.html')

@app.route('/download', methods=['GET', 'POST'])
def download():
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        filename = request.form.get('filename')

        if not user_id or not filename:
            flash('Missing filename or user ID', 'danger')
            return redirect(request.url)

        try:
            # Log access and get features for ML analysis
            features = log_access(user_id, filename, action="download", return_features=True)

            # Check for suspicious activity using ML model
            threat_prediction = predict_threat(features)
            if threat_prediction == "suspicious":
                flash("⚠️ Suspicious access pattern detected! Download blocked for security.", 'warning')
                return redirect(request.url)

            # Retrieve and decrypt file
            encrypted_data = get_file(filename)
            decrypted_data = decrypt_file(filename, encrypted_data)

            return send_file(
                io.BytesIO(decrypted_data),
                download_name=filename,
                as_attachment=True
            )

        except FileNotFoundError:
            flash(f"File '{filename}' not found in storage.", 'danger')
            return redirect(request.url)
        
        except Exception as e:
            flash(f"Download failed: {str(e)}", 'danger')
            return redirect(request.url)

    return render_template('download.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        
        if not user_id:
            flash('Please enter your User ID', 'danger')
            return redirect(request.url)
        
        # Get user files
        user_files = get_user_files(user_id)
        
        if not user_files:
            flash(f'No files found for user "{user_id}"', 'info')
            return render_template('dashboard.html', user_id=user_id, files=[])
        
        return render_template('dashboard.html', user_id=user_id, files=user_files)
    
    return render_template('dashboard.html')

@app.route('/dashboard/download/<user_id>/<filename>')
def dashboard_download(user_id, filename):
    """Direct download from dashboard without additional verification form"""
    try:
        # Log access and get features for ML analysis
        features = log_access(user_id, filename, action="download", return_features=True)

        # Check for suspicious activity using ML model
        threat_prediction = predict_threat(features)
        if threat_prediction == "suspicious":
            flash("⚠️ Suspicious access pattern detected! Download blocked for security.", 'warning')
            return redirect('/dashboard')

        # Retrieve and decrypt file
        encrypted_data = get_file(filename)
        decrypted_data = decrypt_file(filename, encrypted_data)

        return send_file(
            io.BytesIO(decrypted_data),
            download_name=filename,
            as_attachment=True
        )

    except FileNotFoundError:
        flash(f"File '{filename}' not found in storage.", 'danger')
        return redirect('/dashboard')
    
    except Exception as e:
        flash(f"Download failed: {str(e)}", 'danger')
        return redirect('/dashboard')

# API Routes for compatibility
@app.route('/api/status')
def api_status():
    return jsonify({
        "status": "SecureVault API running",
        "version": "2.0",
        "features": ["encryption", "ml_detection", "audit_logging"]
    })

@app.route('/api/upload', methods=['POST'])
def api_upload():
    """API endpoint for file upload"""
    if 'file' not in request.files or 'user_id' not in request.form:
        return jsonify({"error": "Missing file or user_id"}), 400

    file = request.files['file']
    user_id = request.form['user_id']

    if not file or not file.filename:
        return jsonify({"error": "No file selected"}), 400

    try:
        filename, encrypted_data = encrypt_file(file)
        save_file(filename, encrypted_data)
        log_access(user_id, filename, action="upload")

        return jsonify({
            "message": "File uploaded and encrypted successfully",
            "filename": filename,
            "user_id": user_id,
            "encrypted": True
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/download', methods=['POST'])
def api_download():
    """API endpoint for file download"""
    filename = request.form.get('filename')
    user_id = request.form.get('user_id')

    if not filename or not user_id:
        return jsonify({"error": "Missing filename or user_id"}), 400

    try:
        # Check for threats
        features = log_access(user_id, filename, action="download", return_features=True)
        threat_prediction = predict_threat(features)
        
        if threat_prediction == "suspicious":
            return jsonify({"error": "Suspicious access pattern detected"}), 403

        encrypted_data = get_file(filename)
        decrypted_data = decrypt_file(filename, encrypted_data)

        return send_file(
            io.BytesIO(decrypted_data),
            download_name=filename,
            as_attachment=True
        )

    except FileNotFoundError:
        return jsonify({"error": "File not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Ensure required directories exist
    os.makedirs('storage', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('model', exist_ok=True)
    
    print("🚀 SecureVault starting up...")
    print("🔒 Encryption: AES-256")
    
    # Pre-load ML model for fast predictions
    from ml_model import get_cached_model
    model = get_cached_model()
    if model:
        print("🧠 AI Protection: Active (Model cached)")
    else:
        print("🧠 AI Protection: Disabled (Model not found)")
    
    print("📊 Audit Logging: Enabled")
    print("🌐 Web Interface: http://127.0.0.1:5002")
    print("⚡ Optimized for fast downloads!")
    
    app.run(debug=True, host='127.0.0.1', port=5002)