// 1. Surgical Analyze Function
async function analyzeMessage(element, text) {
    try {
        const response = await fetch("http://127.0.0.1:8000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: text })
        });
        const data = await response.json();

        if (data.buffer_category === "Heavy/Anxious") {
            // Check if the element is a giant container or a small bubble
            // We only want to blur if the element is relatively small
            if (element.offsetWidth < 600) { 
                element.classList.add("heavy-message");
            }
        }
    } catch (error) {
        console.error("Backend unreachable!", error);
    }
}

// 2. Precise Observer
const observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
            // SAFE CHECK: Make sure 'node' is an element (type 1) AND has 'innerText'
            if (node.nodeType === 1 && node.innerText) { 
                if (node.innerText.length > 0) {
                    // Find the smallest 'div' that actually contains the text
                    const bubbles = node.querySelectorAll('div[role="row"], [data-pre-plain-text]');
                    bubbles.forEach(bubble => {
                        // Double check the bubble has text before sending to AI
                        if (bubble.innerText && bubble.innerText.trim().length > 0) {
                            analyzeMessage(bubble, bubble.innerText);
                        }
                    });
                }
            }
        });
    });
});
observer.observe(document.body, { childList: true, subtree: true });