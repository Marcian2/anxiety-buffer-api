# Anxiety Buffer (MVP) 🛡️

Hey there! 👋 Thanks for checking out my project.

I'm building this tool to help people with anxiety screen incoming messages. The core idea is "Anxiety Buffer"—a system that checks the emotional "vibe" of a message before you actually have to read it. If a message is super aggressive or negative, maybe you want to know that *before* it hits your notifications.

## 👶 Current Status: "Baby Version"

To be totally honest, this is just the beginning. It's the "baby version" of the vision I have. Right now, it's a backend core that can predict emotions, but it's not a full product yet.

I'm using this project to learn and experiment with AI engineering.

## 🛠️ Under the Hood

Here's what I've built so far:

*   **FastAPI**: Using this for the server because it's insanely fast and easy to document.
*   **Scikit-Learn**: I trained a **Multinomial Naive Bayes** model on a dataset of about **40,000 tweets**. It's simple but surprisingly effective for text classification.
*   **Python**: obviously! 🐍

## 🚧 WORK IN PROGRESS 🚧

Please keep in mind this is **active development**. Things might break, and the code is definitely going to change.

### Next Major Milestones:
1.  **Database**: I'm working on integrating **MongoDB** to store user preferences and message history.
2.  **UI**: Right now it's just an API. The next big step is building a frontend so actual humans can use it easily!

---
*Documenting my learning journey, one commit at a time.*
