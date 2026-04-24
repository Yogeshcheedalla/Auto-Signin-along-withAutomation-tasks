# 🤖 Login Agent

A premium, next-generation automation agent designed to handle website authentication with ease. This project includes a sophisticated web dashboard and a high-performance Python engine.

## 🌟 Features
- **Heuristic Detection**: Automatically identifies login, email, and password fields across diverse web platforms.
- **Visual Dashboard**: A beautiful, glassmorphic UI to configure and monitor your automation tasks.
- **Playwright Powered**: Built on top of the industry-leading browser automation framework.
- **Secure Handling**: Designed for secure credential injection and session persistence.

## 🚀 Getting Started

### 1. Web Dashboard
Simply open `index.html` in your browser to access the control center. Use this to simulate and plan your automation flows.

### 2. Python Engine (The Real Agent)
To run the actual automation, follow these steps:

**Prerequisites:**
- Python 3.8+
- Node.js (for Playwright browser binaries)

**Setup:**
```bash
# Install dependencies
pip install -r requirements.txt

# Install browser binaries
playwright install chromium
```

**Usage:**
```bash
python login_agent.py "https://example.com/login" "your_username" "your_password"
```

## 🛠️ Project Structure
- `index.html` / `style.css` / `app.js`: The premium frontend dashboard.
- `login_agent.py`: The core automation logic using Playwright.
- `requirements.txt`: Python library dependencies.

## ⚖️ Disclaimer
This tool is for educational and authorized testing purposes only. Ensure you have permission to automate interactions with target websites.
