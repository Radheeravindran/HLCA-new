import hashlib
import json
import os
import base64

LOG_FILE = 'incident_log.jsonl'

def log_incident(url, text, analysis_result, screenshot_base64, dom_html, timestamp):
    """
    Step 6: Chain of Custody & Database Logging.
    Creates a cryptographic hash of the evidence to ensure non-repudiation.
    """
    
    # Create the data payload to be hashed
    # We include the raw text, the analysis result, and the timestamp.
    # Screenshot is usually too large to hash raw in some logs, but we can hash its base64.
    
    hlca_data_string = f"{screenshot_base64}{dom_html}{url}{timestamp}"
    hlca_evidence_hash = hashlib.sha256(hlca_data_string.encode('utf-8')).hexdigest()

    payload = {
        'url': url,
        'text': text,
        'analysis': analysis_result,
        'timestamp': timestamp,
        # We don't log the full screenshot string to text file to keep it readable, 
        # but we hash it.
        'screenshot_hash': hashlib.sha256(screenshot_base64.encode('utf-8')).hexdigest() if screenshot_base64 else None,
        'dom_hash': hashlib.sha256(dom_html.encode('utf-8')).hexdigest() if dom_html else None, # HLCA Requirement
        'hlca_evidence_hash': hlca_evidence_hash # Composite HLCA Hash
    }
    
    # Canonical JSON for hashing (Internal Chain of Custody)
    payload_str = json.dumps(payload, sort_keys=True)
    
    # Generate Digital Signature / Hash (Chain of Custody)
    evidence_hash = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()
    
    entry = payload
    entry['evidence_hash'] = evidence_hash
    entry['screenshot_data'] = screenshot_base64 # Keep data for report generation
    # entry['dom_data'] = dom_html # Optional: Store full DOM if storage allows. For now, we hash it.
    
    # Append to log file (Database simulation)
    with open(LOG_FILE, 'a') as f:
        # We write everything EXCEPT the massive screenshot string strings to the log file for readability
        # In a real DB, you'd store the blob. For this file, we'll omit the big string.
        file_entry = entry.copy()
        del file_entry['screenshot_data'] 
        f.write(json.dumps(file_entry) + '\n')
        
    return entry
