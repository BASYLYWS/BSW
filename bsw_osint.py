#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║    ██████╗ ███████╗██╗    ██╗                                    ║
║    ██╔══██╗██╔════╝██║    ██║                                    ║
║    ██████╔╝███████╗██║ █╗ ██║                                    ║
║    ██╔══██╗╚════██║██║███╗██║                                    ║
║    ██████╔╝███████║╚███╔███╔╝                                    ║
║    ╚═════╝ ╚══════╝ ╚══╝╚══╝                                     ║
║                                                                  ║
║        PASSIVE OSINT — ATTACK SURFACE MAPPER v2.0               ║
║        By: BSW  |  Authorized Targets Only                       ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""

import requests
import dns.resolver
import json
import sys
import time
import socket
from datetime import datetime
from urllib.parse import urlparse

# ─── Colors ──────────────────────────────────────────────────────────────────
R  = "\033[91m"   # Red
G  = "\033[92m"   # Green
Y  = "\033[93m"   # Yellow
B  = "\033[94m"   # Blue
C  = "\033[96m"   # Cyan
M  = "\033[95m"   # Magenta
W  = "\033[97m"   # White
DIM = "\033[2m"
RESET = "\033[0m"
BOLD  = "\033[1m"

# ─── Banner ───────────────────────────────────────────────────────────────────
def banner():
    print(f"""
{C}╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║  {B}██████╗ ███████╗██╗    ██╗{C}                                      ║
║  {B}██╔══██╗██╔════╝██║    ██║{C}                                      ║
║  {B}██████╔╝███████╗██║ █╗ ██║{C}                                      ║
║  {B}██╔══██╗╚════██║██║███╗██║{C}                                      ║
║  {B}██████╔╝███████║╚███╔███╔╝{C}                                      ║
║  {B}╚═════╝ ╚══════╝ ╚══╝╚══╝{C}                                       ║
║                                                                  ║
║  {W}{BOLD}  PASSIVE OSINT — ATTACK SURFACE MAPPER v2.0{C}                  ║
║  {Y}  Author : BSW  |  Bug Bounty & Security Research{C}               ║
║  {G}  Mode   : Passive Only — Zero Direct Target Contact{C}             ║
║  {R}  Warning: Authorized Targets Only — Always Get Permission{C}      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝{RESET}
""")

# ─── Helpers ──────────────────────────────────────────────────────────────────
def info(msg):    print(f"{C}[*]{RESET} {msg}")
def success(msg): print(f"{G}[+]{RESET} {msg}")
def warn(msg):    print(f"{Y}[!]{RESET} {msg}")
def error(msg):   print(f"{R}[-]{RESET} {msg}")
def section(title):
    print(f"\n{B}{BOLD}{'─'*60}")
    print(f"  {title}")
    print(f"{'─'*60}{RESET}")

def safe_get(url, timeout=10, headers=None, retries=2):
    h = {"User-Agent": "Mozilla/5.0 (compatible; SecurityResearch/1.0)"}
    if headers:
        h.update(headers)
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=timeout, headers=h)
            return r
        except requests.exceptions.ConnectionError:
            if attempt == 0:
                warn(f"Connection failed, retrying... ({url[:55]})")
                time.sleep(2)
            else:
                error(f"Unreachable: {url[:55]}")
        except requests.exceptions.Timeout:
            error(f"Timeout: {url[:55]}")
        except Exception as e:
            error(f"Error: {str(e)[:70]}")
    return None

def check_network():
    info("Checking internet connectivity...")
    try:
        socket.setdefaulttimeout(5)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("8.8.8.8", 53))
        s.close()
        success("Network OK")
        return True
    except Exception:
        print(f"""
{R}[!] No internet detected.{RESET}

{Y}Termux Fix:{RESET}
  1. {C}pkg install resolv-conf{RESET}
  2. Check WiFi is ON
  3. Run: {C}termux-setup-storage{RESET}
""")
        return False

# ─── 1. Subdomain Enumeration ─────────────────────────────────────────────────
def enum_subdomains_crtsh(domain):
    info(f"Querying crt.sh for {domain}...")
    subs = set()
    r = safe_get(f"https://crt.sh/?q=%.{domain}&output=json")
    if r and r.status_code == 200:
        try:
            for entry in r.json():
                name = entry.get("name_value", "")
                for sub in name.split("\n"):
                    sub = sub.strip().lstrip("*.")
                    if domain in sub:
                        subs.add(sub)
            success(f"crt.sh → {len(subs)} subdomains")
        except Exception as e:
            error(f"crt.sh parse error: {e}")
    return subs

