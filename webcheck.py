"""
WebCheck — Website Health Analyzer
A Streamlit tool for the IIT Madras Brain Centre Sysadmin Internship demo.

Run with:
    pip install streamlit psutil requests dnspython
    streamlit run webcheck.py
"""

import streamlit as st
import requests
import socket
import ssl
import time
import datetime
import threading
import psutil
import dns.resolver

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WebCheck · Site Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Terminal CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #080b0f !important;
    color: #00ff88 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

[data-testid="stSidebar"] { display: none; }

/* scanline overlay */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(0, 255, 136, 0.015) 2px,
        rgba(0, 255, 136, 0.015) 4px
    );
    pointer-events: none;
    z-index: 9999;
}

h1, h2, h3 {
    font-family: 'Orbitron', monospace !important;
    color: #00ff88 !important;
    text-shadow: 0 0 20px #00ff8866;
    letter-spacing: 0.1em;
}

/* Input box */
[data-testid="stTextInput"] input {
    background: #0d1117 !important;
    border: 1px solid #00ff8844 !important;
    border-radius: 4px !important;
    color: #00ff88 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 1rem !important;
    padding: 0.6rem 1rem !important;
    caret-color: #00ff88;
}
[data-testid="stTextInput"] input:focus {
    border-color: #00ff88 !important;
    box-shadow: 0 0 12px #00ff8833 !important;
    outline: none !important;
}
[data-testid="stTextInput"] label {
    color: #00ff8899 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.15em;
}

/* Primary button */
[data-testid="stButton"] > button {
    background: transparent !important;
    border: 1px solid #00ff88 !important;
    color: #00ff88 !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.15em;
    padding: 0.6rem 2rem !important;
    border-radius: 2px !important;
    transition: all 0.2s;
    text-transform: uppercase;
}
[data-testid="stButton"] > button:hover {
    background: #00ff8822 !important;
    box-shadow: 0 0 18px #00ff8844 !important;
}

/* Metrics */
[data-testid="stMetricValue"] {
    font-family: 'Orbitron', monospace !important;
    color: #00ff88 !important;
    font-size: 1.6rem !important;
    text-shadow: 0 0 10px #00ff8866;
}
[data-testid="stMetricLabel"] {
    color: #00ff8877 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.68rem !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
}

