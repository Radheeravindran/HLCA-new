// HLCA Content Script - Robust DOM Monitoring
console.log('%c[HLCA Forensic Agent] Active', 'color: #00d2ff; font-weight: bold; font-size: 1.2em;');

let scanTimeout = null;
const SCAN_INTERVAL = 10000; // Increased to 10s to prevent overhead

function scanForAbuse() {
    // 1. Capture ALL visible text from the entire document
    let allText = document.body.innerText || "";
    
    // 2. Capture specific dynamic elements like inputs and textareas (often missed)
    const inputs = document.querySelectorAll('input[type="text"], textarea, [contenteditable="true"]');
    inputs.forEach(input => {
        if (input.value) allText += " " + input.value;
        else if (input.innerText) allText += " " + input.innerText;
    });

    // 3. Clean and filter
    const cleanText = allText.replace(/\s+/g, ' ').trim();

    if (cleanText.length > 5) {
        console.log(`[HLCA] Deep-Scanning ${cleanText.length} characters...`);
        chrome.runtime.sendMessage({
            action: 'realtime_analyze',
            text: cleanText.substring(0, 10000), // Increased cap
            url: window.location.href
        });
    }
}

// Observe DOM mutations
const observer = new MutationObserver((mutations) => {
    let meaningfulMutation = false;
    for (let mutation of mutations) {
        if (mutation.addedNodes.length > 0 || mutation.type === 'characterData') {
            meaningfulMutation = true;
            break;
        }
    }

    if (meaningfulMutation) {
        if (scanTimeout) clearTimeout(scanTimeout);
        scanTimeout = setTimeout(scanForAbuse, SCAN_INTERVAL);
    }
});

observer.observe(document.body, {
    childList: true,
    subtree: true,
    characterData: true
});

// Initial scan
setTimeout(scanForAbuse, 1000);

// Persistent Heartbeat Scan: Every 10 seconds as requested
setInterval(scanForAbuse, 10000);