def enum_subdomains_hackertarget(domain):
    info(f"Querying HackerTarget for {domain}...")
    subs = set()
    r = safe_get(f"https://api.hackertarget.com/hostsearch/?q={domain}")
    if r and r.status_code == 200 and "error" not in r.text.lower():
        for line in r.text.strip().split("\n"):
            parts = line.split(",")
            if parts:
                subs.add(parts[0].strip())
        success(f"HackerTarget → {len(subs)} subdomains")
    return subs

def enum_subdomains_rapiddns(domain):
    info(f"Querying RapidDNS for {domain}...")
    subs = set()
    r = safe_get(f"https://rapiddns.io/subdomain/{domain}?full=1#result")
    if r and r.status_code == 200:
        import re
        found = re.findall(r'<td>([a-zA-Z0-9._-]+\.' + re.escape(domain) + r')</td>', r.text)
        subs.update(found)
        success(f"RapidDNS → {len(subs)} subdomains")
    return subs

def enumerate_subdomains(domain):
    section("🗺️  PHASE 1 — SUBDOMAIN ENUMERATION")
    all_subs = set()
    all_subs.update(enum_subdomains_crtsh(domain))
    time.sleep(1)
    all_subs.update(enum_subdomains_hackertarget(domain))
    time.sleep(1)
    all_subs.update(enum_subdomains_rapiddns(domain))

    all_subs.add(domain)
    all_subs = sorted(all_subs)

    print(f"\n{W}{BOLD}  Total Unique Subdomains: {G}{len(all_subs)}{RESET}")
    for sub in all_subs:
        print(f"  {DIM}›{RESET} {C}{sub}{RESET}")
    return all_subs

# ─── 2. DNS Records ───────────────────────────────────────────────────────────
def get_dns_records(domain):
    section("🔍  PHASE 2 — DNS RECORDS")
    records = {}
    rtypes = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]
    # configure=False fixes Termux — no /etc/resolv.conf on Android
    resolver = dns.resolver.Resolver(configure=False)
    resolver.nameservers = ["8.8.8.8", "1.1.1.1", "9.9.9.9"]
    resolver.timeout = 5
    resolver.lifetime = 10

    for rtype in rtypes:
        try:
            answers = resolver.resolve(domain, rtype, raise_on_no_answer=False)
            vals = []
            for r in answers:
                val = r.to_text()
                vals.append(val)
                print(f"  {G}{rtype:8}{RESET} › {W}{val}{RESET}")

            if vals:
                records[rtype] = vals

                # Extra analysis
                if rtype == "TXT":
                    for v in vals:
                        if "v=spf1" in v:
                            info(f"  SPF record found → {Y}{v}{RESET}")
                        if "google-site-verification" in v:
                            info(f"  Google Workspace detected")
                        if "MS=" in v:
                            info(f"  Microsoft 365 detected")
                if rtype == "MX":
                    for v in vals:
                        if "google" in v.lower():
                            info(f"  Mail → Google Workspace")
                        elif "outlook" in v.lower() or "protection.outlook" in v.lower():
                            info(f"  Mail → Microsoft 365")
                        elif "mxroute" in v.lower():
                            info(f"  Mail → MXroute")

        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.exception.DNSException):
            pass
        except Exception as e:
            warn(f"{rtype} lookup failed: {e}")

    return records