/* Progress bar */
.stProgress > div > div {
    background: #0d1117 !important;
    border: 1px solid #00ff8822;
}
.stProgress > div > div > div {
    background: linear-gradient(90deg, #00ff88, #00ccff) !important;
}

/* Divider */
hr { border-color: #00ff8822 !important; }

/* Spinner */
[data-testid="stSpinner"] { color: #00ff88 !important; }

/* Selectbox */
[data-testid="stSelectbox"] select,
[data-testid="stSelectbox"] > div {
    background: #0d1117 !important;
    color: #00ff88 !important;
    border-color: #00ff8844 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Number input */
[data-testid="stNumberInput"] input {
    background: #0d1117 !important;
    color: #00ff88 !important;
    border-color: #00ff8844 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Toggle */
[data-testid="stToggle"] { accent-color: #00ff88; }

/* Caption / small text */
[data-testid="stCaptionContainer"] p {
    color: #00ff8866 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Alert boxes */
[data-testid="stAlert"] {
    background: #0d1117 !important;
    border: 1px solid #00ff8833 !important;
    color: #00ff88 !important;
    font-family: 'Share Tech Mono', monospace !important;
    border-radius: 2px !important;
}
</style>
""", unsafe_allow_html=True)

# ── Utility functions ──────────────────────────────────────────────────────────

def terminal_box(title: str, content_html: str, color: str = "#00ff88") -> str:
    """Render a terminal-style bordered card."""
    return f"""
    <div style='background:#0d1117;border:1px solid {color}33;border-radius:4px;
                padding:1.2rem 1.4rem;margin-bottom:1rem;
                box-shadow:0 0 20px {color}11'>
        <div style='font-family:"Orbitron",monospace;font-size:0.65rem;
                    color:{color};text-transform:uppercase;letter-spacing:0.18em;
                    margin-bottom:0.9rem;padding-bottom:0.5rem;
                    border-bottom:1px solid {color}22'>
            ▸ {title}
        </div>
        {content_html}
    </div>
    """

def kv_row(key: str, val: str, val_color: str = "#e2e8f0") -> str:
    return f"""
    <div style='display:flex;justify-content:space-between;align-items:center;
                padding:0.3rem 0;border-bottom:1px solid #ffffff08;
                font-family:"Share Tech Mono",monospace;font-size:0.78rem'>
        <span style='color:#00ff8877'>{key}</span>
        <span style='color:{val_color}'>{val}</span>
    </div>"""

def status_color(code: int) -> str:
    if 200 <= code < 300: return "#00ff88"
    if 300 <= code < 400: return "#00ccff"
    if 400 <= code < 500: return "#ffb347"
    return "#ff4d6a"

def bytes_human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"

def bar(pct: float, color: str = "#00ff88") -> str:
    filled = int(pct / 5)   # 20 chars = 100%
    empty  = 20 - filled
    return f'<span style="color:{color}">{"█" * filled}</span><span style="color:#1a2a1a">{"░" * empty}</span> <span style="color:{color}">{pct:.1f}%</span>'

# ── Core analysis functions ────────────────────────────────────────────────────

def check_response(url: str) -> dict:
    """Measure HTTP response time and status."""
    try:
        start = time.perf_counter()
        r = requests.get(url, timeout=10, allow_redirects=True,
                         headers={"User-Agent": "WebCheck/1.0"})
        elapsed = (time.perf_counter() - start) * 1000  # ms
        return {
            "ok": True,
            "status_code": r.status_code,
            "reason": r.reason,
            "elapsed_ms": round(elapsed, 2),
            "final_url": r.url,
            "redirected": r.url != url,
            "headers": dict(r.headers),
            "content": r.content,
            "encoding": r.encoding or "utf-8",
        }
    except requests.exceptions.SSLError as e:
        return {"ok": False, "error": f"SSL Error: {e}"}
    except requests.exceptions.ConnectionError as e:
        return {"ok": False, "error": f"Connection refused / DNS failed"}
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "Request timed out (>10s)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def check_dns(hostname: str) -> dict:
    """DNS lookup — A records + timing."""
    result = {"ok": False, "records": [], "elapsed_ms": 0, "nameservers": []}
    try:
        resolver = dns.resolver.Resolver()
        start = time.perf_counter()
        answers = resolver.resolve(hostname, "A")
        elapsed = (time.perf_counter() - start) * 1000
        result["ok"] = True
        result["elapsed_ms"] = round(elapsed, 2)
        result["records"] = [str(r) for r in answers]
        result["ttl"] = answers.rrset.ttl

        # MX records (bonus)
        try:
            mx = resolver.resolve(hostname, "MX")
            result["mx"] = [str(r.exchange) for r in mx]
        except Exception:
            result["mx"] = []

        # NS records
        try:
            ns = resolver.resolve(hostname, "NS")
            result["nameservers"] = [str(r) for r in ns]
        except Exception:
            result["nameservers"] = []

    except Exception as e:
        result["error"] = str(e)
    return result


def check_ssl(hostname: str, port: int = 443) -> dict:
    """Fetch SSL certificate details."""
    result = {"ok": False}
    try:
        ctx = ssl.create_default_context()
        conn = ctx.wrap_socket(socket.create_connection((hostname, port), timeout=5),
                               server_hostname=hostname)
        cert = conn.getpeercert()
        conn.close()

        subject   = dict(x[0] for x in cert.get("subject", []))
        issuer    = dict(x[0] for x in cert.get("issuer", []))
        not_after = cert.get("notAfter", "")

        expiry = datetime.datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
        days_left = (expiry - datetime.datetime.utcnow()).days

        result = {
            "ok": True,
            "common_name": subject.get("commonName", "N/A"),
            "issuer": issuer.get("organizationName", "N/A"),
            "issuer_cn": issuer.get("commonName", "N/A"),
            "not_after": expiry.strftime("%Y-%m-%d"),
            "days_left": days_left,
            "version": cert.get("serialNumber", "N/A"),
            "sans": [v for _, v in cert.get("subjectAltName", [])],
        }
    except ssl.SSLCertVerificationError as e:
        result["error"] = f"Certificate verification failed: {e}"
    except ConnectionRefusedError:
        result["error"] = "Port 443 not open"
    except socket.timeout:
        result["error"] = "SSL handshake timed out"
    except Exception as e:
        result["error"] = str(e)
    return result


def analyze_page(content: bytes, headers: dict) -> dict:
    """Estimate page size breakdown."""
    total = len(content)
    content_type = headers.get("Content-Type", "")
    encoding = headers.get("Content-Encoding", "none")
    server   = headers.get("Server", "unknown")
    powered  = headers.get("X-Powered-By", "—")
    cache    = headers.get("Cache-Control", "—")
    cdn      = headers.get("X-Cache", headers.get("CF-Cache-Status", "—"))

    try:
        text = content.decode("utf-8", errors="ignore")
        html_size = len([c for c in text if c == "<"])     # rough tag count
    except Exception:
        text = ""

    return {
        "total_bytes": total,
        "content_type": content_type,
        "encoding": encoding,
        "server": server,
        "powered_by": powered,
        "cache_control": cache,
        "cdn_cache": cdn,
        "text_preview": text[:200] if text else "",
    }


def uptime_ping(url: str, n: int = 5, delay: float = 1.0) -> list:
    """Ping URL n times and collect response times."""
    results = []
    for _ in range(n):
        try:
            start = time.perf_counter()
            r = requests.get(url, timeout=8, headers={"User-Agent": "WebCheck/1.0"})
            ms = round((time.perf_counter() - start) * 1000, 2)
            results.append({"ok": True, "ms": ms, "status": r.status_code})
        except Exception:
            results.append({"ok": False, "ms": None, "status": 0})
        time.sleep(delay)
    return results


# ── RAM snapshot ───────────────────────────────────────────────────────────────
def get_ram() -> dict:
    vm = psutil.virtual_memory()
    return {
        "total":   vm.total,
        "used":    vm.used,
        "free":    vm.available,
        "percent": vm.percent,
    }


# ══════════════════════════════════════════════════════════════════════════════
# UI — Header
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style='text-align:center;padding:2rem 0 1rem'>
    <div style='font-family:"Orbitron",monospace;font-size:2.8rem;font-weight:900;
                color:#00ff88;text-shadow:0 0 40px #00ff8888;letter-spacing:0.15em'>
        WEBCHECK
    </div>
    <div style='font-family:"Share Tech Mono",monospace;font-size:0.78rem;
                color:#00ff8855;letter-spacing:0.3em;margin-top:0.3rem'>
        WEBSITE HEALTH ANALYZER // SYSADMIN TOOLKIT
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── URL Input ──────────────────────────────────────────────────────────────────
col_in, col_btn = st.columns([4, 1])
with col_in:
    url_input = st.text_input(
        "target url",
        placeholder="https://example.com",
        label_visibility="visible",
    )
with col_btn:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    analyze = st.button("⚡ SCAN", use_container_width=True)

# Uptime config
with st.expander("⚙  UPTIME MONITOR CONFIG", expanded=False):
    uc1, uc2 = st.columns(2)
    ping_n     = uc1.number_input("Ping count", min_value=3, max_value=20, value=5)
    ping_delay = uc2.number_input("Delay between pings (s)", min_value=0.5, max_value=5.0, value=1.0, step=0.5)

st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# Analysis
# ══════════════════════════════════════════════════════════════════════════════
if analyze and url_input.strip():
    url = url_input.strip()
    if not url.startswith("http"):
        url = "https://" + url

    # Extract hostname
    try:
        hostname = url.split("//")[1].split("/")[0].split(":")[0]
    except Exception:
        hostname = url

    st.markdown(f"""
    <div style='font-family:"Share Tech Mono",monospace;font-size:0.75rem;
                color:#00ff8855;margin-bottom:1rem'>
        ▸ SCANNING TARGET: <span style='color:#00ff88'>{url}</span>
        &nbsp;·&nbsp; {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
    </div>
    """, unsafe_allow_html=True)

    # ── Run all checks ──────────────────────────────────────────────────────
    with st.spinner("Running diagnostics…"):
        resp   = check_response(url)
        dns_r  = check_dns(hostname)
        ssl_r  = check_ssl(hostname)
        ram    = get_ram()

    if not resp["ok"]:
        st.error(f"⛔  Could not reach target — {resp.get('error', 'Unknown error')}")
        st.stop()

    page   = analyze_page(resp["content"], resp["headers"])

    # ── ROW 1: Key metrics ──────────────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)
    sc  = resp["status_code"]
    sc_col = status_color(sc)

    m1.metric("STATUS CODE",   f"{sc} {resp['reason']}")
    m2.metric("RESPONSE TIME", f"{resp['elapsed_ms']} ms")
    m3.metric("PAGE SIZE",     bytes_human(page["total_bytes"]))
    m4.metric("DNS LOOKUP",    f"{dns_r['elapsed_ms']} ms" if dns_r["ok"] else "FAILED")
    m5.metric("SSL DAYS LEFT", f"{ssl_r.get('days_left', '—')} d" if ssl_r["ok"] else "N/A")

    st.markdown("")

    # ── ROW 2: Response + SSL ───────────────────────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        rows = (
            kv_row("Status",        f"{sc} {resp['reason']}", status_color(sc)) +
            kv_row("Final URL",     resp["final_url"][:50], "#00ccff") +
            kv_row("Redirected",    "YES" if resp["redirected"] else "NO",
                   "#ffb347" if resp["redirected"] else "#00ff88") +
            kv_row("Response Time", f"{resp['elapsed_ms']} ms",
                   "#00ff88" if resp["elapsed_ms"] < 500 else "#ffb347") +
            kv_row("Encoding",      page["encoding"]) +
            kv_row("Server",        page["server"]) +
            kv_row("Powered By",    page["powered_by"])
        )
        st.markdown(terminal_box("HTTP RESPONSE", rows), unsafe_allow_html=True)

    with col_b:
        if ssl_r["ok"]:
            d = ssl_r["days_left"]
            d_color = "#00ff88" if d > 30 else ("#ffb347" if d > 7 else "#ff4d6a")
            rows = (
                kv_row("Common Name",  ssl_r["common_name"]) +
                kv_row("Issuer",       ssl_r["issuer"]) +
                kv_row("Issuer CN",    ssl_r["issuer_cn"]) +
                kv_row("Expires",      ssl_r["not_after"]) +
                kv_row("Days Left",    str(d), d_color) +
                kv_row("SANs",         str(len(ssl_r["sans"])) + " domains") +
                kv_row("Status",       "✔  VALID" if d > 0 else "✘  EXPIRED",
                        "#00ff88" if d > 0 else "#ff4d6a")
            )
        else:
            rows = kv_row("Error", ssl_r.get("error", "Could not fetch SSL info"), "#ff4d6a")
        st.markdown(terminal_box("SSL CERTIFICATE", rows, "#00ccff"), unsafe_allow_html=True)

    # ── ROW 3: DNS + Page breakdown ─────────────────────────────────────────
    col_c, col_d = st.columns(2)

    with col_c:
        if dns_r["ok"]:
            ips   = ", ".join(dns_r["records"])
            nss   = ", ".join(dns_r["nameservers"][:3]) or "—"
            mxs   = ", ".join(dns_r["mx"][:2]) or "—"
            rows  = (
                kv_row("A Records",     ips, "#00ccff") +
                kv_row("TTL",           f"{dns_r['ttl']}s") +
                kv_row("Nameservers",   nss) +
                kv_row("MX Records",    mxs) +
                kv_row("Lookup Time",   f"{dns_r['elapsed_ms']} ms",
                        "#00ff88" if dns_r["elapsed_ms"] < 100 else "#ffb347")
            )
        else:
            rows = kv_row("Error", dns_r.get("error", "DNS lookup failed"), "#ff4d6a")
        st.markdown(terminal_box("DNS LOOKUP", rows, "#ffb347"), unsafe_allow_html=True)

    with col_d:
        rows = (
            kv_row("Total Size",      bytes_human(page["total_bytes"])) +
            kv_row("Content-Type",    page["content_type"][:40]) +
            kv_row("Compression",     page["encoding"]) +
            kv_row("Cache-Control",   page["cache_control"][:35]) +
            kv_row("CDN Cache",       page["cdn_cache"]) +
            kv_row("Speed Rating",    "FAST (<300ms)"  if resp["elapsed_ms"] < 300  else
                                      "OK (300–800ms)" if resp["elapsed_ms"] < 800  else "SLOW (>800ms)",
                    "#00ff88" if resp["elapsed_ms"] < 300 else
                    "#ffb347" if resp["elapsed_ms"] < 800 else "#ff4d6a")
        )
        st.markdown(terminal_box("PAGE BREAKDOWN", rows, "#ffb347"), unsafe_allow_html=True)

    # ── ROW 4: HTTP Headers ─────────────────────────────────────────────────
    security_headers = {
        "Strict-Transport-Security": "HSTS",
        "Content-Security-Policy":   "CSP",
        "X-Frame-Options":           "Clickjacking",
        "X-Content-Type-Options":    "MIME Sniff",
        "Referrer-Policy":           "Referrer",
        "Permissions-Policy":        "Permissions",
        "X-XSS-Protection":          "XSS",
    }
    hcol_a, hcol_b = st.columns(2)

    with hcol_a:
        sec_rows = ""
        for hdr, label in security_headers.items():
            present = hdr in resp["headers"]
            val = resp["headers"].get(hdr, "MISSING")[:40]
            sec_rows += kv_row(label, "✔  " + val if present else "✘  MISSING",
                               "#00ff88" if present else "#ff4d6a")
        st.markdown(terminal_box("SECURITY HEADERS", sec_rows, "#ff4d6a"), unsafe_allow_html=True)

    with hcol_b:
        all_headers = ""
        for k, v in list(resp["headers"].items())[:14]:
            all_headers += kv_row(k[:25], v[:35])
        st.markdown(terminal_box("ALL HTTP HEADERS", all_headers), unsafe_allow_html=True)

    # ── ROW 5: Uptime monitor ───────────────────────────────────────────────
    st.markdown(f"""
    <div style='font-family:"Orbitron",monospace;font-size:0.65rem;color:#00ff8888;
                text-transform:uppercase;letter-spacing:.18em;margin:0.5rem 0 0.8rem'>
        ▸ UPTIME CHECK — PINGING {int(ping_n)}× WITH {ping_delay}s DELAY
    </div>
    """, unsafe_allow_html=True)

    ping_placeholder = st.empty()
    ping_results = []

    ping_bar_html = ""
    for i in range(int(ping_n)):
        with ping_placeholder.container():
            st.markdown(f"<div style='color:#00ff8877;font-size:0.78rem'>Pinging… ({i}/{int(ping_n)})</div>",
                        unsafe_allow_html=True)
        try:
            start = time.perf_counter()
            r = requests.get(url, timeout=8, headers={"User-Agent": "WebCheck/1.0"})
            ms = round((time.perf_counter() - start) * 1000, 2)
            ping_results.append({"ok": True, "ms": ms, "status": r.status_code})
        except Exception:
            ping_results.append({"ok": False, "ms": None, "status": 0})
        time.sleep(ping_delay)

    ping_placeholder.empty()

    ok_count  = sum(1 for p in ping_results if p["ok"])
    times     = [p["ms"] for p in ping_results if p["ok"] and p["ms"]]
    avg_ms    = round(sum(times) / len(times), 2) if times else 0
    min_ms    = round(min(times), 2) if times else 0
    max_ms    = round(max(times), 2) if times else 0
    uptime_pc = ok_count / len(ping_results) * 100

    # Pulse bar visualization
    pulse_html = ""
    for p in ping_results:
        if p["ok"]:
            h = min(int(p["ms"] / 20), 40)     # bar height capped at 40px
            color = "#00ff88" if p["ms"] < 500 else "#ffb347"
            pulse_html += f"""
            <div style='display:inline-flex;flex-direction:column;align-items:center;
                        gap:3px;margin:0 3px'>
                <span style='font-size:0.6rem;color:{color}'>{int(p["ms"])}ms</span>
                <div style='width:18px;height:{max(h,4)}px;background:{color};
                            border-radius:2px;opacity:0.85'></div>
                <span style='font-size:0.6rem;color:#00ff8844'>{p["status"]}</span>
            </div>"""
        else:
            pulse_html += """
            <div style='display:inline-flex;flex-direction:column;align-items:center;
                        gap:3px;margin:0 3px'>
                <span style='font-size:0.6rem;color:#ff4d6a'>ERR</span>
                <div style='width:18px;height:4px;background:#ff4d6a;border-radius:2px'></div>
                <span style='font-size:0.6rem;color:#ff4d6a'>—</span>
            </div>"""

    up_color = "#00ff88" if uptime_pc == 100 else "#ffb347" if uptime_pc >= 80 else "#ff4d6a"
    ping_content = f"""
    <div style='display:flex;align-items:flex-end;gap:0;margin:0.6rem 0 1rem;
                padding:0.8rem;background:#080b0f;border-radius:4px'>
        {pulse_html}
    </div>
    {kv_row("Uptime", f"{uptime_pc:.0f}%  ({ok_count}/{len(ping_results)} success)", up_color)}
    {kv_row("Avg Response", f"{avg_ms} ms")}
    {kv_row("Min / Max", f"{min_ms} ms  /  {max_ms} ms")}
    """
    st.markdown(terminal_box("UPTIME PULSE", ping_content, up_color), unsafe_allow_html=True)

    # ── ROW 6: Local RAM ────────────────────────────────────────────────────
    ram_color = "#00ff88" if ram["percent"] < 60 else "#ffb347" if ram["percent"] < 85 else "#ff4d6a"
    ram_content = f"""
    {kv_row("Total RAM",   bytes_human(ram["total"]))}
    {kv_row("Used",        bytes_human(ram["used"]),  ram_color)}
    {kv_row("Free",        bytes_human(ram["free"]),  "#00ccff")}
    {kv_row("Usage %",     f"{ram['percent']}%",      ram_color)}
    <div style='margin-top:0.8rem;font-family:"Share Tech Mono",monospace;font-size:0.78rem'>
        {bar(ram["percent"], ram_color)}
    </div>
    <div style='font-size:0.65rem;color:#00ff8844;margin-top:0.5rem'>
        ↑ RAM of THIS machine running WebCheck
    </div>
    """
    st.markdown(terminal_box("LOCAL RAM USAGE", ram_content, ram_color), unsafe_allow_html=True)

    # ── Footer ──────────────────────────────────────────────────────────────
    st.divider()
    st.markdown(f"""
    <div style='text-align:center;font-family:"Share Tech Mono",monospace;
                font-size:0.65rem;color:#00ff8833;padding:0.5rem 0'>
        SCAN COMPLETE · {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        · TARGET: {hostname}
    </div>
    """, unsafe_allow_html=True)

elif analyze:
    st.warning("⚠  Please enter a URL to scan.")
