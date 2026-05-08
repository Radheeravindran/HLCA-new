from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
import analyzer
import forensics
import reporter
import time
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allow extension to call local API

# --- Global Config ---
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), 'forensic_captures')
LOG_FILE = 'incident_log.jsonl'

# Real-time state for dashboard
tab_status = {} # {url: {label, timestamp}}

# Initialize Models (Lazy loading or at startup)
print("Initializing Analyzer Models...")
model_engine = analyzer.BullyDetectorEngine()
print("Models Loaded.")

@app.route('/', methods=['GET'])
def home():
    return "Adversarial Smart Bully Detector Backend is Running!", 200

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        text = data.get('text', '')
        url = data.get('url', '')
        screenshot_data = data.get('screenshot', '') # base64 string
        dom_html = data.get('dom', '') # HLCA Evidence
        timestamp = data.get('timestamp', time.time())

        if not text and not screenshot_data:
            return jsonify({'success': False, 'error': 'No text or screenshot provided'}), 400

        # Perform OCR if screenshot is available
        ocr_text = ""
        if screenshot_data:
            try:
                import base64
                import io
                import numpy as np
                from PIL import Image
                import easyocr
                
                # Lazy load OCR reader to save memory/startup time
                if not hasattr(app, 'ocr_reader'):
                    print("Initializing EasyOCR...")
                    app.ocr_reader = easyocr.Reader(['en'], gpu=False)
                
                # Decode base64 screenshot
                b64_str = screenshot_data
                if ',' in b64_str:
                    b64_str = b64_str.split(',')[1]
                
                img_data = base64.b64decode(b64_str)
                img = Image.open(io.BytesIO(img_data)).convert('RGB')
                img_np = np.array(img)
                
                # Run OCR
                print("Running OCR on screenshot...")
                results = app.ocr_reader.readtext(img_np, detail=0)
                ocr_text = " ".join(results)
                print(f"OCR Extracted Text: {ocr_text}")
                
            except Exception as e:
                print(f"OCR Error: {e}")

        # Combine DOM text and OCR text
        combined_text = text + " " + ocr_text

        # Step 2 & 3: Hybrid Analysis (Lexicon + BERT + Fusion)
        # Step 4: Adversarial Defense is internal to the model logic
        analysis_result = model_engine.analyze_text(combined_text)
        
        # Analyze Image Text Separately
        image_analysis = None
        if ocr_text.strip():
            image_analysis = model_engine.analyze_text(ocr_text)
        
        is_bullying = analysis_result['is_bullying']
        confidence = analysis_result['confidence']
        silent = data.get('silent', False)

        # --- Automatic Activity Logging (Heartbeat) ---
        # This records every 10s scan to a separate forensic log for monitoring.
        activity_entry = {
            'timestamp': timestamp,
            'url': url,
            'label': analysis_result.get('label', 'Safe'),
            'confidence': confidence,
            'is_bullying': is_bullying,
            'method': analysis_result['method']
        }
        
        # Update Real-time Tab Status
        tab_status[url] = {
            'label': activity_entry['label'],
            'timestamp': timestamp,
            'is_bullying': is_bullying
        }

        with open('activity_log.jsonl', 'a') as f:
            f.write(json.dumps(activity_entry) + '\n')

        report_id = None
        if is_bullying and not silent:
            # Step 5 & 6: Forensics & Reporting
            # 1. Log to DB/File with Chain of Custody (Hashing)
            log_entry = forensics.log_incident(url, text, analysis_result, screenshot_data, dom_html, timestamp)
            
            # 2. Generate Report
            report_id = reporter.generate_report(log_entry)

        response_data = {
            'success': True,
            'is_bullying': is_bullying,
            'confidence': confidence,
            'label': analysis_result.get('label', 'normal'),
            'method': analysis_result['method'],
            'report_id': report_id
        }
        
        if image_analysis:
            response_data['image_analysis'] = {
                'has_text': True,
                'confidence': image_analysis['confidence'],
                'label': image_analysis.get('label', 'normal')
            }
        else:
            response_data['image_analysis'] = {'has_text': False}

        return jsonify(response_data)

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/download/<report_id>', methods=['GET'])
def download_report(report_id):
    from flask import send_from_directory
    report_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reports')
    return send_from_directory(report_dir, report_id, as_attachment=True)

@app.route('/lexicon/add', methods=['POST'])
def add_to_lexicon():
    try:
        data = request.json
        word = data.get('word')
        weight = data.get('weight', 1.0)
        
        if not word:
            return jsonify({'success': False, 'error': 'No word provided'}), 400
            
        word = word.strip().lower()
        base_dir = os.path.dirname(__file__)
        file_path = os.path.join(base_dir, 'abusive_words.txt')
        
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(f"\n{word},{weight}")
            
        # Reload lexicon in memory
        model_engine.reload_lexicon()
        
        return jsonify({'success': True, 'message': f"Added '{word}' to lexicon."})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/incidents', methods=['GET'])
def get_incidents():
    try:
        incidents = []
        if os.path.exists('incident_log.jsonl'):
            with open('incident_log.jsonl', 'r') as f:
                for line in f:
                    try:
                        incidents.append(json.loads(line))
                    except:
                        pass
        return jsonify({'success': True, 'incidents': incidents[::-1]}) 
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/dashboard')
def dashboard_page():
    """Serve the forensic dashboard."""
    return send_from_directory('static', 'dashboard.html')

@app.route('/api/logs')
def get_logs_api():
    """Return all incidents for the dashboard."""
    incidents = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            for line in f:
                try:
                    incidents.append(json.loads(line))
                except:
                    continue
    return jsonify(incidents)

@app.route('/api/activity')
def get_activity_api():
    """Return all heartbeats (scans) for the dashboard."""
    activities = []
    if os.path.exists('activity_log.jsonl'):
        with open('activity_log.jsonl', 'r') as f:
            # Return last 50 for performance
            lines = f.readlines()
            for line in lines[-50:]:
                try:
                    activities.append(json.loads(line))
                except:
                    continue
    return jsonify(activities)

@app.route('/api/tab_status')
def get_tab_status():
    """Return the current status of all open tabs."""
    return jsonify(tab_status)

@app.route('/screenshots/<filename>')
def get_screenshot(filename):
    """Serve forensic screenshots."""
    return send_from_directory(SCREENSHOT_DIR, filename)

if __name__ == '__main__':
    # Initialize dirs
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
