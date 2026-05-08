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

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'analyze_page' || request.action === 'realtime_analyze') {
        (async () => {
            try {
                let textToAnalyze = "";
                let url = request.url;
                let dom = "";
                
                // Identify the correct tab and window
                let tabId = request.tabId || (sender.tab ? sender.tab.id : null);
                let windowId = sender.tab ? sender.tab.windowId : chrome.windows.WINDOW_ID_CURRENT;

                if (request.action === 'analyze_page' && tabId) {
                    const [{ result: extracted }] = await chrome.scripting.executeScript({
                        target: { tabId: tabId },
                        function: extractContentFromPage
                    });
                    textToAnalyze = extracted.text;
                    dom = extracted.dom;
                } else {
                    textToAnalyze = request.text;
                    dom = "DOM Snapshot (Real-time)";
                }

                // Step 1: Quick Analysis (Silent)
                const apiResponse = await fetch(`${API_BASE}/analyze`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: textToAnalyze || "",
                        url: url || "Unknown URL",
                        timestamp: Date.now() / 1000,
                        silent: true
                    })
                });

                const json = await apiResponse.json();
                
                // Step 2: If bullying detected, capture full evidence
                if (json.success && json.is_bullying) {
                    console.log("HLCA: Abuse detected! Capturing forensic evidence...");
                    
                    const screenshotDataUrl = await captureScreenshot(windowId);
                    
                    // Send full package for report generation (Silent: false)
                    const logResponse = await fetch(`${API_BASE}/analyze`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            text: textToAnalyze,
                            dom: dom,
                            url: url,
                            screenshot: screenshotDataUrl,
                            timestamp: Date.now() / 1000,
                            silent: false
                        })
                    });
                    
                    const logJson = await logResponse.json();
                    showBullyingNotification(logJson);
                }

                if (sendResponse) sendResponse({ success: true, data: json });

            } catch (error) {
                console.warn('HLCA Background Error:', error);
                if (sendResponse) sendResponse({ success: false, error: error.message });
            }
        })();
        return true;
    }
});

// Helper: Extract Text & DOM
function extractContentFromPage() {
    return {
        text: document.body.innerText,
        dom: document.documentElement.outerHTML
    };
}