# ─── 3. Wayback Machine URLs ──────────────────────────────────────────────────
def get_wayback_urls(domain, limit=100):
    section("⏳  PHASE 3 — WAYBACK MACHINE ARCHIVE")
    info(f"Fetching archived URLs for {domain} (limit={limit})...")
    urls = []
    r = safe_get(
        f"https://web.archive.org/cdx/search/cdx"
        f"?url=*.{domain}/*&output=json&fl=original&collapse=urlkey&limit={limit}"
    )
    if r and r.status_code == 200:
        try:
            data = r.json()
            urls = list(set([entry[0] for entry in data[1:] if entry]))
            success(f"Found {len(urls)} archived URLs")

            # Categorize
            interesting = {
                "API endpoints": [u for u in urls if "/api/" in u or "/v1/" in u or "/v2/" in u],
                "Login pages":   [u for u in urls if "login" in u or "signin" in u or "auth" in u],
                "Admin panels":  [u for u in urls if "admin" in u or "dashboard" in u or "manage" in u],
                "Config files":  [u for u in urls if any(ext in u for ext in [".env", ".json", ".xml", ".config", ".yaml", ".yml"])],
                "Upload paths":  [u for u in urls if "upload" in u or "file" in u],
                "Backup files":  [u for u in urls if any(ext in u for ext in [".bak", ".zip", ".sql", ".tar", ".old"])],
            }

            for category, found in interesting.items():
                if found:
                    print(f"\n  {Y}{BOLD}{category} ({len(found)}){RESET}")
                    for u in found[:5]:
                        print(f"    {DIM}›{RESET} {u}")
                    if len(found) > 5:
                        print(f"    {DIM}... and {len(found)-5} more{RESET}")
        except Exception as e:
            error(f"Wayback parse error: {e}")
    return urls

# ─── 4. Tech Fingerprinting from Public Headers ───────────────────────────────
def fingerprint_tech(subdomains, limit=10):
    section("🔬  PHASE 4 — TECHNOLOGY FINGERPRINTING")
    tech_map = {}
    targets = list(subdomains)[:limit]
    info(f"Fingerprinting {len(targets)} targets via public headers...")

    header_signatures = {
        "Server": {
            "nginx":   "Nginx",
            "apache":  "Apache",
            "iis":     "Microsoft IIS",
            "cloudflare": "Cloudflare",
            "lighttpd":"LightTPD",
        },
        "X-Powered-By": {
            "php":     "PHP",
            "asp.net": "ASP.NET",
            "express": "Express.js",
            "next.js": "Next.js",
        },
        "X-Generator": {
            "wordpress": "WordPress",
            "drupal":    "Drupal",
            "joomla":    "Joomla",
        },
        "Via": {
            "cloudfront": "AWS CloudFront",
            "varnish":    "Varnish Cache",
        },
    }

    security_headers = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy",
        "Permissions-Policy",
    ]

    for target in targets:
        url = f"https://{target}"
        r = safe_get(url, timeout=8)
        if not r:
            url = f"http://{target}"
            r = safe_get(url, timeout=8)
        if not r:
            continue

        detected = []
        missing_sec = []
        headers = {k.lower(): v for k, v in r.headers.items()}

        for header, patterns in header_signatures.items():
            val = headers.get(header.lower(), "")
            for pattern, tech_name in patterns.items():
                if pattern.lower() in val.lower():
                    detected.append(tech_name)

        for sh in security_headers:
            if sh.lower() not in headers:
                missing_sec.append(sh)

        status_color = G if r.status_code < 300 else (Y if r.status_code < 400 else R)
        print(f"\n  {W}{BOLD}{target}{RESET} [{status_color}{r.status_code}{RESET}]")

        if detected:
            print(f"    {C}Tech   :{RESET} {', '.join(detected)}")

        server = r.headers.get("Server", "")
        if server:
            print(f"    {C}Server :{RESET} {server}")

        powered = r.headers.get("X-Powered-By", "")
        if powered:
            print(f"    {C}Powered:{RESET} {powered}")

        cf_ray = r.headers.get("CF-RAY", "")
        if cf_ray:
            print(f"    {Y}WAF    : Cloudflare detected{RESET}")

        if missing_sec:
            print(f"    {R}Missing security headers: {', '.join(missing_sec[:3])}{RESET}")

        tech_map[target] = {
            "status": r.status_code,
            "technologies": detected,
            "server": server,
            "powered_by": powered,
            "missing_headers": missing_sec,
        }
        time.sleep(0.5)

    return tech_map

