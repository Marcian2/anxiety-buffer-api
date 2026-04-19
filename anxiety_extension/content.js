/**
 * Anxiety Buffer - Chrome Extension Content Script
 * Intercepts messaging platform content and applies blur effect to anxiety-inducing messages
 * Communicates with backend FastAPI server for sentiment analysis
 */

// ============================================================================
// CONSTANTS
// ============================================================================
/** Sentinel value: Category flagged as anxiety-inducing */
const TARGET_ANXIETY_CATEGORY = "Heavy/Anxious";

/** CSS class applied to blur anxiety-inducing messages */
const BLUR_EFFECT_CLASS = "heavy-message";

/** Backend analysis endpoint */
const ANALYSIS_ENDPOINT = "http://127.0.0.1:8000/analyze";

/** Minimum message length to trigger analysis (prevents noise) */
const MIN_TEXT_LENGTH = 3;

/** Element width threshold for applying blur (prevents oversized containers) */
const MAX_ELEMENT_WIDTH = 600;

// ============================================================================
// DEFENSIVE MESSAGE ANALYSIS
// ============================================================================

/**
 * Analyze message and apply visual filtering if necessary.
 * Implements defensive programming to handle DOM mutations and undefined nodes.
 *
 * @param {HTMLElement} element - DOM element containing the message
 * @param {string} text - Message text to analyze
 * @returns {Promise<void>}
 */
async function analyzeMessage(element, text) {
  // Defensive Check 1: Element validity in DOM
  if (!element || !text?.trim()) {
    return;
  }

  try {
    // Send analysis request to backend
    const response = await fetch(ANALYSIS_ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ text: text }),
    });

    // Defensive Check 2: Verify successful response
    if (!response.ok) {
      console.warn(`Analysis API returned status ${response.status}`);
      return;
    }

    const data = await response.json();

    // Defensive Check 3: Validate response structure
    if (!data?.buffer_category) {
      console.warn("Unexpected API response format");
      return;
    }

    // Apply blur filter to anxiety-inducing messages
    if (data.buffer_category === TARGET_ANXIETY_CATEGORY) {
      // Defensive Check 4: Safe dimension read with fallback
      const elementWidth = element?.offsetWidth ?? 0;

      // Only blur if element has reasonable dimensions
      if (elementWidth > 0 && elementWidth < MAX_ELEMENT_WIDTH) {
        element.classList.add(BLUR_EFFECT_CLASS);
        console.info(
          `Applied blur filter to message (width: ${elementWidth}px)`
        );
      }
    }
  } catch (error) {
    // Graceful error handling: Log but don't crash extension
    console.error("Anxiety Buffer: Backend analysis unavailable", error);
  }
}

// ============================================================================
// DOM OBSERVER: DETECT NEW MESSAGES
// ============================================================================

/**
 * MutationObserver callback: Process newly added DOM nodes
 * Implements defensive checks to prevent TypeErrors on undefined nodes
 *
 * @param {MutationRecord[]} mutations - Array of DOM mutations
 */
const observer = new MutationObserver((mutations) => {
  for (const mutation of mutations) {
    for (const node of mutation.addedNodes) {
      // Defensive Check 1: Verify node type (1 = Element, not Text/Comment)
      if (node.nodeType !== 1) {
        continue;
      }

      // Defensive Check 2: Safe property access using optional chaining
      const nodeContent = node?.innerText?.trim() ?? "";

      // Skip empty nodes
      if (nodeContent.length < MIN_TEXT_LENGTH) {
        continue;
      }

      // Find message containers within the new node
      // Target selectors: Row containers or pre-formatted text elements
      const messageElements = node.querySelectorAll(
        'div[role="row"], [data-pre-plain-text]'
      );

      // Process each potential message
      messageElements.forEach((messageElement) => {
        // Defensive Check 3: Safely extract message text
        const messageText = messageElement?.innerText?.trim();

        // Only analyze non-empty messages
        if (messageText && messageText.length >= MIN_TEXT_LENGTH) {
          analyzeMessage(messageElement, messageText);
        }
      });
    }
  }
});

// ============================================================================
// OBSERVER INITIALIZATION
// ============================================================================

/**
 * Initialize MutationObserver to monitor for new messages
 * Uses body with subtree option for compatibility with dynamic messaging apps
 */
observer.observe(document.body, {
  childList: true, // Watch for added/removed children
  subtree: true, // Watch entire document tree
  // Note: Do NOT use characterData: true - Would cause excessive triggers
});