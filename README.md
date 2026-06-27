# 🛡️ BSW Passive OSINT — Attack Surface Mapper v2.0

> **By BSW | Bug Bounty & Security Research**

---

## 📌 وصف الأداة

أداة استطلاع سلبي (Passive Recon) متكاملة مكتوبة بـ Python، مصممة لمساعدة باحثي الأمن وصائدي المكافآت في **رسم خريطة سطح الهجوم** لأهداف مصرّح باختبارها — بدون أي تواصل مباشر مع الهدف.

---

## ✨ المميزات

| الميزة | التفاصيل |
|--------|----------|
| 🗺️ Subdomain Enumeration | crt.sh + HackerTarget + RapidDNS |
| 🔍 DNS Records | A, AAAA, MX, NS, TXT, CNAME, SOA |
| ⏳ Wayback Machine | أرشفة URLs مع تصنيف تلقائي |
| 🔬 Tech Fingerprinting | كشف التقنيات من HTTP Headers |
| 📧 Email Leakage | robots.txt + security.txt |
| 📄 JSON Report | تقرير منظم جاهز للتوثيق |
| 🎨 Colored Terminal | واجهة ملوّنة احترافية |
| 📱 Termux Support | يعمل على هواتف Android |

---

## ⚙️ المتطلبات

```bash
Python 3.8+
pip install requests dnspython
```

---

## 🚀 التشغيل

```bash
# تشغيل مباشر
python3 bsw_osint.py example.com

# أو بدون وسيطة (سيسأل عن الهدف)
python3 bsw_osint.py
```

**على Termux (Android):**
```bash
pkg update && pkg install python
pkg install resolv-conf
pip install requests dnspython
python3 bsw_osint.py example.com
```

---

## 📊 مثال على المخرجات

```
╔══════════════════════════════════════════════════════════════════╗
║  ██████╗ ███████╗██╗    ██╗                                      ║
║  ██╔══██╗██╔════╝██║    ██║                                      ║
║  ██████╔╝███████╗██║ █╗ ██║                                      ║
║  ██╔══██╗╚════██║██║███╗██║                                      ║
║  ██████╔╝███████║╚███╔███╔╝                                      ║
║    PASSIVE OSINT — ATTACK SURFACE MAPPER v2.0                    ║
╚══════════════════════════════════════════════════════════════════╝

[*] Checking network...        ✓ OK
[*] Querying crt.sh...         ✓ 47 subdomains
[*] Querying HackerTarget...   ✓ 31 subdomains
[*] Querying RapidDNS...       ✓ 22 subdomains

Total Unique Subdomains: 58

[+] DNS Records:
  A       › 104.21.x.x
  MX      › mail.google.com (Google Workspace detected)
  TXT     › v=spf1 ... (SPF record found)

[+] Wayback URLs: 234 archived
  API endpoints (12): /api/v1/users, /api/v2/auth ...
  Admin panels  (3):  /admin, /dashboard ...
  Config files  (2):  /config.json, /.env.bak ...

[+] Tech Fingerprint:
  sub.example.com [200]
  Tech   : Nginx, Cloudflare
  Missing: Content-Security-Policy, X-Frame-Options

[+] Report saved → bsw_osint_example.com_20260627.json
```

---

## 🗂️ هيكل ملف JSON

```json
{
  "meta": {
    "tool": "BSW Passive OSINT Mapper v2.0",
    "author": "BSW",
    "target": "example.com",
    "timestamp": "2026-06-27T11:00:00Z",
    "mode": "Passive Only"
  },
  "summary": {
    "subdomains_found": 58,
    "dns_records": 6,
    "archived_urls": 234,
    "emails_found": 3
  },
  "subdomains": ["..."],
  "dns_records": {"A": ["..."], "MX": ["..."]},
  "wayback_urls": ["..."],
  "technology": {"..."},
  "emails": ["..."]
}
```

---

## 🔒 تنبيه قانوني وأخلاقي

```
⚠️  هذه الأداة مخصصة للاستخدام في:
    ✅ برامج Bug Bounty الرسمية
    ✅ الأنظمة التي تملكها
    ✅ بيئات المختبرات (CTF, HackTheBox, TryHackMe)
    ✅ الأهداف التي لديك تصريح كتابي باختبارها

    ❌ يُحظر استخدامها على أنظمة بدون إذن
```

---

## 📈 خارطة التطوير القادمة

- [ ] Shodan API Integration
- [ ] GitHub Dorking للـ secrets
- [ ] Port scanning passive (Shodan/Censys)
- [ ] Slack/Discord notification
- [ ] HTML Report مرئي
- [ ] دعم الفحص المتوازي (Threading)

---

## 👤 المطوّر

**BSW** — Bug Bounty Researcher & Security Developer

> *"الاستطلاع الجيد يُحدد نجاح الاختبار"*

---

## ⭐ إذا أفادتك الأداة

شاركها مع مجتمع الأمن العربي وأترك تقييمك!

