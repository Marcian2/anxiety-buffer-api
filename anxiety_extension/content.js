// Constants to match backend refactor
const TARGET_CATEGORY = "Heavy/Anxious";
const BLUR_CLASS = "heavy-message";

// 1. Surgical Analyze Function
async function analyzeMessage(element, text) {
    // Defensive check: Ensure element still exists in DOM
    if (!element || !text?.trim()) return;

    try {
        const response = await fetch("http://127.0.0.1:8000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) throw new Error('Network response was not ok');
        
        const data = await response.json();

        // Fix: Use the constant and check element width safely
        if (data?.buffer_category === TARGET_CATEGORY) {
            const width = element?.offsetWidth ?? 0;
            if (width > 0 && width < 600) { 
                element.classList.add(BLUR_CLASS);
            }
        }
    } catch (error) {
        console.error("Anxiety Buffer: Backend unreachable or request failed", error);
    }
}

// 2. Precise Observer
const observer = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
        for (const node of mutation.addedNodes) {
            // Fix: Defensive check for Element type (nodeType 1)
            if (node.nodeType !== 1) continue;

            // Fix: Safely check innerText using optional chaining
            const content = node?.innerText?.trim() ?? "";
            
            if (content.length > 0) {
                // Find potential message containers
                const bubbles = node.querySelectorAll('div[role="row"], [data-pre-plain-text]');
                
                bubbles.forEach(bubble => {
                    const bubbleText = bubble?.innerText?.trim();
                    if (bubbleText) {
                        analyzeMessage(bubble, bubbleText);
                    }
                });
            }
        }
    }
});

// Optimization: Use a slightly more specific target if possible, 
// but body with subtree is standard for dynamic apps like WhatsApp
observer.observe(document.body, { childList: true, subtree: true });