# ⚡ WebCheck — Website Health Analyzer

A terminal-aesthetic **Streamlit** dashboard that analyzes any deployed web application or website and returns real-time health statistics. Built as a demo project for the **System Administration Internship at IIT Madras Brain Centre**.

---

## 🖥️ What It Does

Paste any URL and WebCheck instantly runs a full diagnostic:

| Check | What It Shows |
|---|---|
| **HTTP Response** | Status code, redirect chain, server type, encoding |
| **SSL Certificate** | Issuer, expiry date, days remaining, validity |
| **DNS Lookup** | A records, TTL, nameservers, MX records, lookup time |
| **Page Breakdown** | Total size, compression, CDN cache, speed rating |
| **Security Headers** | HSTS, CSP, X-Frame-Options, XSS protection — ✔ / ✘ |
| **Uptime Pulse** | Pings the site N times and draws a live response bar chart |
| **Local RAM** | RAM usage of the machine running WebCheck |

---

## 📁 Project Structure

```
webcheck/
├── webcheck.py        # Main Streamlit app (single file)
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

---

## 🚀 How to Run

### 1. Clone or download the project

```bash
git clone https://github.com/your-username/webcheck.git
cd webcheck
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv

# On Linux / macOS
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run webcheck.py
```

The app will open automatically at **http://localhost:8501** in your browser.

---

## 📦 Requirements

```
streamlit
psutil
requests
dnspython
```

> Tested on Python 3.9+

---

## 🔍 How to Use

1. Open the app in your browser
2. Enter any website URL in the input box — e.g. `https://github.com`
3. (Optional) Expand **Uptime Monitor Config** to set ping count and delay
4. Click **⚡ SCAN**
5. Results appear section by section — no page reload needed

---

## 🗂️ Key Functions Explained

| Function | What it does |
|---|---|
| `check_response(url)` | Sends an HTTP GET request and measures response time |
| `check_dns(hostname)` | Resolves A, MX, and NS records using `dnspython` |
| `check_ssl(hostname)` | Opens a raw SSL socket and reads the certificate |
| `analyze_page(content, headers)` | Parses HTTP headers for size, cache, and server info |
| `uptime_ping(url, n)` | Pings the URL n times and collects latency per ping |
| `get_ram()` | Reads local machine RAM using `psutil` |

---

## 🎯 Why This Project Fits the JD

| JD Requirement | How WebCheck Covers It |
|---|---|
| Monitor system performance | Live uptime pulse + response time tracking |
| Networking concepts (DNS, IP) | Full DNS resolution with A/MX/NS records |
| IT security awareness | Security headers audit (HSTS, CSP, XSS, etc.) |
| Scripting (Python) | Pure Python backend using `requests`, `ssl`, `socket` |
| Troubleshooting | Redirect detection, SSL errors, unreachable host handling |
| Documentation | This README + inline code comments |

---

## 📸 Screenshots

> Run the app and scan `https://github.com` or `https://google.com` for a full demo.

---

## 👤 Author

**Your Name**  
B.Tech / MCA — Your College  
📧 your.email@example.com  
🔗 [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)

---

## 📄 License

MIT License — free to use and modify.
