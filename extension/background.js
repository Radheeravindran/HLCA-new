// Background Service Worker
// HLCA Forensic Agent - Core Logic

let lastNotificationTime = 0;
const NOTIFICATION_COOLDOWN = 30000; // 30 seconds cooldown between alerts

// API CONFIG
const API_BASE = "http://127.0.0.1:5000";

// Helper to capture visible tab
async function captureScreenshot(windowId) {
    try {
        return await chrome.tabs.captureVisibleTab(windowId, { format: 'png' });
    } catch (e) {
        console.warn('Screenshot failed:', e);
        return null;
    }
}

function showBullyingNotification(data) {
    const now = Date.now();
    if (now - lastNotificationTime < NOTIFICATION_COOLDOWN) return;
    
    lastNotificationTime = now;
    
    chrome.notifications.create({
        type: 'basic',
        iconUrl: 'icon.png',
        title: `⚠️ HLCA: ${data.label || 'Harassment'} Detected`,
        message: `Warning: High toxicity detected. Forensic evidence has been preserved in the vault.`,
        priority: 2,
        buttons: [
            { title: 'Open Forensic Vault' }
        ]
    });
}

chrome.notifications.onButtonClicked.addListener((notifId, btnIdx) => {
    if (btnIdx === 0) {
        chrome.tabs.create({ url: `${API_BASE}/dashboard` });
    }
});

async function analyzeContent(payload, tabId = null, windowId = null) {
    try {
        const { text, url, dom, silent } = payload;
        
        // Step 1: Quick Analysis (Silent)
        const apiResponse = await fetch(`${API_BASE}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text || "",
                url: url || "Unknown URL",
                timestamp: Date.now() / 1000,
                silent: true
            })
        });

        const json = await apiResponse.json();
        
        // Step 2: If bullying detected, capture full evidence
        if (json.success && json.is_bullying) {
            console.log(`HLCA: Abuse detected on ${url}! Capturing forensic evidence...`);
            
            // Capture screenshot (if possible/active)
            let screenshotDataUrl = null;
            if (windowId) {
                screenshotDataUrl = await captureScreenshot(windowId);
            }
            
            // Send full package for report generation
            const logResponse = await fetch(`${API_BASE}/analyze`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: text,
                    dom: dom || "DOM Snapshot",
                    url: url,
                    screenshot: screenshotDataUrl,
                    timestamp: Date.now() / 1000,
                    silent: false
                })
            });
            
            const logJson = await logResponse.json();
            showBullyingNotification(logJson);
        }
        return json;

    } catch (error) {
        console.warn('HLCA Analysis Error:', error);
        return { success: false, error: error.message };
    }
}

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'analyze_page' || request.action === 'realtime_analyze') {
        const tabId = request.tabId || (sender.tab ? sender.tab.id : null);
        const windowId = request.windowId || (sender.tab ? sender.tab.windowId : null);

        analyzeContent({
            text: request.text,
            url: request.url,
            dom: request.dom,
            silent: request.silent
        }, tabId, windowId).then(sendResponse);
        
        return true;
    }
});

// --- GLOBAL MULTI-TAB MONITORING (NEW) ---
// This ensures that ALL tabs are scanned every 10 seconds, not just the active one.
async function monitorAllTabs() {
    try {
        const tabs = await chrome.tabs.query({});
        console.log(`[HLCA] Global Scan: Checking ${tabs.length} tabs...`);
        
        for (const tab of tabs) {
            if (!tab.url || !tab.url.startsWith('http')) continue;

            try {
                const [{ result: extracted }] = await chrome.scripting.executeScript({
                    target: { tabId: tab.id },
                    function: () => {
                        let pageText = document.body.innerText || "";
                        const inputs = document.querySelectorAll('input[type="text"], textarea');
                        inputs.forEach(i => { pageText += " " + (i.value || ""); });
                        
                        return {
                            text: pageText.substring(0, 10000),
                            dom: document.documentElement.outerHTML.substring(0, 15000),
                            url: window.location.href
                        };
                    }
                });

                if (extracted && extracted.text.trim().length > 5) {
                    await analyzeContent({
                        text: extracted.text,
                        url: extracted.url,
                        dom: extracted.dom
                    }, tab.id, tab.windowId);
                }
            } catch (e) { continue; }
        }
    } catch (err) { console.error("Global Monitor Error:", err); }
}

// Start the global 10-second multi-tab scan
setInterval(monitorAllTabs, 10000);

// Initial trigger
setTimeout(monitorAllTabs, 2000);

// Helper: Extract Text & DOM
function extractContentFromPage() {
    return {
        text: document.body.innerText,
        dom: document.documentElement.outerHTML
    };
}

