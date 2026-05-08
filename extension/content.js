// HLCA Content Script - Robust DOM Monitoring
console.log('%c[HLCA Forensic Agent] Active', 'color: #00d2ff; font-weight: bold; font-size: 1.2em;');

let scanTimeout = null;
const SCAN_INTERVAL = 10000; // Increased to 10s to prevent overhead

function scanForAbuse() {
    // Select a wide range of elements that might contain text
    const selectors = 'p, span, div, li, td, h1, h2, h3, h4, h5, h6, blockquote, pre, article, section';
    const elements = document.querySelectorAll(selectors);
    let allText = "";
    
    elements.forEach(el => {
        // Basic visibility check: if it has an offsetParent, it's likely visible/rendered
        if (el.offsetParent !== null && el.innerText && el.innerText.length > 2) {
            // Exclude script/style tags if they somehow got in
            if (!['SCRIPT', 'STYLE', 'NOSCRIPT', 'IFRAME', 'CANVAS'].includes(el.tagName)) {
                allText += el.innerText + " ";
            }
        }
    });

    const cleanText = allText.replace(/\s+/g, ' ').trim();

    if (cleanText.length > 10) {
        console.log(`[HLCA] Scanning ${cleanText.length} characters...`);
        chrome.runtime.sendMessage({
            action: 'realtime_analyze',
            text: cleanText.substring(0, 5000), // Cap for performance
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

// Removed pulse scan to prevent server spam
// Initial scan
setTimeout(scanForAbuse, 1000);
