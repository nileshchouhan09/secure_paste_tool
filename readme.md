# secure-paste-tool

Prototype Secure Paste tool (Host Electron UI + Python sender) and VM agent (Flask).
Designed to work with host = Windows, VM = Windows or Linux.

## Structure
- `host/` — host-side files (Electron UI + Python sender)
- `vm/` — VM agent (Flask server that writes to clipboard)

## Quick run (dev)
### 1) Start VM server (inside VM)
1. Copy `vm/` folder to VM.
2. Create Python venv (recommended) and install:
   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   # or: source venv/bin/activate  # Linux
   pip install -r vm_requirements.txt
e