# ─── 5. Email & Info Leakage ──────────────────────────────────────────────────
def find_email_leakage(domain):
    section("📧  PHASE 5 — EMAIL & INFO LEAKAGE")
    emails = set()
    info(f"Searching public sources for email exposure...")

    # Hunter.io (public endpoint - no key needed for basic)
    r = safe_get(f"https://api.hackertarget.com/pagelinks/?q=https://{domain}")
    if r and r.status_code == 200:
        import re
        found = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", r.text)
        emails.update(found)

    # Check robots.txt (public)
    r2 = safe_get(f"https://{domain}/robots.txt")
    if r2 and r2.status_code == 200:
        import re
        found2 = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", r2.text)
        emails.update(found2)
        disallowed = re.findall(r"Disallow:\s*(.+)", r2.text)
        if disallowed:
            print(f"\n  {Y}robots.txt Disallowed paths:{RESET}")
            for path in disallowed[:10]:
                print(f"    {DIM}›{RESET} {path.strip()}")

    # Check security.txt
    for path in ["/.well-known/security.txt", "/security.txt"]:
        r3 = safe_get(f"https://{domain}{path}")
        if r3 and r3.status_code == 200:
            success(f"security.txt found at {path}")
            import re
            found3 = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", r3.text)
            emails.update(found3)
            print(f"  {DIM}{r3.text[:300]}{RESET}")

    if emails:
        success(f"Found {len(emails)} email(s):")
        for e in emails:
            print(f"    {G}›{RESET} {e}")
    else:
        info("No emails found in public sources")

    return list(emails)

# ─── 6. Generate Report ───────────────────────────────────────────────────────
def generate_report(domain, subdomains, dns_records, wayback_urls, tech_map, emails):
    section("📄  GENERATING JSON REPORT")

    report = {
        "meta": {
            "tool":      "BSW Passive OSINT Mapper v2.0",
            "author":    "BSW",
            "target":    domain,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "mode":      "Passive — Zero Direct Target Contact",
        },
        "summary": {
            "subdomains_found": len(subdomains),
            "dns_records":      len(dns_records),
            "archived_urls":    len(wayback_urls),
            "fingerprinted":    len(tech_map),
            "emails_found":     len(emails),
        },
        "subdomains":   list(subdomains),
        "dns_records":  dns_records,
        "wayback_urls": wayback_urls[:50],
        "technology":   tech_map,
        "emails":       emails,
    }

    filename = f"bsw_osint_{domain}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    success(f"Report saved → {G}{BOLD}{filename}{RESET}")
    return filename

# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    banner()

    if len(sys.argv) < 2:
        print(f"  {W}Usage:{RESET}  python3 bsw_osint.py <domain>")
        print(f"  {DIM}Example: python3 bsw_osint.py example.com{RESET}\n")
        domain = input(f"  {C}Enter target domain:{RESET} ").strip()
        if not domain:
            error("No domain provided. Exiting.")
            sys.exit(1)
    else:
        domain = sys.argv[1].strip().lstrip("https://").lstrip("http://").split("/")[0]

    print(f"\n  {W}Target  :{RESET} {C}{domain}{RESET}")
    print(f"  {W}Started :{RESET} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  {R}⚠  Ensure you have written authorization before proceeding.{RESET}")
    print(f"\n  {DIM}Press Enter to continue or Ctrl+C to abort...{RESET}", end="")
    input()

    start = time.time()

    # Network check
    if not check_network():
        cont = input(f"  Continue anyway? (y/N): ").strip().lower()
        if cont != "y":
            sys.exit(1)

    # Run all phases
    subdomains  = enumerate_subdomains(domain)
    dns_records = get_dns_records(domain)
    wayback     = get_wayback_urls(domain)
    tech        = fingerprint_tech(subdomains)
    emails      = find_email_leakage(domain)
    report_file = generate_report(domain, subdomains, dns_records, wayback, tech, emails)

    elapsed = round(time.time() - start, 1)

    # Final summary
    print(f"""
{C}╔══════════════════════════════════════════════════════════════════╗
║  {W}{BOLD}SCAN COMPLETE — BSW OSINT MAPPER{C}                                 ║
╠══════════════════════════════════════════════════════════════════╣
║  {G}Subdomains   : {W}{len(subdomains):<10}{C}                                    ║
║  {G}DNS Records  : {W}{len(dns_records):<10}{C}                                    ║
║  {G}Archive URLs : {W}{len(wayback):<10}{C}                                    ║
║  {G}Fingerprinted: {W}{len(tech):<10}{C}                                    ║
║  {G}Emails Found : {W}{len(emails):<10}{C}                                    ║
║  {G}Time Elapsed : {W}{elapsed}s{C}                                         ║
║  {Y}Report       : {W}{report_file[:42]}{C}  ║
╚══════════════════════════════════════════════════════════════════╝{RESET}
""")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Y}[!] Scan interrupted by user.{RESET}\n")
        sys.exit(0)
