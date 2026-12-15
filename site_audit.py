#!/usr/bin/env python3
"""
seo_booster.py — Continuous SEO automation for rajanpaudel.dev

Runs 8 scheduled tasks in a loop to boost search engine rankings:
  1. Search Engine Ping & Indexing  (every 4-6 hours)
  2. Web Directory Submission       (daily, each directory once)
  3. SERP Rank Monitoring           (every 12 hours)
  4. Backlink & Authority Building  (every 6 hours)
  5. Social Signal Generation       (every 2 hours)
  6. Site Health Monitoring         (every 30 minutes)
  7. AI Search Engine Optimization  (every 4 hours)
  8. Competitor Analysis            (daily)

Usage:
    python3 seo_booster.py                           # run forever
    python3 seo_booster.py --once                    # single pass, then exit
    python3 seo_booster.py --status                  # show SEO dashboard
    python3 seo_booster.py --task health             # run one task only
    python3 seo_booster.py --mark-submitted "about.me"  # mark directory done
    python3 seo_booster.py --dry-run                 # preview without requests

pip install requests beautifulsoup4 dnspython
"""

import re, json, time, random, sys, argparse, gc, traceback, socket, ssl, hashlib
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import urlparse, urlencode, quote_plus
import xml.etree.ElementTree as ET

# ═════════════════════════════════════════════════════════════════════════════
#  PATHS
# ═════════════════════════════════════════════════════════════════════════════

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR   = SCRIPT_DIR / "data"
LOG_DIR    = SCRIPT_DIR / "logs"
STATE_FILE = DATA_DIR / "seo_state.json"
LOG_FILE   = LOG_DIR / "seo_booster.log"
DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# ═════════════════════════════════════════════════════════════════════════════
#  BOT IDENTITY — same as domain_hunter.py
# ═════════════════════════════════════════════════════════════════════════════

BOT_VERSION  = "3.0"
BOT_DOMAIN   = "rajanpaudel.dev"
BOT_PAGE     = f"https://{BOT_DOMAIN}"
BOT_EMAIL    = "rajan99702@proton.me"
BOT_TOKEN    = "RajanPaudelJobSearchBot"
BOT_UA       = (
    f"Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; "
    f"compatible; {BOT_TOKEN}/{BOT_VERSION}; +{BOT_PAGE})"
)

SITE_URL    = f"https://{BOT_DOMAIN}"
SITEMAP_URL = f"{SITE_URL}/sitemap.xml"
ROBOTS_URL  = f"{SITE_URL}/robots.txt"

# IndexNow key — must also be hosted at https://rajanpaudel.dev/{INDEXNOW_KEY}.txt
INDEXNOW_KEY = "a1b2c3d4e5f6g7h8i9j0rajanpaudeldev"

# ═════════════════════════════════════════════════════════════════════════════
#  TARGET KEYWORDS
# ═════════════════════════════════════════════════════════════════════════════

TARGET_KEYWORDS_EN = [
    # Brand keywords
    "rajan paudel", "rajanpaudel.dev", "rajan paudel developer",
    "rajan paudel java developer", "rajan paudel portfolio",
    "rajan paudel software engineer", "rajan paudel osaka",
    "rajan paudel spring boot", "rajan paudel github 99702",
    "rajan paudel resume", "rajan paudel nepal developer japan",
    # Job title keywords
    "java developer osaka", "java developer japan",
    "spring boot developer japan", "spring boot developer osaka",
    "backend developer japan", "backend developer osaka",
    "java backend engineer japan", "java backend engineer osaka",
    "software engineer osaka japan", "software engineer japan hire",
    "full stack java developer japan", "full stack developer osaka",
    "java engineer osaka", "spring boot engineer osaka",
    "java developer available japan", "java developer for hire japan",
    # Technology + location
    "spring boot aws developer japan", "java microservices developer osaka",
    "fintech developer japan", "payment systems developer japan",
    "java angular developer osaka", "java react developer japan",
    "java docker kubernetes developer", "aws java developer osaka",
    "java spring cloud developer japan", "java developer visa japan",
    # Recruiter intent keywords
    "hire java developer japan", "hire java developer osaka",
    "hire spring boot developer japan", "java developer looking for job japan",
    "software engineer looking for work osaka", "java developer open to work japan",
    "freelance java developer osaka", "contract java developer japan",
    # Nepal origin keywords
    "nepal developer in japan", "nepali software engineer osaka",
    "nepal java developer japan", "nepali engineer japan",
    # Company-specific experience
    "fonepay developer", "nchl developer", "kanezen developer",
    "fintech developer nepal japan", "payment gateway developer asia",
]

TARGET_KEYWORDS_JP = [
    # Direct name searches
    "ラジャン パウデル", "パウデル ラジャン", "Rajan Paudel",
    "ラジャンパウデル エンジニア", "パウデルラジャン 開発者",
    # Job title keywords (Japanese)
    "Java開発者 大阪", "Javaエンジニア 大阪", "Javaエンジニア 日本",
    "バックエンドエンジニア 日本", "バックエンドエンジニア 大阪",
    "Spring Boot エンジニア 大阪", "Spring Boot エンジニア 日本",
    "Javaバックエンド 日本", "Javaバックエンド 大阪",
    "ソフトウェアエンジニア 大阪", "ソフトウェアエンジニア 日本",
    "フルスタックエンジニア 大阪", "フルスタックエンジニア 日本",
    "Javaフルスタック 大阪", "Java開発 大阪 求人",
    # Technology keywords (Japanese)
    "Spring Boot 開発者 大阪", "AWS Java エンジニア 日本",
    "マイクロサービス エンジニア 大阪", "フィンテック エンジニア 日本",
    "決済システム 開発者 大阪", "Java Docker Kubernetes 大阪",
    "Angular Java エンジニア", "React Spring Boot エンジニア",
    # Recruiter intent (Japanese)
    "Java エンジニア 採用 大阪", "Java 開発者 募集 日本",
    "バックエンド エンジニア 採用", "Spring Boot エンジニア 求人",
    "外国人 エンジニア 大阪", "外国人 Java 開発者 日本",
    "ネパール エンジニア 日本", "ネパール 開発者 大阪",
    # Generic high-volume (Japanese)
    "Javaエンジニア ポートフォリオ", "エンジニア ポートフォリオ サイト",
    "Java 開発者 ポートフォリオ", "Spring Boot ポートフォリオ",
    # Natural language (how Japanese recruiters actually search)
    "大阪 Java できるエンジニア", "Spring Boot 経験 エンジニア 大阪",
    "Java 即戦力 大阪", "バックエンド 即戦力 エンジニア",
]

# AI crawlers that should NOT be blocked in robots.txt
AI_CRAWLERS = [
    "GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended",
    "CCBot", "anthropic-ai", "Bytespider", "cohere-ai",
    "Googlebot", "Bingbot", "Slurp", "DuckDuckBot",
]

# Browser UAs for SERP scraping (search engines block bot UAs)
BROWSER_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:128.0) Gecko/20100101 Firefox/128.0",
]

# ═════════════════════════════════════════════════════════════════════════════
#  TASK SCHEDULE (minutes)
# ═════════════════════════════════════════════════════════════════════════════

TASK_SCHEDULE = {
    "site_health":          30,      # every 30 min
    "social_signals":       120,     # every 2 hours
    "ping_indexing":        240,     # every 4 hours (+ random up to 2h)
    "ai_seo":               240,     # every 4 hours
    "cache_warming":        180,     # every 3 hours
    "backlink_building":    360,     # every 6 hours
    "japanese_domination":  480,     # every 8 hours
    "serp_monitoring":      720,     # every 12 hours
    "entity_building":      720,     # every 12 hours
    "content_distribution": 1440,    # daily
    "directory_submit":     1440,    # daily
    "competitor_analysis":  1440,    # daily
    "keyword_explosion":    1440,    # daily
    "structured_data":      720,     # every 12 hours
    "broken_links":         1440,    # daily
    "multi_engine_index":   480,     # every 8 hours
    "security_headers":     1440,    # daily
    "rich_preview":         1440,    # daily
    "ghost_presence":       360,     # every 6 hours
    "phantom_crawl_bait":   480,     # every 8 hours
    "knowledge_graph":      1440,    # daily
}

# ═════════════════════════════════════════════════════════════════════════════
#  WEB DIRECTORIES — submission targets
# ═════════════════════════════════════════════════════════════════════════════

DIRECTORIES = [
    # Developer Profiles
    {"name": "dev.to",         "url": "https://dev.to",                    "type": "developer",  "instructions": "Sign up at dev.to, create profile, add website link. Write tech articles."},
    {"name": "hashnode",       "url": "https://hashnode.com",              "type": "developer",  "instructions": "Create blog at hashnode.com, add custom domain or link to rajanpaudel.dev."},
    {"name": "medium",         "url": "https://medium.com",               "type": "developer",  "instructions": "Sign up at medium.com, create profile with website link. Write articles."},
    {"name": "stackoverflow",  "url": "https://stackoverflow.com",        "type": "developer",  "instructions": "Update SO profile with website URL in bio."},
    {"name": "github",         "url": "https://github.com",               "type": "developer",  "instructions": "Ensure GitHub profile has website URL set to rajanpaudel.dev."},
    {"name": "gitlab",         "url": "https://gitlab.com",               "type": "developer",  "instructions": "Create GitLab profile, add website link."},
    {"name": "bitbucket",      "url": "https://bitbucket.org",            "type": "developer",  "instructions": "Create Bitbucket profile, add website link."},
    {"name": "npm",            "url": "https://npmjs.com",                "type": "developer",  "instructions": "Publish a small npm package with homepage set to rajanpaudel.dev."},
    {"name": "codepen",        "url": "https://codepen.io",               "type": "developer",  "instructions": "Create CodePen profile with website link."},
    {"name": "replit",         "url": "https://replit.com",               "type": "developer",  "instructions": "Create Replit profile with website link."},
    {"name": "hackernoon",     "url": "https://hackernoon.com",           "type": "developer",  "instructions": "Submit tech articles to HackerNoon with author bio linking to site."},

    # General Profiles
    {"name": "about.me",       "url": "https://about.me",                 "type": "profile",    "instructions": "Create profile at about.me/rajanpaudel with website link."},
    {"name": "gravatar",       "url": "https://gravatar.com",             "type": "profile",    "instructions": "Create Gravatar profile with website link."},
    {"name": "linkedin",       "url": "https://linkedin.com",             "type": "profile",    "instructions": "Ensure LinkedIn profile has website URL in contact info."},
    {"name": "wellfound",      "url": "https://wellfound.com",            "type": "profile",    "instructions": "Create Wellfound (AngelList) profile with website link."},
    {"name": "crunchbase",     "url": "https://crunchbase.com",           "type": "profile",    "instructions": "Create personal Crunchbase profile if eligible."},
    {"name": "behance",        "url": "https://behance.net",              "type": "profile",    "instructions": "Create Behance profile with website link."},
    {"name": "dribbble",       "url": "https://dribbble.com",             "type": "profile",    "instructions": "Create Dribbble profile with website link."},

    # Business Directories
    {"name": "google_business", "url": "https://business.google.com",     "type": "business",   "instructions": "Create Google Business Profile for freelance/consulting."},
    {"name": "bing_places",    "url": "https://bingplaces.com",           "type": "business",   "instructions": "Create Bing Places listing."},
    {"name": "yelp",           "url": "https://yelp.com",                 "type": "business",   "instructions": "Create Yelp business page if applicable."},
    {"name": "yellowpages",    "url": "https://yellowpages.com",          "type": "business",   "instructions": "List on Yellow Pages."},

    # Japanese Directories & Job Platforms (CRITICAL for Japanese market)
    {"name": "yahoo_japan_biz", "url": "https://business.yahoo.co.jp",    "type": "japan",      "instructions": "Create Yahoo Japan Business listing."},
    {"name": "itown_page",     "url": "https://itp.ne.jp",               "type": "japan",      "instructions": "List on iTownPage (iタウンページ) Japanese business directory."},
    {"name": "ekiten",         "url": "https://www.ekiten.jp",            "type": "japan",      "instructions": "Create listing on Ekiten (エキテン) Japanese review site."},
    {"name": "hotpepper",      "url": "https://www.hotpepper.jp",         "type": "japan",      "instructions": "List on HotPepper if applicable."},
    {"name": "qiita",          "url": "https://qiita.com",               "type": "japan",      "instructions": "Create Qiita account. Write 3+ Java/Spring Boot articles IN JAPANESE. Link to rajanpaudel.dev in every article."},
    {"name": "zenn",           "url": "https://zenn.dev",                 "type": "japan",      "instructions": "Create Zenn.dev account. Write technical articles in Japanese. Super popular among JP devs."},
    {"name": "connpass",       "url": "https://connpass.com",             "type": "japan",      "instructions": "Create connpass profile. Join Osaka/Kansai Java/Spring Boot meetup groups."},
    {"name": "wantedly",       "url": "https://www.wantedly.com",         "type": "japan",      "instructions": "CRITICAL: Create Wantedly profile. #1 Japanese job platform. Add rajanpaudel.dev link everywhere."},
    {"name": "green_jp",       "url": "https://www.green-japan.com",      "type": "japan",      "instructions": "Create Green profile — major Japanese IT job platform. Link portfolio."},
    {"name": "forkwell",       "url": "https://forkwell.com",             "type": "japan",      "instructions": "Create Forkwell portfolio — Japanese dev career platform. Shows GitHub stats."},
    {"name": "findy",          "url": "https://findy-code.io",            "type": "japan",      "instructions": "Create Findy profile — scores your GitHub and matches with Japanese companies."},
    {"name": "paiza",          "url": "https://paiza.jp",                 "type": "japan",      "instructions": "Create Paiza account, take coding tests, link portfolio. Japanese dev platform."},
    {"name": "levtech",        "url": "https://freelance.levtech.jp",     "type": "japan",      "instructions": "Register on LevTech Freelance — major Japanese IT freelance platform."},
    {"name": "type_jp",        "url": "https://type.jp",                  "type": "japan",      "instructions": "Create type.jp profile — Japanese engineer job site."},
    {"name": "doda",           "url": "https://doda.jp",                  "type": "japan",      "instructions": "Register on Doda — one of Japan's largest job platforms."},
    {"name": "bizreach",       "url": "https://www.bizreach.jp",          "type": "japan",      "instructions": "Create BizReach profile — premium Japanese headhunting platform."},
    {"name": "note_com",       "url": "https://note.com",                 "type": "japan",      "instructions": "Create note.com account. Write personal/career story in Japanese. Very popular."},
    {"name": "teratail",       "url": "https://teratail.com",             "type": "japan",      "instructions": "Answer Java/Spring Boot questions on Teratail (Japanese Stack Overflow). Link profile."},
    {"name": "hatena",         "url": "https://hatenablog.com",           "type": "japan",      "instructions": "Create Hatena Blog. Write tech articles in Japanese. Strong SEO domain."},
    {"name": "speakerdeck",    "url": "https://speakerdeck.com",          "type": "japan",      "instructions": "Upload presentation slides about your tech talks. Link to portfolio."},
    {"name": "doorkeeper",     "url": "https://www.doorkeeper.jp",        "type": "japan",      "instructions": "Join Osaka tech communities on Doorkeeper. Profile links back to site."},
    {"name": "lapras",         "url": "https://lapras.com",               "type": "japan",      "instructions": "Create LAPRAS profile — aggregates your tech activity for Japanese recruiters."},
    {"name": "offers",         "url": "https://offers.jp",                "type": "japan",      "instructions": "Register on Offers — Japanese side-project/副業 matching platform."},
    {"name": "youtrust",       "url": "https://youtrust.jp",              "type": "japan",      "instructions": "Create YOUTrust profile — Japanese career SNS. Growing fast."},

    # Tech Directories
    {"name": "producthunt",    "url": "https://producthunt.com",          "type": "tech",       "instructions": "Create ProductHunt maker profile with website link."},
    {"name": "alternativeto",  "url": "https://alternativeto.net",        "type": "tech",       "instructions": "Submit any tools/projects to AlternativeTo."},
    {"name": "saashub",        "url": "https://saashub.com",              "type": "tech",       "instructions": "List any SaaS projects on SaaSHub."},
    {"name": "devpost",        "url": "https://devpost.com",              "type": "tech",       "instructions": "Create Devpost profile, submit hackathon projects."},
    {"name": "f6s",            "url": "https://f6s.com",                  "type": "tech",       "instructions": "Create F6S profile for startup/tech networking."},
    {"name": "leetcode",       "url": "https://leetcode.com",             "type": "tech",       "instructions": "Create LeetCode profile with website link. Solve problems for credibility."},
    {"name": "hackerrank",     "url": "https://hackerrank.com",           "type": "tech",       "instructions": "Create HackerRank profile with website link. Take Java certification."},
    {"name": "kaggle",         "url": "https://kaggle.com",               "type": "tech",       "instructions": "Create Kaggle profile with website link."},

    # SEO & Web Directories
    {"name": "dmoz_alternative","url": "https://curlie.org",              "type": "directory",  "instructions": "Submit site to Curlie.org (DMOZ successor) open directory."},
    {"name": "jasmine_dir",    "url": "https://jasminedirectory.com",     "type": "directory",  "instructions": "Submit to Jasmine Directory (human-reviewed)."},
    {"name": "botw",           "url": "https://botw.org",                 "type": "directory",  "instructions": "Submit to Best of the Web directory."},
    {"name": "spoke",          "url": "https://www.spoke.com",            "type": "directory",  "instructions": "Create Spoke profile — professional networking directory."},

    # Google Stacking Properties (HIGH IMPACT for Google rankings)
    {"name": "google_sites",   "url": "https://sites.google.com",         "type": "google",     "instructions": "Create Google Sites page about yourself linking to rajanpaudel.dev. Google trusts its own properties."},
    {"name": "google_scholar", "url": "https://scholar.google.com",       "type": "google",     "instructions": "If you have any publications/papers, create Google Scholar profile."},
    {"name": "google_dev",     "url": "https://developers.google.com",    "type": "google",     "instructions": "Create Google Developers profile if possible."},
    {"name": "youtube",        "url": "https://youtube.com",              "type": "google",     "instructions": "Upload self-intro videos (EN+JP) to YouTube. Link rajanpaudel.dev in description. YouTube = Google's property."},
    {"name": "blogger",        "url": "https://www.blogger.com",          "type": "google",     "instructions": "Create Blogger blog with tech articles linking to rajanpaudel.dev. Google property = trusted backlink."},
    {"name": "google_maps",    "url": "https://maps.google.com",          "type": "google",     "instructions": "Add yourself to Google Maps as a freelance consultant in Osaka."},
]

# ═════════════════════════════════════════════════════════════════════════════
#  MEGA PING ENDPOINTS — every ping service on the internet
# ═════════════════════════════════════════════════════════════════════════════

PING_SERVICES = [
    # Google
    "https://www.google.com/ping?sitemap={sitemap}",
    # Bing
    "https://www.bing.com/ping?sitemap={sitemap}",
    # Yandex
    "https://blogs.yandex.ru/pings/?status=success&url={url}",
    # Ask.com
    "https://submissions.ask.com/ping?sitemap={sitemap}",
    # Moreover
    "https://api.moreover.com/ping?u={url}",
    # Feedburner
    "https://feedburner.google.com/fb/a/pingSubmit?bloglink={url}",
    # PubSubHubbub (WebSub) — notifies feed subscribers
    "https://pubsubhubbub.appspot.com/publish",
    # Blog search engines
    "https://blogsearch.google.com/ping/RPC2",
    "https://rpc.pingomatic.com/",
    "https://ping.blo.gs/",
    "https://rpc.twingly.com/",
    "https://www.feedsubmitter.com/",
    "https://ping.feedburner.com/",
]

# ═════════════════════════════════════════════════════════════════════════════
#  PROFILE DATA — extracted from rajanpaudel.dev (for entity building)
# ═════════════════════════════════════════════════════════════════════════════

PROFILE = {
    "name": "Rajan Paudel",
    "name_jp": "パウデル ラジャン",
    "title": "Java Full-Stack Software Engineer",
    "title_jp": "Javaフルスタックソフトウェアエンジニア",
    "location": "Osaka, Japan",
    "location_jp": "大阪、日本",
    "email": "public@rajanpaudel.dev",
    "email2": "rajan99702@proton.me",
    "website": "https://rajanpaudel.dev",
    "github": "https://github.com/99702",
    "linkedin": "https://linkedin.com/in/rajan99702",
    "stackoverflow": "https://stackoverflow.com/users/16830299/rajanboy",
    "twitter": "@rajan99702",
    "origin": "Nepal",
    "languages": ["English", "Japanese", "Nepali", "Hindi"],
    "skills": [
        "Java", "Spring Boot", "Spring Cloud", "Spring MVC", "Spring Batch",
        "Angular", "React", "TypeScript", "JavaScript",
        "AWS (ECS, RDS, Amplify, VPC, ALB, S3, IAM)",
        "Docker", "Kubernetes", "GitHub Actions",
        "MySQL", "PostgreSQL", "Oracle", "MongoDB",
        "Microservices", "REST API", "SOAP/WSDL",
        "Hibernate", "JPA", "ActiveMQ",
    ],
    "experience": [
        {"role": "System Engineer", "company": "Kanezen Co Ltd", "location": "Osaka, Japan", "period": "Apr 2025 - Present", "url": "https://kanezen.com"},
        {"role": "Java Developer", "company": "Nepal Clearing House Limited", "location": "Kathmandu, Nepal", "period": "Jan 2024 - Nov 2024", "url": "https://nchl.com.np"},
        {"role": "Software Engineer", "company": "Fonepay", "location": "Kathmandu, Nepal", "period": "Jul 2022 - Jan 2024", "url": "https://fonepay.com"},
    ],
    "education": "CDCSIT (Tribhuvan University)",
    "certifications": ["Udacity LDLJ99RL", "Coursera 2GDVB9YK5FW4"],
    "specialties": ["Fintech", "Payment Systems", "Banking Infrastructure", "Cross-border Payments"],
    "geo": {"lat": "34.6587", "lon": "135.5064"},
}

# ═════════════════════════════════════════════════════════════════════════════
#  LAZY IMPORTS
# ═════════════════════════════════════════════════════════════════════════════

_requests = None
_bs4 = None

def get_requests():
    global _requests
    if _requests is None:
        import requests as r
        _requests = r
    return _requests

def get_bs4():
    global _bs4
    if _bs4 is None:
        import bs4
        _bs4 = bs4
    return _bs4

# ═════════════════════════════════════════════════════════════════════════════
#  LOGGING
# ═════════════════════════════════════════════════════════════════════════════

_start_time = time.time()

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass

# ═════════════════════════════════════════════════════════════════════════════
#  INTERNET CHECK — same as smtp_sender.py
# ═════════════════════════════════════════════════════════════════════════════

def has_internet() -> bool:
    import socket as _sock
    for host in ("8.8.8.8", "1.1.1.1"):
        try:
            s = _sock.create_connection((host, 53), timeout=3)
            s.close()
            return True
        except OSError:
            continue
    return False

def wait_for_internet():
    if has_internet():
        return
    log("  !! Internet down — pausing. Will auto-resume when back.")
    while not has_internet():
        time.sleep(10)
    log("  !! Internet is back — resuming.")

# ═════════════════════════════════════════════════════════════════════════════
#  RATE LIMIT TRACKING
# ═════════════════════════════════════════════════════════════════════════════

_retry_after = {}  # domain → timestamp when we can retry

def _check_retry(domain):
    return time.time() >= _retry_after.get(domain, 0)

def _set_retry(domain, seconds):
    _retry_after[domain] = time.time() + seconds

# ═════════════════════════════════════════════════════════════════════════════
#  HTTP HELPERS
# ═════════════════════════════════════════════════════════════════════════════

def bot_headers():
    """RFC-compliant bot headers for legitimate site checks."""
    return {
        "User-Agent": BOT_UA,
        "From": BOT_EMAIL,
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "Keep-alive",
        "X-Bot-Purpose": "seo-monitoring",
        "X-Bot-Contact": BOT_EMAIL,
        "X-Bot-Info": BOT_PAGE,
    }

def browser_headers():
    """Browser-like headers for SERP scraping."""
    return {
        "User-Agent": random.choice(BROWSER_UAS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,ja;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

def safe_fetch(url, timeout=10, use_bot=True):
    """Fetch URL with rate-limit respect. Returns response text or None."""
    try:
        domain = urlparse(url).netloc.lower()
        if not _check_retry(domain):
            return None
        headers = bot_headers() if use_bot else browser_headers()
        r = get_requests().get(url, headers=headers, timeout=timeout, allow_redirects=True)
        if r.status_code in (429, 503):
            retry = r.headers.get("Retry-After", "60")
            try:
                secs = int(retry)
            except ValueError:
                secs = 60
            _set_retry(domain, min(secs, 300))
            r.close()
            return None
        if r.status_code == 200:
            text = r.text
            r.close()
            return text
        r.close()
    except Exception:
        pass
    return None

def safe_fetch_status(url, timeout=10, use_bot=True):
    """Fetch URL and return (status_code, response_time_ms, text). Returns (0, 0, None) on error."""
    try:
        domain = urlparse(url).netloc.lower()
        if not _check_retry(domain):
            return (0, 0, None)
        headers = bot_headers() if use_bot else browser_headers()
        start = time.time()
        r = get_requests().get(url, headers=headers, timeout=timeout, allow_redirects=True)
        elapsed_ms = int((time.time() - start) * 1000)
        if r.status_code in (429, 503):
            retry = r.headers.get("Retry-After", "60")
            try:
                secs = int(retry)
            except ValueError:
                secs = 60
            _set_retry(domain, min(secs, 300))
            r.close()
            return (r.status_code, elapsed_ms, None)
        text = r.text
        status = r.status_code
        r.close()
        return (status, elapsed_ms, text)
    except Exception:
        return (0, 0, None)

# ═════════════════════════════════════════════════════════════════════════════
#  STATE MANAGEMENT
# ═════════════════════════════════════════════════════════════════════════════

DEFAULT_STATE = {
    "last_run": {},
    "directories_submitted": [],
    "rankings_history": [],
    "health_checks": [],
    "ping_log": [],
    "backlink_opportunities": [],
    "competitor_profiles": [],
    "schema_recommendations": [],
    "jp_platform_presence": {},
    "articles_written": [],
    "content_distributed": [],
    "keyword_variations": 0,
    "easy_win_keywords": [],
    "pass_num": 0,
    "structured_data_checks": [],
    "broken_links_found": [],
    "multi_engine_pings": [],
    "security_header_checks": [],
    "rich_preview_checks": [],
}

def load_state():
    try:
        with open(STATE_FILE) as f:
            state = json.load(f)
        # Ensure all keys exist
        for k, v in DEFAULT_STATE.items():
            if k not in state:
                state[k] = v if not isinstance(v, list) else list(v)
        return state
    except Exception:
        return json.loads(json.dumps(DEFAULT_STATE))

def save_state(state):
    # Cap arrays to prevent unbounded growth
    for key in ("rankings_history", "health_checks", "ping_log",
                "backlink_opportunities", "competitor_profiles",
                "ghost_presence", "phantom_crawl_bait", "knowledge_graph_seeding"):
        if len(state.get(key, [])) > 1000:
            state[key] = state[key][-1000:]
    try:
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass

def is_task_due(state, task_name):
    """Check if a task is due based on its schedule."""
    last = state["last_run"].get(task_name, 0)
    interval = TASK_SCHEDULE.get(task_name, 9999)
    # Add some randomness for ping_indexing (4-6h range)
    if task_name == "ping_indexing":
        interval += random.randint(0, 120)
    elapsed_min = (time.time() - last) / 60
    return elapsed_min >= interval


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 1: SEARCH ENGINE PING & INDEXING (every 4-6 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _fetch_sitemap_urls():
    """Parse sitemap.xml and return list of URLs."""
    text = safe_fetch(SITEMAP_URL, timeout=15)
    if not text:
        return [SITE_URL]
    urls = []
    try:
        root = ET.fromstring(text)
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        for loc in root.findall('.//sm:loc', ns):
            if loc.text:
                urls.append(loc.text.strip())
        # Try without namespace too
        if not urls:
            for loc in root.iter():
                if loc.tag.endswith('loc') and loc.text:
                    urls.append(loc.text.strip())
    except ET.ParseError:
        # Try regex fallback
        for m in re.findall(r'<loc>(https?://[^<]+)</loc>', text):
            urls.append(m)
    if not urls:
        urls = [SITE_URL]
    return urls

def ping_google_sitemap(dry_run=False):
    url = f"https://www.google.com/ping?sitemap={quote_plus(SITEMAP_URL)}"
    log(f"    Pinging Google sitemap: {url}")
    if dry_run:
        return "dry_run"
    text = safe_fetch(url, timeout=15)
    return "ok" if text is not None else "failed"

def ping_bing_sitemap(dry_run=False):
    url = f"https://www.bing.com/ping?sitemap={quote_plus(SITEMAP_URL)}"
    log(f"    Pinging Bing sitemap: {url}")
    if dry_run:
        return "dry_run"
    text = safe_fetch(url, timeout=15)
    return "ok" if text is not None else "failed"

def ping_yandex(dry_run=False):
    url = f"https://blogs.yandex.ru/pings/?status=success&url={quote_plus(SITE_URL)}"
    log(f"    Pinging Yandex: {url}")
    if dry_run:
        return "dry_run"
    text = safe_fetch(url, timeout=15)
    return "ok" if text is not None else "failed"

def submit_indexnow(dry_run=False):
    """Submit all sitemap URLs via IndexNow protocol (Bing, Yandex, Seznam, Naver)."""
    urls = _fetch_sitemap_urls()
    log(f"    IndexNow: submitting {len(urls)} URLs")
    if dry_run:
        for u in urls[:5]:
            log(f"      [dry-run] {u}")
        return "dry_run"

    payload = {
        "host": BOT_DOMAIN,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
        "urlList": urls[:10000],  # IndexNow max 10k per request
    }

    endpoints = [
        "https://api.indexnow.org/indexnow",
        "https://www.bing.com/indexnow",
        "https://yandex.com/indexnow",
    ]

    results = []
    for endpoint in endpoints:
        try:
            r = get_requests().post(
                endpoint,
                json=payload,
                headers={"Content-Type": "application/json; charset=utf-8"},
                timeout=15
            )
            status = "ok" if r.status_code in (200, 202) else f"http_{r.status_code}"
            log(f"      {endpoint}: {status}")
            results.append(status)
            r.close()
        except Exception as e:
            log(f"      {endpoint}: error ({e})")
            results.append("error")
        time.sleep(2)

    return ",".join(results)

def ping_pingomatic(dry_run=False):
    """Ping Pingomatic to notify multiple blog/search services."""
    url = (
        f"https://pingomatic.com/ping/?"
        f"title={quote_plus('Rajan Paudel - Java Backend Developer')}"
        f"&blogurl={quote_plus(SITE_URL)}"
        f"&rssurl={quote_plus(SITE_URL + '/rss.xml')}"
        f"&chk_blogs=on&chk_feedburner=on&chk_newsgator=on"
        f"&chk_technorati=on&chk_bloglines=on&chk_google=on"
    )
    log(f"    Pinging Pingomatic")
    if dry_run:
        return "dry_run"
    text = safe_fetch(url, timeout=15)
    return "ok" if text is not None else "failed"

def task_ping_indexing(state, dry_run=False):
    """Ping all search engines with sitemap + IndexNow submission."""
    log("  ── SEARCH ENGINE PING & INDEXING ──")

    results = {}
    results["google"] = ping_google_sitemap(dry_run)
    time.sleep(2)
    results["bing"] = ping_bing_sitemap(dry_run)
    time.sleep(2)
    results["yandex"] = ping_yandex(dry_run)
    time.sleep(2)
    results["indexnow"] = submit_indexnow(dry_run)

    state["ping_log"].append({
        "timestamp": datetime.now().isoformat(),
        "results": results,
    })

    ok_count = sum(1 for v in results.values() if "ok" in str(v))
    log(f"  Pings complete: {ok_count}/{len(results)} successful")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 2: WEB DIRECTORY SUBMISSION (daily)
# ═════════════════════════════════════════════════════════════════════════════

def task_directory_submit(state, dry_run=False):
    """Check directory submission status and log instructions for pending ones."""
    log("  ── WEB DIRECTORY SUBMISSION ──")

    submitted = set(state.get("directories_submitted", []))
    pending = [d for d in DIRECTORIES if d["name"] not in submitted]
    done = len(submitted)
    total = len(DIRECTORIES)

    log(f"  Directories: {done}/{total} submitted")

    if not pending:
        log("  All directories submitted!")
        return

    # Group by type
    by_type = {}
    for d in pending:
        by_type.setdefault(d["type"], []).append(d)

    log(f"\n  ┌─ PENDING SUBMISSIONS ({len(pending)} remaining) ─────────")
    for dtype, dirs in by_type.items():
        log(f"  │")
        log(f"  │ [{dtype.upper()}]")
        for d in dirs:
            log(f"  │   ▸ {d['name']:20s} {d['url']}")
            log(f"  │     {d['instructions']}")
    log(f"  └────────────────────────────────────────────────────")
    log(f"  Use: python3 seo_booster.py --mark-submitted \"<name>\" to mark as done")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 3: SERP RANK MONITORING (every 12 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _scrape_serp_google(keyword, lang="en", country=""):
    """Scrape Google search results and return list of URLs."""
    params = {"q": keyword, "num": "100"}
    if lang == "ja":
        params["hl"] = "ja"
        params["gl"] = "jp"
        base = "https://www.google.co.jp/search"
    else:
        params["hl"] = "en"
        base = "https://www.google.com/search"

    url = f"{base}?{urlencode(params)}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return []

    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")
    results = []

    # Extract URLs from search results
    for a in soup.find_all("a", href=True):
        href = a["href"]
        # Google wraps URLs in /url?q= redirects
        if "/url?q=" in href:
            actual = href.split("/url?q=")[1].split("&")[0]
            if actual.startswith("http"):
                results.append(actual)
        elif href.startswith("http") and "google." not in href:
            results.append(href)

    return results

def _scrape_serp_bing(keyword):
    """Scrape Bing search results and return list of URLs."""
    url = f"https://www.bing.com/search?{urlencode({'q': keyword, 'count': '50'})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return []

    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")
    results = []

    for li in soup.find_all("li", class_="b_algo"):
        a = li.find("a", href=True)
        if a and a["href"].startswith("http"):
            results.append(a["href"])

    # Fallback: find all links
    if not results:
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("http") and "bing.com" not in href and "microsoft.com" not in href:
                results.append(href)

    return results

def _scrape_serp_yahoo_jp(keyword):
    """Scrape Yahoo Japan search results."""
    url = f"https://search.yahoo.co.jp/search?{urlencode({'p': keyword, 'n': '50'})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return []

    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")
    results = []

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("http") and "yahoo.co.jp" not in href and "yahoo.com" not in href:
            results.append(href)

    return results

def _find_position(results, target_domain="rajanpaudel.dev"):
    """Find position of target domain in search results. Returns -1 if not found."""
    for i, url in enumerate(results):
        if target_domain in url.lower():
            return i + 1  # 1-indexed
    return -1

def _get_previous_rank(state, engine, keyword):
    """Get the most recent ranking for this engine+keyword combo."""
    for entry in reversed(state.get("rankings_history", [])):
        if entry.get("engine") == engine and entry.get("keyword") == keyword:
            return entry.get("position", -1)
    return -1

def _trend_arrow(current, previous):
    """Return trend arrow: ↑ improved, ↓ dropped, → same, NEW if first check."""
    if previous == -1 and current == -1:
        return "—"
    if previous == -1:
        return "NEW"
    if current == -1:
        return "GONE"
    if current < previous:
        return f"↑{previous - current}"
    if current > previous:
        return f"↓{current - previous}"
    return "→"

def task_serp_monitoring(state, dry_run=False):
    """Check search engine rankings for target keywords."""
    log("  ── SERP RANK MONITORING ──")

    if dry_run:
        log("  [dry-run] Would check rankings for:")
        for kw in TARGET_KEYWORDS_EN[:3]:
            log(f"    - \"{kw}\" on Google, Bing, Yahoo JP")
        for kw in TARGET_KEYWORDS_JP[:2]:
            log(f"    - \"{kw}\" on Google JP, Yahoo JP")
        return

    all_checks = []

    # English keywords on Google + Bing
    for keyword in TARGET_KEYWORDS_EN:
        # Google
        log(f"    Google: \"{keyword}\"")
        results = _scrape_serp_google(keyword, lang="en")
        pos = _find_position(results)
        prev = _get_previous_rank(state, "google", keyword)
        trend = _trend_arrow(pos, prev)
        pos_str = f"#{pos}" if pos > 0 else "100+"
        log(f"      → {pos_str} ({trend})")
        all_checks.append({"engine": "google", "keyword": keyword, "position": pos})
        state["rankings_history"].append({
            "timestamp": datetime.now().isoformat(),
            "engine": "google",
            "keyword": keyword,
            "position": pos,
        })
        time.sleep(random.uniform(12, 25))

        # Bing
        log(f"    Bing: \"{keyword}\"")
        results = _scrape_serp_bing(keyword)
        pos = _find_position(results)
        prev = _get_previous_rank(state, "bing", keyword)
        trend = _trend_arrow(pos, prev)
        pos_str = f"#{pos}" if pos > 0 else "50+"
        log(f"      → {pos_str} ({trend})")
        all_checks.append({"engine": "bing", "keyword": keyword, "position": pos})
        state["rankings_history"].append({
            "timestamp": datetime.now().isoformat(),
            "engine": "bing",
            "keyword": keyword,
            "position": pos,
        })
        time.sleep(random.uniform(12, 25))

    # Japanese keywords on Google JP + Yahoo JP
    for keyword in TARGET_KEYWORDS_JP:
        # Google JP
        log(f"    Google JP: \"{keyword}\"")
        results = _scrape_serp_google(keyword, lang="ja")
        pos = _find_position(results)
        prev = _get_previous_rank(state, "google_jp", keyword)
        trend = _trend_arrow(pos, prev)
        pos_str = f"#{pos}" if pos > 0 else "100+"
        log(f"      → {pos_str} ({trend})")
        all_checks.append({"engine": "google_jp", "keyword": keyword, "position": pos})
        state["rankings_history"].append({
            "timestamp": datetime.now().isoformat(),
            "engine": "google_jp",
            "keyword": keyword,
            "position": pos,
        })
        time.sleep(random.uniform(15, 30))

        # Yahoo Japan
        log(f"    Yahoo JP: \"{keyword}\"")
        results = _scrape_serp_yahoo_jp(keyword)
        pos = _find_position(results)
        prev = _get_previous_rank(state, "yahoo_jp", keyword)
        trend = _trend_arrow(pos, prev)
        pos_str = f"#{pos}" if pos > 0 else "50+"
        log(f"      → {pos_str} ({trend})")
        all_checks.append({"engine": "yahoo_jp", "keyword": keyword, "position": pos})
        state["rankings_history"].append({
            "timestamp": datetime.now().isoformat(),
            "engine": "yahoo_jp",
            "keyword": keyword,
            "position": pos,
        })
        time.sleep(random.uniform(15, 30))

    # Summary
    found = [c for c in all_checks if c["position"] > 0]
    log(f"\n  Rankings found: {len(found)}/{len(all_checks)} keywords on SERPs")
    for c in found:
        log(f"    {c['engine']:12s} \"{c['keyword']}\" → #{c['position']}")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 4: BACKLINK & AUTHORITY BUILDING (every 6 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _check_indexed_pages():
    """Check how many pages are indexed via site: query."""
    url = f"https://www.google.com/search?{urlencode({'q': f'site:{BOT_DOMAIN}'})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return -1

    # Look for "About X results" text
    m = re.search(r'About\s+([\d,]+)\s+results', text)
    if m:
        return int(m.group(1).replace(",", ""))

    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")
    stats = soup.find("div", id="result-stats")
    if stats:
        m = re.search(r'([\d,]+)', stats.get_text())
        if m:
            return int(m.group(1).replace(",", ""))
    return -1

def _find_forum_opportunities(keyword):
    """Search for forums/communities discussing relevant topics."""
    query = f'"{keyword}" (forum OR community OR discussion) (java OR "spring boot" OR developer)'
    url = f"https://www.google.com/search?{urlencode({'q': query, 'num': '20'})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return []

    opportunities = []
    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/url?q=" in href:
            actual = href.split("/url?q=")[1].split("&")[0]
            if any(site in actual for site in ["reddit.com", "dev.to", "hashnode.com",
                                                 "stackoverflow.com", "qiita.com", "zenn.dev",
                                                 "discourse", "forum", "community"]):
                opportunities.append(actual)

    return list(set(opportunities))[:10]

def _find_resource_pages():
    """Search for resource/link pages where we could get listed."""
    queries = [
        '"java developer" "resources" OR "links" OR "directory"',
        '"spring boot" "developer portfolio" OR "awesome" OR "list"',
        '"developer" "osaka" OR "japan" "portfolio" OR "blog"',
    ]
    pages = []
    for q in queries:
        url = f"https://www.google.com/search?{urlencode({'q': q, 'num': '10'})}"
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text:
            for m in re.findall(r'/url\?q=(https?://[^&"]+)', text):
                if "google." not in m:
                    pages.append(m)
        time.sleep(random.uniform(10, 20))
    return list(set(pages))[:15]

def task_backlink_building(state, dry_run=False):
    """Find backlink and authority-building opportunities (advisory only)."""
    log("  ── BACKLINK & AUTHORITY BUILDING ──")

    if dry_run:
        log("  [dry-run] Would search for backlink opportunities")
        return

    # Check indexed pages
    indexed = _check_indexed_pages()
    if indexed >= 0:
        log(f"  Indexed pages (Google): ~{indexed}")
    else:
        log(f"  Indexed pages: could not determine")
    time.sleep(random.uniform(10, 20))

    # Find forum opportunities
    log("  Searching for forum/community opportunities...")
    opportunities = []
    search_terms = [
        "java developer japan",
        "spring boot developer portfolio",
        "backend developer hiring japan",
    ]
    for term in search_terms:
        found = _find_forum_opportunities(term)
        opportunities.extend(found)
        time.sleep(random.uniform(15, 25))

    opportunities = list(set(opportunities))

    # Find resource pages
    log("  Searching for resource page opportunities...")
    resource_pages = _find_resource_pages()

    # Log findings
    all_opportunities = []
    if opportunities:
        log(f"\n  ┌─ FORUM OPPORTUNITIES ({len(opportunities)}) ───────────")
        for url in opportunities[:10]:
            log(f"  │   ▸ {url}")
            all_opportunities.append({"type": "forum", "url": url,
                                       "found": datetime.now().isoformat()})
        log(f"  └────────────────────────────────────────────")

    if resource_pages:
        log(f"\n  ┌─ RESOURCE PAGE OPPORTUNITIES ({len(resource_pages)}) ──")
        for url in resource_pages[:10]:
            log(f"  │   ▸ {url}")
            all_opportunities.append({"type": "resource_page", "url": url,
                                       "found": datetime.now().isoformat()})
        log(f"  └────────────────────────────────────────────")

    # Deduplicate with existing
    existing_urls = {o["url"] for o in state.get("backlink_opportunities", [])}
    new_opps = [o for o in all_opportunities if o["url"] not in existing_urls]
    state["backlink_opportunities"].extend(new_opps)
    log(f"  New opportunities found: {len(new_opps)} (total: {len(state['backlink_opportunities'])})")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 5: SOCIAL SIGNAL GENERATION (every 2 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _check_meta_tags():
    """Check Open Graph and Twitter Card meta tags on the site."""
    text = safe_fetch(SITE_URL, timeout=15)
    if not text:
        return {}

    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")

    tags = {}
    # Open Graph
    for meta in soup.find_all("meta", attrs={"property": True}):
        prop = meta.get("property", "")
        if prop.startswith("og:"):
            tags[prop] = meta.get("content", "")

    # Twitter Card
    for meta in soup.find_all("meta", attrs={"name": True}):
        name = meta.get("name", "")
        if name.startswith("twitter:"):
            tags[name] = meta.get("content", "")

    return tags

def _generate_share_snippets():
    """Generate ready-to-paste social media posts."""
    snippets = [
        {
            "platform": "Twitter/X",
            "text": (
                "Java Backend Developer based in Osaka, Japan | "
                "4+ years with Spring Boot, AWS, microservices\n\n"
                "Check out my portfolio: https://rajanpaudel.dev\n\n"
                "#JavaDeveloper #SpringBoot #BackendDeveloper #Japan #HiringNow #OpenToWork"
            ),
        },
        {
            "platform": "LinkedIn",
            "text": (
                "I'm a Java Backend Developer based in Osaka, Japan with 4+ years of experience "
                "in Spring Boot, AWS, and microservices architecture.\n\n"
                "I'm actively seeking opportunities in tech companies across the globe.\n\n"
                "Portfolio: https://rajanpaudel.dev\n\n"
                "#OpenToWork #JavaDeveloper #SpringBoot #Japan #BackendEngineer"
            ),
        },
        {
            "platform": "Reddit (r/cscareerquestions, r/japanlife)",
            "text": (
                "Backend Developer in Osaka looking for international opportunities. "
                "4 years with Java/Spring Boot/AWS. Portfolio: rajanpaudel.dev"
            ),
        },
        {
            "platform": "Qiita / Zenn (Japanese)",
            "text": (
                "大阪在住のJavaバックエンドエンジニアです。Spring Boot、AWS、マイクロサービスの経験4年以上。\n"
                "ポートフォリオ: https://rajanpaudel.dev\n"
                "#Java #SpringBoot #バックエンド #大阪 #転職"
            ),
        },
    ]
    return snippets

def task_social_signals(state, dry_run=False):
    """Ping social services and generate shareable content."""
    log("  ── SOCIAL SIGNAL GENERATION ──")

    # Ping Pingomatic
    result = ping_pingomatic(dry_run)
    log(f"    Pingomatic: {result}")

    # Check meta tags
    log("    Checking Open Graph / Twitter Card tags...")
    tags = _check_meta_tags()
    if tags:
        og_count = sum(1 for k in tags if k.startswith("og:"))
        tw_count = sum(1 for k in tags if k.startswith("twitter:"))
        log(f"    Found: {og_count} OG tags, {tw_count} Twitter Card tags")

        missing = []
        required_og = ["og:title", "og:description", "og:image", "og:url", "og:type"]
        required_tw = ["twitter:card", "twitter:title", "twitter:description"]
        for tag in required_og:
            if tag not in tags:
                missing.append(tag)
        for tag in required_tw:
            if tag not in tags:
                missing.append(tag)

        if missing:
            log(f"    ⚠ Missing meta tags: {', '.join(missing)}")
        else:
            log(f"    ✓ All essential social meta tags present")
    else:
        log(f"    ⚠ Could not fetch site or no meta tags found")

    # Generate share snippets (show once per day)
    last_snippet_show = state.get("last_snippet_show", 0)
    if time.time() - last_snippet_show > 86400 or dry_run:  # 24 hours
        snippets = _generate_share_snippets()
        log(f"\n  ┌─ SHARE SNIPPETS (copy & paste) ────────────────")
        for s in snippets:
            log(f"  │")
            log(f"  │ [{s['platform']}]")
            for line in s["text"].split("\n"):
                log(f"  │   {line}")
        log(f"  └────────────────────────────────────────────────")
        state["last_snippet_show"] = time.time()


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 6: SITE HEALTH MONITORING (every 30 minutes)
# ═════════════════════════════════════════════════════════════════════════════

def _check_ssl_cert(domain):
    """Check SSL certificate validity and days until expiry."""
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(10)
            s.connect((domain, 443))
            cert = s.getpeercert()
            not_after = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
            days_left = (not_after - datetime.now(tz=None)).days
            return True, days_left
    except Exception as e:
        return False, 0

def _check_dns_resolution(domain):
    """Check DNS resolution for A and AAAA records."""
    import dns.resolver
    results = {"a": [], "aaaa": [], "time_ms": 0}
    try:
        resolver = dns.resolver.Resolver(configure=False)
        resolver.nameservers = ["8.8.8.8", "1.1.1.1", "8.8.4.4"]
        start = time.time()

        try:
            ans = resolver.resolve(domain, "A")
            results["a"] = [r.to_text() for r in ans]
        except Exception:
            pass

        try:
            ans = resolver.resolve(domain, "AAAA")
            results["aaaa"] = [r.to_text() for r in ans]
        except Exception:
            pass

        results["time_ms"] = int((time.time() - start) * 1000)
    except Exception:
        pass
    return results

def _check_robots_txt():
    """Fetch and analyze robots.txt for search engine and AI crawler access."""
    text = safe_fetch(ROBOTS_URL, timeout=10)
    if not text:
        return {"accessible": False, "blocked_bots": [], "content": ""}

    blocked = []
    lines = text.lower().split("\n")
    current_agent = None
    for line in lines:
        line = line.strip()
        if line.startswith("user-agent:"):
            current_agent = line.split(":", 1)[1].strip()
        elif line.startswith("disallow:") and current_agent:
            path = line.split(":", 1)[1].strip()
            if path == "/" or path == "/*":
                # This agent is fully blocked
                for bot in AI_CRAWLERS:
                    if bot.lower() == current_agent or current_agent == "*":
                        blocked.append(bot)

    return {"accessible": True, "blocked_bots": blocked, "content": text[:500]}

def _check_sitemap():
    """Validate sitemap.xml accessibility and content."""
    status, elapsed, text = safe_fetch_status(SITEMAP_URL, timeout=15)
    if status != 200 or not text:
        return {"accessible": False, "url_count": 0, "response_ms": elapsed}

    url_count = 0
    has_lastmod = False
    try:
        root = ET.fromstring(text)
        for elem in root.iter():
            if elem.tag.endswith("loc"):
                url_count += 1
            if elem.tag.endswith("lastmod"):
                has_lastmod = True
    except ET.ParseError:
        url_count = text.count("<loc>")

    return {"accessible": True, "url_count": url_count, "has_lastmod": has_lastmod,
            "response_ms": elapsed}

def _check_pagespeed(strategy="mobile"):
    """Check Google PageSpeed Insights score (free API, works better with API key)."""
    url = (
        f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
        f"?url={quote_plus(SITE_URL)}&strategy={strategy}&category=performance"
    )
    try:
        r = get_requests().get(url, timeout=90, headers={
            "Accept": "application/json",
            "User-Agent": random.choice(BROWSER_UAS),
        })
        if r.status_code == 429:
            return -1  # Rate limited — need API key for reliable access
        if r.status_code != 200:
            return -1
        data = r.json()
        score = data.get("lighthouseResult", {}).get("categories", {}).get(
            "performance", {}).get("score", -1)
        r.close()
        if score >= 0:
            return int(score * 100)
    except Exception:
        pass
    return -1

def task_site_health(state, dry_run=False):
    """Comprehensive site health check."""
    log("  ── SITE HEALTH MONITORING ──")

    if dry_run:
        log("  [dry-run] Would check: uptime, SSL, DNS, robots.txt, sitemap, PageSpeed")
        return

    health = {"timestamp": datetime.now().isoformat()}

    # 1. Uptime & response time
    log("    Checking uptime...")
    status, elapsed, _ = safe_fetch_status(SITE_URL, timeout=15)
    health["http_status"] = status
    health["response_ms"] = elapsed
    health["up"] = status == 200
    if status == 200:
        log(f"    ✓ Site UP — {elapsed}ms (HTTP {status})")
    else:
        log(f"    ✗ Site DOWN — HTTP {status} ({elapsed}ms)")

    # 2. SSL certificate
    log("    Checking SSL certificate...")
    ssl_valid, ssl_days = _check_ssl_cert(BOT_DOMAIN)
    health["ssl_valid"] = ssl_valid
    health["ssl_days_left"] = ssl_days
    if ssl_valid:
        warn = " ⚠ RENEW SOON!" if ssl_days < 30 else ""
        log(f"    ✓ SSL valid — {ssl_days} days remaining{warn}")
    else:
        log(f"    ✗ SSL check failed")

    # 3. DNS resolution
    log("    Checking DNS...")
    dns_result = _check_dns_resolution(BOT_DOMAIN)
    health["dns_a"] = dns_result["a"]
    health["dns_aaaa"] = dns_result["aaaa"]
    health["dns_ms"] = dns_result["time_ms"]
    a_count = len(dns_result["a"])
    aaaa_count = len(dns_result["aaaa"])
    log(f"    ✓ DNS: {a_count} A records, {aaaa_count} AAAA records ({dns_result['time_ms']}ms)")

    # 4. robots.txt
    log("    Checking robots.txt...")
    robots = _check_robots_txt()
    health["robots_accessible"] = robots["accessible"]
    health["robots_blocked_bots"] = robots["blocked_bots"]
    if robots["accessible"]:
        if robots["blocked_bots"]:
            log(f"    ⚠ robots.txt blocks these bots: {', '.join(robots['blocked_bots'])}")
        else:
            log(f"    ✓ robots.txt OK — no important bots blocked")
    else:
        log(f"    ⚠ robots.txt not accessible (this is OK if not needed)")

    # 5. Sitemap
    log("    Checking sitemap.xml...")
    sitemap = _check_sitemap()
    health["sitemap_accessible"] = sitemap["accessible"]
    health["sitemap_url_count"] = sitemap.get("url_count", 0)
    if sitemap["accessible"]:
        lastmod = " (has lastmod)" if sitemap.get("has_lastmod") else " (no lastmod dates)"
        log(f"    ✓ Sitemap OK — {sitemap['url_count']} URLs{lastmod}")
    else:
        log(f"    ⚠ Sitemap not accessible at {SITEMAP_URL}")

    # 6. PageSpeed (mobile)
    log("    Checking PageSpeed (mobile)...")
    mobile_score = _check_pagespeed("mobile")
    health["pagespeed_mobile"] = mobile_score
    if mobile_score >= 0:
        emoji = "✓" if mobile_score >= 90 else "~" if mobile_score >= 50 else "✗"
        log(f"    {emoji} PageSpeed Mobile: {mobile_score}/100")
    else:
        log(f"    ~ PageSpeed: could not fetch (API may be rate-limited)")

    # 7. PageSpeed (desktop)
    log("    Checking PageSpeed (desktop)...")
    desktop_score = _check_pagespeed("desktop")
    health["pagespeed_desktop"] = desktop_score
    if desktop_score >= 0:
        emoji = "✓" if desktop_score >= 90 else "~" if desktop_score >= 50 else "✗"
        log(f"    {emoji} PageSpeed Desktop: {desktop_score}/100")
    else:
        log(f"    ~ PageSpeed Desktop: could not fetch")

    # 8. Security headers (Google considers HTTPS/security signals)
    log("    Checking security headers...")
    try:
        r = get_requests().head(SITE_URL, timeout=10, allow_redirects=True)
        headers = {k.lower(): v for k, v in r.headers.items()}
        r.close()

        sec_checks = {
            "content-type": "Content-Type",
            "x-content-type-options": "X-Content-Type-Options",
            "strict-transport-security": "HSTS",
            "content-security-policy": "CSP",
            "x-frame-options": "X-Frame-Options",
            "referrer-policy": "Referrer-Policy",
            "permissions-policy": "Permissions-Policy",
        }
        present = 0
        missing_sec = []
        for header, label in sec_checks.items():
            if header in headers:
                present += 1
            else:
                missing_sec.append(label)

        health["security_headers"] = present
        health["missing_security"] = missing_sec
        log(f"    Security headers: {present}/{len(sec_checks)}")
        if missing_sec:
            log(f"    ⚠ Missing: {', '.join(missing_sec)}")
        else:
            log(f"    ✓ All security headers present")

        # Check if Cloudflare (important for CDN/performance)
        if "cf-ray" in headers or "cloudflare" in headers.get("server", "").lower():
            log(f"    ✓ Cloudflare CDN detected (good for speed)")
            health["cdn"] = "cloudflare"
    except Exception:
        pass

    state["health_checks"].append(health)


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 7: AI SEARCH ENGINE OPTIMIZATION (every 4 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _extract_structured_data(html):
    """Extract JSON-LD structured data from HTML."""
    schemas = []
    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(html, "html.parser")

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            if isinstance(data, list):
                schemas.extend(data)
            else:
                schemas.append(data)
        except (json.JSONDecodeError, TypeError):
            pass
    return schemas

def _check_ai_meta_tags(html):
    """Check for AI-specific meta directives."""
    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(html, "html.parser")
    results = {}

    for meta in soup.find_all("meta", attrs={"name": True}):
        name = meta.get("name", "").lower()
        content = meta.get("content", "")
        if name in ("robots", "googlebot", "bingbot"):
            results[name] = content

    return results

def _extract_schema_types(schemas):
    """Recursively extract all @type values from JSON-LD schemas, including @graph."""
    types = set()
    for schema in schemas:
        if isinstance(schema, dict):
            if "@type" in schema:
                types.add(schema["@type"])
            # Handle @graph arrays (the site uses this!)
            if "@graph" in schema:
                graph = schema["@graph"]
                if isinstance(graph, list):
                    for item in graph:
                        if isinstance(item, dict) and "@type" in item:
                            types.add(item["@type"])
    return types

def _generate_schema_recommendations(found_types):
    """Generate recommendations for missing schema types."""
    recommended = {
        "Person": {
            "priority": "HIGH",
            "why": "Helps search engines and AI understand who you are",
            "example": {
                "@context": "https://schema.org",
                "@type": "Person",
                "name": "Rajan Paudel",
                "jobTitle": "Java Backend Developer",
                "url": "https://rajanpaudel.dev",
                "email": "public@rajanpaudel.dev",
                "sameAs": [
                    "https://linkedin.com/in/rajan99702",
                    "https://github.com/rajan99702"
                ],
                "knowsAbout": ["Java", "Spring Boot", "AWS", "Microservices"],
                "workLocation": {"@type": "Place", "name": "Osaka, Japan"},
            },
        },
        "WebSite": {
            "priority": "HIGH",
            "why": "Tells search engines about your site structure",
            "example": {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": "Rajan Paudel — Java Backend Developer",
                "url": "https://rajanpaudel.dev",
                "description": "Portfolio of Rajan Paudel, a Java/Spring Boot backend developer based in Osaka, Japan",
            },
        },
        "ProfilePage": {
            "priority": "MEDIUM",
            "why": "Google uses this for knowledge panel and AI overviews",
            "example": {
                "@context": "https://schema.org",
                "@type": "ProfilePage",
                "mainEntity": {"@type": "Person", "name": "Rajan Paudel"},
            },
        },
        "FAQPage": {
            "priority": "MEDIUM",
            "why": "Appears in rich results and AI answers",
            "example": {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "What technologies does Rajan Paudel work with?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "Java, Spring Boot, AWS, Docker, Kubernetes, microservices architecture"
                        }
                    }
                ]
            },
        },
        "BreadcrumbList": {
            "priority": "LOW",
            "why": "Helps with site navigation in search results",
            "example": {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://rajanpaudel.dev"}
                ]
            },
        },
    }

    missing = []
    for schema_type, info in recommended.items():
        if schema_type not in found_types:
            missing.append({"type": schema_type, **info})

    return missing

def task_ai_seo(state, dry_run=False):
    """Check AI search engine optimization — structured data, crawler access."""
    log("  ── AI SEARCH ENGINE OPTIMIZATION ──")

    if dry_run:
        log("  [dry-run] Would check structured data, AI crawler access, meta tags")
        return

    # Fetch homepage
    html = safe_fetch(SITE_URL, timeout=15)
    if not html:
        log("  ✗ Could not fetch homepage")
        return

    # 1. Structured data validation
    log("    Checking structured data (JSON-LD)...")
    schemas = _extract_structured_data(html)
    found_types = _extract_schema_types(schemas)
    for stype in sorted(found_types):
        log(f"    ✓ Found: {stype}")

    if not schemas:
        log("    ⚠ No JSON-LD structured data found!")

    # 2. Generate recommendations
    recommendations = _generate_schema_recommendations(found_types)
    if recommendations:
        log(f"\n  ┌─ MISSING SCHEMA RECOMMENDATIONS ────────────────")
        for rec in recommendations:
            log(f"  │ [{rec['priority']}] {rec['type']}")
            log(f"  │   Why: {rec['why']}")
            log(f"  │   Add this JSON-LD to your <head>:")
            snippet = json.dumps(rec["example"], indent=2)
            for line in snippet.split("\n")[:5]:
                log(f"  │     {line}")
            log(f"  │     ...")
            log(f"  │")
        log(f"  └────────────────────────────────────────────────")
        state["schema_recommendations"] = [
            {"type": r["type"], "priority": r["priority"]} for r in recommendations
        ]
    else:
        log("    ✓ All recommended schema types are present!")

    # 3. AI crawler access
    log("    Checking AI crawler directives...")
    meta_robots = _check_ai_meta_tags(html)
    if meta_robots:
        for name, content in meta_robots.items():
            if "noindex" in content.lower() or "nofollow" in content.lower():
                log(f"    ⚠ {name}: {content} — this may block AI indexing!")
            else:
                log(f"    ✓ {name}: {content}")
    else:
        log("    ✓ No restrictive robots meta tags (good — everything is indexable)")

    # 4. Check for important HTML elements AI systems look for
    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(html, "html.parser")

    # Title tag
    title = soup.find("title")
    if title:
        log(f"    ✓ Title: {title.get_text()[:60]}")
    else:
        log(f"    ⚠ Missing <title> tag!")

    # Meta description
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc:
        log(f"    ✓ Meta description: {meta_desc.get('content', '')[:60]}...")
    else:
        log(f"    ⚠ Missing meta description!")

    # H1 tag
    h1 = soup.find("h1")
    if h1:
        log(f"    ✓ H1: {h1.get_text()[:60]}")
    else:
        log(f"    ⚠ Missing <h1> tag!")

    # Canonical URL
    canonical = soup.find("link", rel="canonical")
    if canonical:
        log(f"    ✓ Canonical: {canonical.get('href', '')}")
    else:
        log(f"    ⚠ Missing canonical URL!")

    # hreflang (for multilingual sites)
    hreflangs = soup.find_all("link", rel="alternate", hreflang=True)
    if hreflangs:
        langs = [l.get("hreflang") for l in hreflangs]
        log(f"    ✓ Hreflang tags: {', '.join(langs)}")
    else:
        log(f"    ~ No hreflang tags (add if you have Japanese version)")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 8: COMPETITOR ANALYSIS (daily)
# ═════════════════════════════════════════════════════════════════════════════

def _find_competitor_portfolios(keyword):
    """Find developer portfolio sites ranking for a keyword."""
    url = f"https://www.google.com/search?{urlencode({'q': keyword, 'num': '20'})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return []

    portfolios = []
    bs4 = get_bs4()
    soup = bs4.BeautifulSoup(text, "html.parser")

    # Skip well-known non-portfolio domains
    skip = {"linkedin.com", "indeed.com", "glassdoor.com", "github.com",
            "stackoverflow.com", "google.com", "bing.com", "yahoo.com",
            "youtube.com", "facebook.com", "twitter.com", "x.com",
            "medium.com", "quora.com", "wikipedia.org", "amazon.com",
            "microsoft.com", "apple.com", "reddit.com", "rajanpaudel.dev"}

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/url?q=" in href:
            actual = href.split("/url?q=")[1].split("&")[0]
            try:
                domain = urlparse(actual).netloc.lower()
                if domain and domain not in skip and not any(s in domain for s in skip):
                    portfolios.append({"url": actual, "domain": domain})
            except Exception:
                pass

    # Deduplicate by domain
    seen = set()
    unique = []
    for p in portfolios:
        if p["domain"] not in seen:
            seen.add(p["domain"])
            unique.append(p)
    return unique[:10]

def task_competitor_analysis(state, dry_run=False):
    """Analyze competitor developer portfolios in search results."""
    log("  ── COMPETITOR ANALYSIS ──")

    if dry_run:
        log("  [dry-run] Would analyze competitor portfolios for target keywords")
        return

    keywords = [
        "java developer portfolio japan",
        "spring boot developer portfolio",
        "backend developer osaka",
    ]

    all_competitors = []
    for kw in keywords:
        log(f"    Searching: \"{kw}\"")
        competitors = _find_competitor_portfolios(kw)
        for c in competitors:
            c["keyword"] = kw
            c["found"] = datetime.now().isoformat()
        all_competitors.extend(competitors)
        time.sleep(random.uniform(15, 25))

    # Deduplicate
    seen_domains = set()
    unique = []
    for c in all_competitors:
        if c["domain"] not in seen_domains:
            seen_domains.add(c["domain"])
            unique.append(c)

    if unique:
        log(f"\n  ┌─ COMPETITOR PORTFOLIOS ({len(unique)}) ────────────")
        for c in unique[:15]:
            log(f"  │   {c['domain']:35s} (for \"{c['keyword']}\")")
        log(f"  └────────────────────────────────────────────────")

    # Update state
    existing_domains = {c["domain"] for c in state.get("competitor_profiles", [])}
    new_competitors = [c for c in unique if c["domain"] not in existing_domains]
    state["competitor_profiles"].extend(new_competitors)
    log(f"  Competitors tracked: {len(state['competitor_profiles'])} total ({len(new_competitors)} new)")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 9: CACHE WARMING & FORCE INDEXING (every 3 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _save_to_wayback(url):
    """Submit URL to Wayback Machine for archiving. Creates authoritative cached copy."""
    save_url = f"https://web.archive.org/save/{url}"
    try:
        r = get_requests().get(save_url, headers=browser_headers(), timeout=30, allow_redirects=True)
        return r.status_code in (200, 302)
    except Exception:
        return False

def _warm_google_cache():
    """Request Google's cached version to signal freshness."""
    url = f"https://webcache.googleusercontent.com/search?q=cache:{BOT_DOMAIN}"
    try:
        r = get_requests().get(url, headers=browser_headers(), timeout=15, allow_redirects=True)
        return r.status_code == 200
    except Exception:
        return False

def _warm_bing_cache():
    """Check Bing's cached version."""
    url = f"https://cc.bingj.com/cache.aspx?q={quote_plus(BOT_DOMAIN)}&d=1"
    try:
        r = get_requests().get(url, headers=browser_headers(), timeout=15, allow_redirects=True)
        return r.status_code == 200
    except Exception:
        return False

def _force_index_url(url):
    """Force-index a specific URL by submitting to multiple indexing services."""
    endpoints = [
        f"https://www.google.com/ping?sitemap={quote_plus(url)}",
        f"https://www.bing.com/ping?sitemap={quote_plus(url)}",
    ]
    indexed = 0
    for ep in endpoints:
        try:
            r = get_requests().get(ep, timeout=10, headers=bot_headers())
            if r.status_code == 200:
                indexed += 1
            r.close()
        except Exception:
            pass
    return indexed

def _submit_to_google_websub():
    """Notify Google's WebSub/PubSubHubbub hub about content updates."""
    hub_url = "https://pubsubhubbub.appspot.com/publish"
    try:
        r = get_requests().post(hub_url, data={
            "hub.mode": "publish",
            "hub.url": SITE_URL,
        }, timeout=15)
        return r.status_code in (200, 204)
    except Exception:
        return False

def task_cache_warming(state, dry_run=False):
    """Warm search engine caches and force-index pages."""
    log("  ── CACHE WARMING & FORCE INDEXING ──")

    if dry_run:
        log("  [dry-run] Would warm caches and submit to Wayback Machine")
        return

    # 1. Save main pages to Wayback Machine
    sitemap_urls = _fetch_sitemap_urls()
    log(f"    Submitting {len(sitemap_urls)} URLs to Wayback Machine...")
    saved = 0
    for url in sitemap_urls:
        if _save_to_wayback(url):
            saved += 1
        time.sleep(random.uniform(3, 8))
    log(f"    Wayback Machine: {saved}/{len(sitemap_urls)} archived")

    # 2. Warm Google cache
    log("    Warming Google cache...")
    google_ok = _warm_google_cache()
    log(f"    Google cache: {'hit' if google_ok else 'miss/blocked'}")

    # 3. Warm Bing cache
    log("    Warming Bing cache...")
    bing_ok = _warm_bing_cache()
    log(f"    Bing cache: {'hit' if bing_ok else 'miss/blocked'}")

    # 4. WebSub notification
    log("    Sending WebSub/PubSubHubbub notification...")
    websub_ok = _submit_to_google_websub()
    log(f"    WebSub: {'ok' if websub_ok else 'failed'}")

    # 5. Force-index any backlink opportunities found
    backlinks = state.get("backlink_opportunities", [])
    if backlinks:
        recent = [b for b in backlinks[-5:]]  # Last 5 opportunities
        log(f"    Force-indexing {len(recent)} recent backlink pages...")
        for b in recent:
            _force_index_url(b.get("url", ""))
            time.sleep(2)

    # 6. Ping additional services
    log("    Pinging additional services...")
    pinged = 0
    for svc_url in PING_SERVICES:
        try:
            final_url = svc_url.format(
                sitemap=quote_plus(SITEMAP_URL),
                url=quote_plus(SITE_URL)
            )
            if "publish" in final_url:  # WebSub endpoint
                continue  # Already handled above
            r = get_requests().get(final_url, timeout=10, headers=bot_headers())
            if r.status_code in (200, 204, 301, 302):
                pinged += 1
            r.close()
        except Exception:
            pass
        time.sleep(1)
    log(f"    Additional pings: {pinged}/{len(PING_SERVICES)} successful")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 10: JAPANESE MARKET DOMINATION (every 8 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _search_japanese_forums():
    """Find Japanese tech forums and communities discussing relevant topics."""
    queries = [
        'Java エンジニア 転職 site:qiita.com OR site:zenn.dev OR site:teratail.com',
        'Spring Boot 開発者 大阪 site:note.com OR site:connpass.com',
        'Java バックエンド ポートフォリオ 日本',
        'エンジニア 採用 大阪 Java',
        'フルスタック エンジニア 募集 Spring Boot',
        'Java 即戦力 エンジニア 関西',
        'ネパール出身 エンジニア 日本',
    ]
    opportunities = []
    for q in queries:
        url = f"https://www.google.co.jp/search?{urlencode({'q': q, 'hl': 'ja', 'gl': 'jp', 'num': '15'})}"
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text:
            for m in re.findall(r'/url\?q=(https?://[^&"]+)', text):
                if "google." not in m:
                    opportunities.append(m)
        time.sleep(random.uniform(12, 25))
    return list(set(opportunities))

def _check_japanese_platform_presence():
    """Check if rajanpaudel.dev appears on major Japanese platforms."""
    platforms = {
        "Qiita":     f"https://www.google.co.jp/search?q=site:qiita.com+%22rajanpaudel%22+OR+%22rajan+paudel%22",
        "Zenn":      f"https://www.google.co.jp/search?q=site:zenn.dev+%22rajanpaudel%22+OR+%22rajan+paudel%22",
        "Wantedly":  f"https://www.google.co.jp/search?q=site:wantedly.com+%22rajan+paudel%22",
        "Connpass":  f"https://www.google.co.jp/search?q=site:connpass.com+%22rajan+paudel%22",
        "Note":      f"https://www.google.co.jp/search?q=site:note.com+%22rajanpaudel%22+OR+%22rajan+paudel%22",
        "Teratail":  f"https://www.google.co.jp/search?q=site:teratail.com+%22rajan+paudel%22",
        "Hatena":    f"https://www.google.co.jp/search?q=site:hatenablog.com+%22rajan+paudel%22+OR+%22rajanpaudel%22",
    }
    presence = {}
    for name, url in platforms.items():
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text:
            found = BOT_DOMAIN in text.lower() or "rajan" in text.lower()
            presence[name] = found
        else:
            presence[name] = False
        time.sleep(random.uniform(8, 15))
    return presence

def _generate_japanese_article_ideas():
    """Generate article ideas for Japanese tech platforms (Qiita, Zenn, note)."""
    articles = [
        {
            "platform": "Qiita",
            "title_jp": "Spring Boot + AWS ECS でマイクロサービスを本番環境にデプロイする方法",
            "title_en": "How to Deploy Spring Boot Microservices to AWS ECS in Production",
            "tags": ["SpringBoot", "AWS", "ECS", "Docker", "Java"],
            "hook": "Kanezen社での実務経験をもとに、Spring Boot アプリを AWS ECS にデプロイする手順を解説します。",
        },
        {
            "platform": "Qiita",
            "title_jp": "Java エンジニアが知るべき決済システム開発の基礎知識",
            "title_en": "Payment System Development Fundamentals Every Java Engineer Should Know",
            "tags": ["Java", "Fintech", "決済", "SpringBoot", "設計"],
            "hook": "ネパールの銀行間決済インフラ（NCHL・Fonepay）での経験から、決済システムの設計パターンを共有します。",
        },
        {
            "platform": "Zenn",
            "title_jp": "Angular + Spring Boot で業務システムをゼロから構築した話",
            "title_en": "Building an Enterprise System from Scratch with Angular + Spring Boot",
            "tags": ["Angular", "SpringBoot", "企業システム", "AWS"],
            "hook": "Kanezen社の社内業務システムを Angular + Spring Boot + AWS でフルスクラッチで構築しています。",
        },
        {
            "platform": "Zenn",
            "title_jp": "ネパールから日本へ：外国人エンジニアの就活体験記",
            "title_en": "From Nepal to Japan: My Journey as a Foreign Engineer",
            "tags": ["キャリア", "就活", "外国人エンジニア", "日本"],
            "hook": "ネパール出身のJavaエンジニアが日本で就職するまでの道のり。技術面接対策から在留資格まで。",
        },
        {
            "platform": "note",
            "title_jp": "大阪在住Javaエンジニアのリアルな一日",
            "title_en": "A Day in the Life of a Java Engineer in Osaka",
            "tags": ["エンジニア", "大阪", "ライフスタイル", "Java"],
            "hook": "大阪で働くJavaフルスタックエンジニアの日常を紹介します。技術的な挑戦からカルチャーまで。",
        },
        {
            "platform": "Qiita",
            "title_jp": "GitHub Actions で Spring Boot アプリの CI/CD を構築する実践ガイド",
            "title_en": "Practical Guide to CI/CD for Spring Boot with GitHub Actions",
            "tags": ["GitHubActions", "CICD", "SpringBoot", "AWS", "DevOps"],
            "hook": "実際のプロジェクトで使用している CI/CD パイプラインの構成と設定を詳しく解説。",
        },
        {
            "platform": "Zenn",
            "title_jp": "銀行間クロスボーダー決済を Spring MVC + SOAP で実装した話",
            "title_en": "Implementing Cross-Border Banking Payments with Spring MVC + SOAP",
            "tags": ["SpringMVC", "SOAP", "銀行", "国際送金", "Java"],
            "hook": "インドとネパール間のリアルタイム送金システム（NPCI連携）の実装経験。",
        },
        {
            "platform": "Qiita",
            "title_jp": "外国人エンジニアが日本の技術面接で聞かれる質問50選",
            "title_en": "50 Technical Interview Questions for Foreign Engineers in Japan",
            "tags": ["面接", "就活", "外国人エンジニア", "Java", "日本"],
            "hook": "実体験に基づく、日本の技術面接対策。英語・日本語の両方でよく聞かれる質問を網羅。",
        },
    ]
    return articles

def task_japanese_domination(state, dry_run=False):
    """Dominate Japanese search results and tech platforms."""
    log("  ── JAPANESE MARKET DOMINATION ──")

    if dry_run:
        log("  [dry-run] Would check Japanese platform presence and generate content")
        return

    # 1. Check presence on Japanese platforms
    log("    Checking presence on Japanese platforms...")
    presence = _check_japanese_platform_presence()
    present_count = sum(1 for v in presence.values() if v)
    log(f"    Platform presence: {present_count}/{len(presence)}")
    for name, found in presence.items():
        status = "✓ FOUND" if found else "✗ NOT FOUND — CREATE NOW!"
        log(f"      {name:12s}: {status}")

    state["jp_platform_presence"] = {k: v for k, v in presence.items()}

    # 2. Search for Japanese community opportunities
    log("    Searching Japanese forums/communities...")
    jp_opps = _search_japanese_forums()
    if jp_opps:
        log(f"    Found {len(jp_opps)} Japanese community opportunities")
        # Store only new ones
        existing = {o.get("url") for o in state.get("backlink_opportunities", [])}
        new_jp = [{"type": "jp_community", "url": u, "found": datetime.now().isoformat()}
                  for u in jp_opps if u not in existing]
        state["backlink_opportunities"].extend(new_jp[:20])
        log(f"    New JP opportunities added: {len(new_jp[:20])}")
    time.sleep(5)

    # 3. Generate Japanese article ideas
    articles = _generate_japanese_article_ideas()
    written = set(state.get("articles_written", []))
    pending = [a for a in articles if a["title_jp"] not in written]

    if pending:
        log(f"\n  ┌─ JAPANESE ARTICLE IDEAS ({len(pending)} pending) ─────")
        log(f"  │ Write these on Qiita/Zenn/note.com with link to rajanpaudel.dev:")
        log(f"  │")
        for a in pending:
            log(f"  │ [{a['platform']}] {a['title_jp']}")
            log(f"  │   Tags: {', '.join(a['tags'])}")
            log(f"  │   Hook: {a['hook']}")
            log(f"  │   ALWAYS include: ポートフォリオ: https://rajanpaudel.dev")
            log(f"  │")
        log(f"  │ ⚡ PRO TIP: Write in Japanese first. Qiita articles rank on Google JP")
        log(f"  │   within 24 hours. Each article = a dofollow backlink from a DA 80+ site.")
        log(f"  └────────────────────────────────────────────────────")

    # 4. Check Yahoo Japan specifically
    log("    Checking Yahoo Japan visibility...")
    yj_queries = ["Rajan Paudel", "rajanpaudel.dev", "ラジャン パウデル"]
    for q in yj_queries:
        url = f"https://search.yahoo.co.jp/search?{urlencode({'p': q})}"
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text and BOT_DOMAIN in text.lower():
            log(f"    ✓ Yahoo JP: found for \"{q}\"")
        else:
            log(f"    ✗ Yahoo JP: NOT found for \"{q}\"")
        time.sleep(random.uniform(8, 15))


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 11: ENTITY BUILDING (every 12 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _check_entity_consistency():
    """Check that entity information is consistent across the web."""
    searches = [
        f"https://www.google.com/search?{urlencode({'q': 'Rajan Paudel developer'})}",
        f"https://www.google.com/search?{urlencode({'q': 'Rajan Paudel site:linkedin.com'})}",
        f"https://www.google.com/search?{urlencode({'q': 'Rajan Paudel site:github.com'})}",
        f"https://www.google.com/search?{urlencode({'q': '\"Rajan Paudel\" \"rajanpaudel.dev\"'})}",
    ]
    mentions = 0
    for url in searches:
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text and ("rajan" in text.lower() and "paudel" in text.lower()):
            mentions += 1
        time.sleep(random.uniform(10, 20))
    return mentions

def _find_unlinked_mentions():
    """Find pages that mention 'Rajan Paudel' but don't link to rajanpaudel.dev."""
    queries = [
        '"Rajan Paudel" -site:rajanpaudel.dev -site:linkedin.com -site:github.com',
        '"rajan paudel" java developer -site:rajanpaudel.dev',
        '"パウデル ラジャン" OR "ラジャン パウデル" -site:rajanpaudel.dev',
    ]
    unlinked = []
    for q in queries:
        url = f"https://www.google.com/search?{urlencode({'q': q, 'num': '20'})}"
        text = safe_fetch(url, timeout=15, use_bot=False)
        if text:
            for m in re.findall(r'/url\?q=(https?://[^&"]+)', text):
                if "google." not in m and BOT_DOMAIN not in m:
                    unlinked.append(m)
        time.sleep(random.uniform(12, 25))
    return list(set(unlinked))

def _generate_entity_signals():
    """Generate entity data that should be consistent everywhere."""
    return {
        "person_schema": {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": PROFILE["name"],
            "alternateName": [PROFILE["name_jp"], "Rajan", "rajan99702"],
            "jobTitle": PROFILE["title"],
            "url": PROFILE["website"],
            "email": PROFILE["email"],
            "image": f"{SITE_URL}/og-image.png",
            "sameAs": [
                PROFILE["github"],
                PROFILE["linkedin"],
                PROFILE["stackoverflow"],
            ],
            "knowsAbout": PROFILE["skills"],
            "workLocation": {
                "@type": "Place",
                "name": PROFILE["location"],
                "geo": {
                    "@type": "GeoCoordinates",
                    "latitude": PROFILE["geo"]["lat"],
                    "longitude": PROFILE["geo"]["lon"],
                },
            },
            "nationality": {"@type": "Country", "name": PROFILE["origin"]},
            "knowsLanguage": PROFILE["languages"],
            "alumniOf": {
                "@type": "EducationalOrganization",
                "name": PROFILE["education"],
            },
            "worksFor": {
                "@type": "Organization",
                "name": PROFILE["experience"][0]["company"],
                "url": PROFILE["experience"][0]["url"],
            },
        },
        "bio_en": (
            f"{PROFILE['name']} is a {PROFILE['title']} based in {PROFILE['location']}. "
            f"Specializing in {', '.join(PROFILE['specialties'][:3])}, with experience at "
            f"{', '.join(e['company'] for e in PROFILE['experience'])}. "
            f"Portfolio: {PROFILE['website']}"
        ),
        "bio_jp": (
            f"{PROFILE['name_jp']}は{PROFILE['location_jp']}在住の{PROFILE['title_jp']}です。"
            f"{PROFILE['experience'][0]['company']}で{PROFILE['experience'][0]['role']}として勤務中。"
            f"ポートフォリオ: {PROFILE['website']}"
        ),
    }

def task_entity_building(state, dry_run=False):
    """Build and verify entity signals across the web."""
    log("  ── ENTITY BUILDING ──")

    if dry_run:
        log("  [dry-run] Would check entity consistency and find unlinked mentions")
        return

    # 1. Check entity consistency
    log("    Checking entity consistency across web...")
    mentions = _check_entity_consistency()
    log(f"    Entity mentions found: {mentions}/4 search queries")

    # 2. Find unlinked mentions (link reclamation)
    log("    Searching for unlinked mentions...")
    unlinked = _find_unlinked_mentions()
    if unlinked:
        log(f"\n  ┌─ UNLINKED MENTIONS ({len(unlinked)}) — REACH OUT FOR BACKLINKS! ─")
        for u in unlinked[:15]:
            log(f"  │   ▸ {u}")
        log(f"  │")
        log(f"  │ These pages mention you but DON'T link to rajanpaudel.dev.")
        log(f"  │ Contact them and ask to add a link = FREE BACKLINK!")
        log(f"  └────────────────────────────────────────────────────")

        existing = {o.get("url") for o in state.get("backlink_opportunities", [])}
        new_unlinked = [{"type": "unlinked_mention", "url": u, "found": datetime.now().isoformat()}
                        for u in unlinked if u not in existing]
        state["backlink_opportunities"].extend(new_unlinked)

    # 3. Generate entity signals
    entity = _generate_entity_signals()
    log(f"\n  ┌─ ENTITY CONSISTENCY GUIDE ─────────────────────")
    log(f"  │ Use this EXACT bio everywhere (profiles, guest posts, etc.):")
    log(f"  │")
    log(f"  │ [ENGLISH]")
    log(f"  │ {entity['bio_en']}")
    log(f"  │")
    log(f"  │ [JAPANESE]")
    log(f"  │ {entity['bio_jp']}")
    log(f"  │")
    log(f"  │ ALWAYS use same: name, title, links, photo, bio")
    log(f"  │ This builds entity authority in Google's Knowledge Graph")
    log(f"  │ and AI search engines' entity databases.")
    log(f"  └────────────────────────────────────────────────────")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 12: CONTENT DISTRIBUTION (daily)
# ═════════════════════════════════════════════════════════════════════════════

def _generate_platform_content():
    """Generate ready-to-publish content for multiple platforms with backlinks."""
    content = []

    # Dev.to article
    content.append({
        "platform": "dev.to",
        "format": "markdown",
        "title": "Building Cross-Border Payment Infrastructure with Java & Spring Boot",
        "body": f"""---
title: Building Cross-Border Payment Infrastructure with Java & Spring Boot
published: true
tags: java, springboot, fintech, payments
---

I'm [{PROFILE['name']}]({PROFILE['website']}), a Java full-stack engineer based in Osaka, Japan.

At Nepal Clearing House (NCHL), I built the NPCI integration enabling real-time cross-border payments between India and Nepal. Here's what I learned:

## Architecture Overview

- **Spring MVC** for request handling with SOAP/WSDL integration
- **Spring Batch** for high-volume transaction processing
- **Oracle + PostgreSQL + MongoDB** — polyglot persistence
- **ActiveMQ** for async notification delivery

## Key Challenges

1. **Idempotency** — Payment requests must never duplicate
2. **Reconciliation** — Matching transactions across two banking systems
3. **Latency** — Sub-second response times for real-time transfers

## Current Work

Now at [Kanezen Co Ltd]({PROFILE['experience'][0]['url']}), building business systems with Angular + Spring Boot + AWS (ECS, RDS, Amplify).

**Portfolio**: [{PROFILE['website']}]({PROFILE['website']})
**GitHub**: [{PROFILE['github']}]({PROFILE['github']})
""",
    })

    # Medium article
    content.append({
        "platform": "Medium",
        "format": "markdown",
        "title": "From Nepal to Japan: My Journey as a Software Engineer",
        "body": f"""# From Nepal to Japan: My Journey as a Software Engineer

I'm {PROFILE['name']}, currently working as a {PROFILE['title']} in {PROFILE['location']}.

My path: CDCSIT (Nepal) → Fonepay (payment gateway) → NCHL (banking infrastructure) → Kanezen (Osaka, Japan).

## What I've Built

- **Inter-bank fund transfer systems** connecting every bank in Nepal
- **Cross-border payment infrastructure** between India and Nepal
- **Business automation platform** running on AWS ECS

## Tech Stack

{', '.join(PROFILE['skills'][:10])}

## Looking for Opportunities

I'm open to backend/full-stack roles across Australia, New Zealand, Europe, and beyond.

**Check my portfolio**: [{PROFILE['website']}]({PROFILE['website']})

---
*{PROFILE['name']} | [{PROFILE['website']}]({PROFILE['website']}) | [LinkedIn]({PROFILE['linkedin']}) | [GitHub]({PROFILE['github']})*
""",
    })

    # Qiita article (Japanese)
    content.append({
        "platform": "Qiita",
        "format": "markdown",
        "title": "Spring Boot + AWS ECS でマイクロサービスをデプロイする実践ガイド",
        "body": f"""# Spring Boot + AWS ECS でマイクロサービスをデプロイする実践ガイド

こんにちは、[{PROFILE['name_jp']}]({PROFILE['website']})です。
大阪在住のJavaフルスタックエンジニアです。

現在、[Kanezen社]({PROFILE['experience'][0]['url']})で社内業務システムを
Angular + Spring Boot + AWS でゼロから構築しています。

## アーキテクチャ構成

- **フロントエンド**: Angular → AWS Amplify
- **バックエンド**: Spring Boot → AWS ECS (Fargate)
- **データベース**: MySQL → AWS RDS
- **CI/CD**: GitHub Actions
- **インフラ**: VPC, ALB, S3, IAM

## ECS タスク定義のポイント

```json
{{
  "containerDefinitions": [
    {{
      "name": "spring-boot-app",
      "image": "your-ecr-repo/app:latest",
      "portMappings": [
        {{"containerPort": 8080, "protocol": "tcp"}}
      ],
      "healthCheck": {{
        "command": ["CMD-SHELL", "curl -f http://localhost:8080/actuator/health || exit 1"]
      }}
    }}
  ]
}}
```

## まとめ

実際のプロダクション環境での経験をもとに解説しました。
質問があればコメントでお気軽にどうぞ！

**ポートフォリオ**: [{PROFILE['website']}]({PROFILE['website']})
**GitHub**: [{PROFILE['github']}]({PROFILE['github']})

#Java #SpringBoot #AWS #ECS #大阪
""",
    })

    # Zenn article (Japanese)
    content.append({
        "platform": "Zenn",
        "format": "markdown",
        "title": "ネパールの決済インフラをJavaで構築した経験談",
        "body": f"""---
title: "ネパールの決済インフラをJavaで構築した経験談"
emoji: "💳"
type: "idea"
topics: ["Java", "SpringBoot", "Fintech", "決済"]
published: true
---

## 自己紹介

[{PROFILE['name_jp']}]({PROFILE['website']})です。
ネパール出身、大阪在住のJavaフルスタックエンジニアです。

## Fonepay での経験

Fonepayはネパール最大の決済ゲートウェイです。
- QRコード決済システム
- マーチャント管理プラットフォーム
- リアルタイム取引処理

## NCHL での経験

Nepal Clearing House Limited は、ネパールの全銀行を接続する
銀行間決済インフラを運営しています。

### NPCI連携（インド-ネパール間送金）
- Spring MVC + SOAP/WSDL で実装
- Oracle + PostgreSQL のマルチDB構成
- Spring Batch で大量トランザクション処理

## 現在

[Kanezen社]({PROFILE['experience'][0]['url']})（大阪）で
Angular + Spring Boot + AWS の業務システムを構築中。

**ポートフォリオ**: {PROFILE['website']}
""",
    })

    # LinkedIn post
    content.append({
        "platform": "LinkedIn",
        "format": "text",
        "title": "LinkedIn Post — Technical Achievement",
        "body": f"""🚀 Recently deployed a full enterprise system to AWS ECS at Kanezen:

• Angular frontend on Amplify
• Spring Boot backend on ECS Fargate
• MySQL on RDS with VPC isolation
• CI/CD via GitHub Actions

Previously built cross-border payment infrastructure (India↔Nepal) at NCHL and payment gateway systems at Fonepay.

Open to backend/full-stack opportunities internationally.

🔗 Portfolio: {PROFILE['website']}

#Java #SpringBoot #AWS #OpenToWork #BackendDeveloper #Osaka #Japan
""",
    })

    return content

def task_content_distribution(state, dry_run=False):
    """Generate ready-to-publish content for multiple platforms."""
    log("  ── CONTENT DISTRIBUTION ──")

    content = _generate_platform_content()
    written = set(state.get("content_distributed", []))
    pending = [c for c in content if c["title"] not in written]

    if not pending:
        log("  All pre-generated content has been distributed!")
        log("  Tip: Keep writing fresh content weekly for best results.")
        return

    log(f"\n  ┌─ READY-TO-PUBLISH CONTENT ({len(pending)} articles) ──────")
    for c in pending:
        log(f"  │")
        log(f"  │ [{c['platform'].upper()}] {c['title']}")
        log(f"  │ ─────────────────────────────────────────────")
        # Show first 5 lines of body
        lines = c["body"].strip().split("\n")
        for line in lines[:8]:
            log(f"  │   {line}")
        log(f"  │   ... ({len(lines)} total lines)")
        log(f"  │")
        log(f"  │   ⚡ Copy this content, post on {c['platform']},")
        log(f"  │   then run: (will add --mark-content flag later)")
    log(f"  │")
    log(f"  │ WHY THIS WORKS:")
    log(f"  │   • Each article = dofollow backlink from high-DA domain")
    log(f"  │   • Qiita/Zenn articles rank on Google JP within 24 hours")
    log(f"  │   • dev.to articles rank on Google within 48 hours")
    log(f"  │   • Every platform profile = another entity signal")
    log(f"  │   • Content = proof of expertise (E-E-A-T signal)")
    log(f"  └────────────────────────────────────────────────────")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 13: KEYWORD EXPLOSION (daily)
# ═════════════════════════════════════════════════════════════════════════════

def _generate_long_tail_keywords():
    """Generate hundreds of long-tail keyword variations."""
    # Base terms
    names = ["rajan paudel", "Rajan Paudel"]
    titles = [
        "java developer", "spring boot developer", "backend developer",
        "full stack developer", "software engineer", "java engineer",
        "backend engineer", "full stack engineer", "system engineer",
    ]
    locations = [
        "osaka", "japan", "osaka japan", "kansai",
    ]
    techs = [
        "java", "spring boot", "aws", "angular", "react",
        "microservices", "docker", "kubernetes", "fintech",
        "payment systems", "spring cloud",
    ]
    intents = [
        "hire", "for hire", "available", "open to work",
        "looking for job", "portfolio", "resume", "cv",
        "freelance", "contract", "remote",
    ]
    countries = [
        "australia", "new zealand", "germany", "netherlands",
        "switzerland", "ireland", "sweden", "denmark", "norway",
        "finland", "austria", "belgium", "france", "uae",
    ]

    keywords = set()

    # Name + variations
    for name in names:
        keywords.add(name)
        for title in titles:
            keywords.add(f"{name} {title}")
        for loc in locations:
            keywords.add(f"{name} {loc}")
        for tech in techs:
            keywords.add(f"{name} {tech}")

    # Title + location
    for title in titles:
        for loc in locations:
            keywords.add(f"{title} {loc}")
        for intent in intents:
            keywords.add(f"{title} {intent}")

    # Tech + location
    for tech in techs:
        for loc in locations:
            keywords.add(f"{tech} developer {loc}")
            keywords.add(f"{tech} engineer {loc}")

    # Title + country (for international job search)
    for title in titles[:4]:
        for country in countries:
            keywords.add(f"{title} {country}")

    # Japanese long-tail
    titles_jp = [
        "Javaエンジニア", "バックエンドエンジニア", "フルスタックエンジニア",
        "Spring Bootエンジニア", "Java開発者", "ソフトウェアエンジニア",
        "Javaバックエンド", "システムエンジニア",
    ]
    locations_jp = ["大阪", "日本", "関西", "大阪市"]
    intents_jp = [
        "採用", "求人", "募集", "転職", "ポートフォリオ",
        "即戦力", "経験者", "中途採用",
    ]

    for title in titles_jp:
        for loc in locations_jp:
            keywords.add(f"{title} {loc}")
        for intent in intents_jp:
            keywords.add(f"{title} {intent}")

    # Name in Japanese
    keywords.add("ラジャン パウデル")
    keywords.add("パウデル ラジャン")
    keywords.add("ラジャンパウデル")
    keywords.add("ラジャン パウデル エンジニア")
    keywords.add("パウデルラジャン Java")
    keywords.add("Rajan Paudel 大阪")
    keywords.add("Rajan Paudel エンジニア")

    return sorted(keywords)

def _check_keyword_difficulty(keyword):
    """Quick check: count how many results exist for this keyword."""
    url = f"https://www.google.com/search?{urlencode({'q': keyword})}"
    text = safe_fetch(url, timeout=15, use_bot=False)
    if not text:
        return -1
    m = re.search(r'About\s+([\d,]+)\s+results', text)
    if m:
        return int(m.group(1).replace(",", ""))
    return -1

def task_keyword_explosion(state, dry_run=False):
    """Generate and analyze hundreds of keyword variations."""
    log("  ── KEYWORD EXPLOSION ──")

    keywords = _generate_long_tail_keywords()
    log(f"    Generated {len(keywords)} long-tail keyword variations")

    if dry_run:
        log("  [dry-run] Would sample-check keyword difficulty")
        for kw in list(keywords)[:10]:
            log(f"    - {kw}")
        return

    # Sample check: pick 10 random keywords and check difficulty
    sample = random.sample(keywords, min(10, len(keywords)))
    log(f"    Sampling {len(sample)} keywords for difficulty...")

    easy_wins = []
    for kw in sample:
        results = _check_keyword_difficulty(kw)
        if results >= 0:
            difficulty = "EASY" if results < 100000 else "MEDIUM" if results < 1000000 else "HARD"
            log(f"      \"{kw}\" → {results:,} results ({difficulty})")
            if results < 500000:
                easy_wins.append({"keyword": kw, "results": results, "difficulty": difficulty})
        time.sleep(random.uniform(12, 25))

    if easy_wins:
        log(f"\n  ┌─ EASY WIN KEYWORDS ({len(easy_wins)}) ──────────────────")
        log(f"  │ Target these keywords — low competition!")
        for kw_info in sorted(easy_wins, key=lambda x: x["results"]):
            log(f"  │   \"{kw_info['keyword']}\" ({kw_info['results']:,} results)")
        log(f"  │")
        log(f"  │ HOW TO USE:")
        log(f"  │   1. Write Qiita/Zenn articles targeting these exact phrases")
        log(f"  │   2. Add them as alt text / meta keywords on your site")
        log(f"  │   3. Use in LinkedIn/Twitter posts")
        log(f"  │   4. Answer Teratail/SO questions using these terms")
        log(f"  └────────────────────────────────────────────────────")

    state["keyword_variations"] = len(keywords)
    state["easy_win_keywords"] = [kw["keyword"] for kw in easy_wins]

    # Full keyword list for reference
    log(f"\n    Full keyword list ({len(keywords)} total):")
    log(f"    EN keywords: {sum(1 for k in keywords if not any(ord(c) > 127 for c in k))}")
    log(f"    JP keywords: {sum(1 for k in keywords if any(ord(c) > 127 for c in k))}")


# ═════════════════════════════════════════════════════════════════════════════
#  DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════

def _format_uptime():
    """Format uptime since script start."""
    elapsed = time.time() - _start_time
    hours = int(elapsed // 3600)
    mins = int((elapsed % 3600) // 60)
    if hours > 0:
        return f"{hours}h {mins}m"
    return f"{mins}m"

def _get_latest_health(state):
    """Get the most recent health check."""
    checks = state.get("health_checks", [])
    return checks[-1] if checks else {}

def _get_latest_rankings(state):
    """Get the most recent ranking for each engine+keyword."""
    latest = {}
    for entry in state.get("rankings_history", []):
        key = f"{entry['engine']}:{entry['keyword']}"
        latest[key] = entry
    return latest

def _count_todays_pings(state):
    """Count pings sent today."""
    today = datetime.now().strftime("%Y-%m-%d")
    count = 0
    for entry in state.get("ping_log", []):
        if entry.get("timestamp", "").startswith(today):
            count += 1
    return count

def print_dashboard(state):
    """Print compact SEO dashboard."""
    health = _get_latest_health(state)
    rankings = _get_latest_rankings(state)
    pings_today = _count_todays_pings(state)
    dirs_done = len(state.get("directories_submitted", []))
    dirs_total = len(DIRECTORIES)
    opps = len(state.get("backlink_opportunities", []))

    # Health line
    if health:
        status = "UP" if health.get("up") else "DOWN"
        ms = health.get("response_ms", "?")
        ssl_days = health.get("ssl_days_left", "?")
        ps_mobile = health.get("pagespeed_mobile", -1)
        ps_str = f"PS:{ps_mobile}" if ps_mobile >= 0 else "PS:?"
        health_line = f"  {status} {ms}ms  SSL:{ssl_days}d  {ps_str}"
    else:
        health_line = "  Not checked yet"

    # Best ranking line
    best_rankings = []
    for key, entry in rankings.items():
        pos = entry.get("position", -1)
        if pos > 0:
            engine = entry["engine"][:1].upper()
            kw = entry["keyword"][:20]
            best_rankings.append(f"\"{kw}\" {engine}:#{pos}")

    rank_line = ", ".join(best_rankings[:3]) if best_rankings else "No rankings yet"

    # Next task
    next_task = None
    next_in = float("inf")
    for task_name, interval in TASK_SCHEDULE.items():
        last = state["last_run"].get(task_name, 0)
        remaining = (interval * 60) - (time.time() - last)
        if remaining < next_in:
            next_in = remaining
            next_task = task_name

    next_str = f"{next_task} in {max(0, int(next_in/60))}m" if next_task else "?"

    w = 60
    print(f"\n{'╔' + '═'*w + '╗'}")
    print(f"{'║'}  SEO BOOSTER — {BOT_DOMAIN:<{w-18}}{'║'}")
    print(f"{'║'}  Running: {_format_uptime():<{w-12}}{'║'}")
    print(f"{'╠' + '═'*w + '╣'}")
    print(f"{'║'}  HEALTH  {health_line:<{w-10}}{'║'}")
    print(f"{'║'}  RANKS   {rank_line:<{w-10}}{'║'}")
    print(f"{'║'}  PINGS   {pings_today} today{' '*(w-16-len(str(pings_today)))}{'║'}")
    print(f"{'║'}  DIRS    {dirs_done}/{dirs_total} submitted{' '*(w-22-len(str(dirs_done))-len(str(dirs_total)))}{'║'}")
    print(f"{'║'}  OPPS    {opps} backlink opportunities{' '*(w-30-len(str(opps)))}{'║'}")
    print(f"{'║'}  NEXT    {next_str:<{w-10}}{'║'}")
    print(f"{'╚' + '═'*w + '╝'}", flush=True)


def show_status(state):
    """Show detailed SEO status dashboard (--status flag)."""
    print(f"\n{'='*60}")
    print(f"  SEO BOOSTER STATUS — {BOT_DOMAIN}")
    print(f"{'='*60}")

    # Health
    health = _get_latest_health(state)
    if health:
        print(f"\n  SITE HEALTH (last check: {health.get('timestamp', '?')})")
        print(f"    HTTP Status:    {health.get('http_status', '?')}")
        print(f"    Response Time:  {health.get('response_ms', '?')}ms")
        print(f"    SSL Valid:      {health.get('ssl_valid', '?')} ({health.get('ssl_days_left', '?')} days left)")
        print(f"    Sitemap:        {'OK' if health.get('sitemap_accessible') else 'NOT FOUND'} ({health.get('sitemap_url_count', '?')} URLs)")
        print(f"    PageSpeed:      Mobile={health.get('pagespeed_mobile', '?')} Desktop={health.get('pagespeed_desktop', '?')}")

        blocked = health.get("robots_blocked_bots", [])
        if blocked:
            print(f"    ⚠ Blocked bots: {', '.join(blocked)}")
        else:
            print(f"    robots.txt:     OK (no bots blocked)")
    else:
        print(f"\n  No health checks yet. Run: python3 seo_booster.py --task health")

    # Rankings
    rankings = _get_latest_rankings(state)
    if rankings:
        print(f"\n  SEARCH RANKINGS")
        print(f"    {'Engine':<12} {'Keyword':<35} {'Position'}")
        print(f"    {'─'*12} {'─'*35} {'─'*10}")
        for key, entry in sorted(rankings.items()):
            pos = entry.get("position", -1)
            pos_str = f"#{pos}" if pos > 0 else "not found"
            engine = entry["engine"]
            kw = entry["keyword"][:33]
            print(f"    {engine:<12} {kw:<35} {pos_str}")
    else:
        print(f"\n  No rankings data yet. Run: python3 seo_booster.py --task serp")

    # Directories
    submitted = set(state.get("directories_submitted", []))
    print(f"\n  DIRECTORIES: {len(submitted)}/{len(DIRECTORIES)} submitted")
    if submitted:
        print(f"    Done: {', '.join(sorted(submitted))}")
    pending = [d["name"] for d in DIRECTORIES if d["name"] not in submitted]
    if pending:
        print(f"    Pending: {', '.join(pending[:10])}{'...' if len(pending) > 10 else ''}")

    # Pings
    pings_today = _count_todays_pings(state)
    total_pings = len(state.get("ping_log", []))
    print(f"\n  PINGS: {pings_today} today, {total_pings} total")

    # Backlinks
    opps = state.get("backlink_opportunities", [])
    print(f"\n  BACKLINK OPPORTUNITIES: {len(opps)}")
    for o in opps[-5:]:
        print(f"    [{o.get('type', '?')}] {o.get('url', '?')}")

    # Competitors
    competitors = state.get("competitor_profiles", [])
    print(f"\n  COMPETITORS TRACKED: {len(competitors)}")
    for c in competitors[-5:]:
        print(f"    {c.get('domain', '?')} (for \"{c.get('keyword', '?')}\")")

    # Schema recommendations
    recs = state.get("schema_recommendations", [])
    if recs:
        print(f"\n  SCHEMA RECOMMENDATIONS:")
        for r in recs:
            print(f"    [{r.get('priority', '?')}] Add {r.get('type', '?')} schema")

    print(f"\n{'='*60}\n")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 14: STRUCTURED DATA VALIDATION (every 12 hours)
# ═════════════════════════════════════════════════════════════════════════════

def task_structured_data(state, dry_run=False):
    """Validate JSON-LD structured data on every page."""
    log("  ── STRUCTURED DATA VALIDATION ──")

    if dry_run:
        log("  [dry-run] Would validate JSON-LD on all pages")
        return

    pages = _fetch_sitemap_urls()
    log(f"    Checking structured data on {len(pages)} pages...")

    check = {
        "timestamp": datetime.now().isoformat(),
        "pages_checked": 0,
        "schemas_found": [],
        "issues": [],
    }

    required_schemas = {"Person", "WebSite", "WebPage", "BreadcrumbList"}

    for url in pages[:20]:
        html = safe_fetch(url, timeout=15)
        if not html:
            continue
        check["pages_checked"] += 1

        # Extract JSON-LD blocks
        bs4 = get_bs4()
        soup = bs4.BeautifulSoup(html, "html.parser")
        ld_scripts = soup.find_all("script", {"type": "application/ld+json"})

        page_schemas = set()
        for script in ld_scripts:
            try:
                data = json.loads(script.string)
                items = data if isinstance(data, list) else [data]
                for item in items:
                    schema_type = item.get("@type", "Unknown")
                    page_schemas.add(schema_type)
                    if schema_type not in check["schemas_found"]:
                        check["schemas_found"].append(schema_type)

                    # Validate required fields per type
                    if schema_type == "Person":
                        for field in ("name", "url", "jobTitle"):
                            if not item.get(field):
                                check["issues"].append(f"{url}: Person missing '{field}'")
                    elif schema_type == "WebSite":
                        if not item.get("url"):
                            check["issues"].append(f"{url}: WebSite missing 'url'")
                    elif schema_type == "WebPage":
                        for field in ("name", "description"):
                            if not item.get(field):
                                check["issues"].append(f"{url}: WebPage missing '{field}'")
            except (json.JSONDecodeError, TypeError, AttributeError):
                check["issues"].append(f"{url}: Malformed JSON-LD block")

        # Check for missing schema types on main page
        if url == SITE_URL or url == SITE_URL + "/":
            missing = required_schemas - page_schemas
            for m in missing:
                check["issues"].append(f"Homepage missing {m} schema")

        time.sleep(random.uniform(1, 3))

    log(f"    Pages checked: {check['pages_checked']}")
    log(f"    Schema types found: {', '.join(check['schemas_found']) or 'NONE'}")

    if check["issues"]:
        log(f"    Issues ({len(check['issues'])}):")
        for issue in check["issues"][:10]:
            log(f"      ✗ {issue}")
    else:
        log(f"    ✓ All structured data valid")

    state["structured_data_checks"].append(check)
    log("    Structured data validation complete")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 15: BROKEN LINK CHECKER (daily)
# ═════════════════════════════════════════════════════════════════════════════

def task_broken_links(state, dry_run=False):
    """Crawl site and find broken internal/external links."""
    log("  ── BROKEN LINK CHECKER ──")

    if dry_run:
        log("  [dry-run] Would crawl site for broken links")
        return

    pages = _fetch_sitemap_urls()
    log(f"    Crawling {len(pages)} pages for broken links...")

    broken = []
    checked_urls = set()

    for page_url in pages[:15]:
        html = safe_fetch(page_url, timeout=15)
        if not html:
            continue

        bs4 = get_bs4()
        soup = bs4.BeautifulSoup(html, "html.parser")
        links = soup.find_all("a", href=True)

        for link in links:
            href = link["href"].strip()

            # Skip anchors, mailto, tel, javascript
            if href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue

            # Resolve relative URLs
            if href.startswith("/"):
                href = SITE_URL + href
            elif not href.startswith("http"):
                continue

            # Skip already checked
            if href in checked_urls:
                continue
            checked_urls.add(href)

            # Only check links pointing to our domain or external links we reference
            parsed = urlparse(href)
            is_internal = BOT_DOMAIN in parsed.netloc

            status, resp_time, _ = safe_fetch_status(href, timeout=10, use_bot=True)

            if status == 0:
                broken.append({
                    "source": page_url,
                    "target": href,
                    "status": "timeout",
                    "internal": is_internal,
                })
                log(f"      ✗ TIMEOUT: {href} (from {page_url})")
            elif status >= 400:
                broken.append({
                    "source": page_url,
                    "target": href,
                    "status": status,
                    "internal": is_internal,
                })
                log(f"      ✗ {status}: {href} (from {page_url})")

            time.sleep(random.uniform(0.5, 2))

    log(f"    Links checked: {len(checked_urls)}")
    log(f"    Broken links found: {len(broken)}")

    internal_broken = [b for b in broken if b["internal"]]
    external_broken = [b for b in broken if not b["internal"]]

    if internal_broken:
        log(f"    CRITICAL — {len(internal_broken)} broken internal links:")
        for b in internal_broken:
            log(f"      {b['status']}: {b['target']}")

    if external_broken:
        log(f"    Warning — {len(external_broken)} broken external links:")
        for b in external_broken[:10]:
            log(f"      {b['status']}: {b['target']}")

    if not broken:
        log(f"    ✓ No broken links found")

    state["broken_links_found"] = broken
    log("    Broken link check complete")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 16: MULTI-ENGINE INDEXING (every 8 hours)
# ═════════════════════════════════════════════════════════════════════════════

def task_multi_engine_index(state, dry_run=False):
    """Submit site to Yandex, Bing IndexNow, Naver, Seznam, and other search engines."""
    log("  ── MULTI-ENGINE INDEXING ──")

    if dry_run:
        log("  [dry-run] Would submit to Yandex, Naver, Seznam, Bing IndexNow")
        return

    pages = _fetch_sitemap_urls()
    results = {}

    # 1. Bing IndexNow (batch submit all pages)
    log("    Submitting to Bing IndexNow...")
    try:
        payload = {
            "host": BOT_DOMAIN,
            "key": INDEXNOW_KEY,
            "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
            "urlList": pages[:100],
        }
        r = get_requests().post(
            "https://api.indexnow.org/indexnow",
            json=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=15,
        )
        results["indexnow"] = r.status_code in (200, 202)
        log(f"      {'✓' if results['indexnow'] else '✗'} IndexNow: {r.status_code}")
        r.close()
    except Exception as e:
        results["indexnow"] = False
        log(f"      ✗ IndexNow error: {e}")

    time.sleep(2)

    # 2. Yandex webmaster ping
    log("    Pinging Yandex...")
    try:
        yandex_url = f"https://yandex.com/indexnow?url={quote_plus(SITE_URL)}&key={INDEXNOW_KEY}"
        r = get_requests().get(yandex_url, headers=bot_headers(), timeout=15)
        results["yandex"] = r.status_code in (200, 202)
        log(f"      {'✓' if results['yandex'] else '✗'} Yandex: {r.status_code}")
        r.close()
    except Exception as e:
        results["yandex"] = False
        log(f"      ✗ Yandex error: {e}")

    time.sleep(2)

    # 3. Naver webmaster ping
    log("    Pinging Naver...")
    try:
        naver_url = f"https://searchadvisor.naver.com/indexnow?url={quote_plus(SITE_URL)}&key={INDEXNOW_KEY}"
        r = get_requests().get(naver_url, headers=bot_headers(), timeout=15)
        results["naver"] = r.status_code in (200, 202)
        log(f"      {'✓' if results['naver'] else '✗'} Naver: {r.status_code}")
        r.close()
    except Exception as e:
        results["naver"] = False
        log(f"      ✗ Naver error: {e}")

    time.sleep(2)

    # 4. Seznam.cz (Czech search engine, supports IndexNow)
    log("    Pinging Seznam...")
    try:
        seznam_url = f"https://search.seznam.cz/indexnow?url={quote_plus(SITE_URL)}&key={INDEXNOW_KEY}"
        r = get_requests().get(seznam_url, headers=bot_headers(), timeout=15)
        results["seznam"] = r.status_code in (200, 202)
        log(f"      {'✓' if results['seznam'] else '✗'} Seznam: {r.status_code}")
        r.close()
    except Exception as e:
        results["seznam"] = False
        log(f"      ✗ Seznam error: {e}")

    time.sleep(2)

    # 5. Google ping (sitemap)
    log("    Pinging Google sitemap...")
    try:
        google_url = f"https://www.google.com/ping?sitemap={quote_plus(SITEMAP_URL)}"
        r = get_requests().get(google_url, headers=bot_headers(), timeout=15)
        results["google_sitemap"] = r.status_code == 200
        log(f"      {'✓' if results['google_sitemap'] else '✗'} Google Sitemap Ping: {r.status_code}")
        r.close()
    except Exception as e:
        results["google_sitemap"] = False
        log(f"      ✗ Google ping error: {e}")

    time.sleep(2)

    # 6. Bing sitemap ping
    log("    Pinging Bing sitemap...")
    try:
        bing_url = f"https://www.bing.com/ping?sitemap={quote_plus(SITEMAP_URL)}"
        r = get_requests().get(bing_url, headers=bot_headers(), timeout=15)
        results["bing_sitemap"] = r.status_code == 200
        log(f"      {'✓' if results['bing_sitemap'] else '✗'} Bing Sitemap Ping: {r.status_code}")
        r.close()
    except Exception as e:
        results["bing_sitemap"] = False
        log(f"      ✗ Bing ping error: {e}")

    # 7. Submit each page individually to IndexNow partners
    log(f"    Submitting {len(pages)} individual URLs to IndexNow network...")
    for page in pages[:20]:
        for engine_name, engine_url in [
            ("indexnow.org", "https://api.indexnow.org/indexnow"),
            ("bing", "https://www.bing.com/indexnow"),
            ("yandex", "https://yandex.com/indexnow"),
        ]:
            try:
                params = {"url": page, "key": INDEXNOW_KEY}
                r = get_requests().get(engine_url, params=params, headers=bot_headers(), timeout=10)
                r.close()
            except Exception:
                pass
        time.sleep(random.uniform(1, 3))

    success_count = sum(1 for v in results.values() if v)
    log(f"    Multi-engine results: {success_count}/{len(results)} successful")

    state["multi_engine_pings"].append({
        "timestamp": datetime.now().isoformat(),
        "results": results,
        "pages_submitted": len(pages),
    })


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 17: SECURITY HEADERS AUDIT (daily)
# ═════════════════════════════════════════════════════════════════════════════

def task_security_headers(state, dry_run=False):
    """Check HTTP security headers — Google uses HTTPS/security as ranking signal."""
    log("  ── SECURITY HEADERS AUDIT ──")

    if dry_run:
        log("  [dry-run] Would check security headers")
        return

    check = {
        "timestamp": datetime.now().isoformat(),
        "headers_present": [],
        "headers_missing": [],
        "score": 0,
    }

    # Headers that matter for SEO and security
    important_headers = {
        "strict-transport-security": "HSTS — tells Google site is HTTPS-only (ranking signal)",
        "content-security-policy": "CSP — prevents XSS, signals site security to crawlers",
        "x-content-type-options": "Prevents MIME sniffing attacks",
        "x-frame-options": "Prevents clickjacking",
        "referrer-policy": "Controls referrer info sent to other sites",
        "permissions-policy": "Controls browser feature access",
        "x-xss-protection": "Legacy XSS protection header",
    }

    # SEO-specific headers
    seo_headers = {
        "x-robots-tag": "Controls indexing at HTTP level (more flexible than meta robots)",
        "link": "HTTP Link header for canonical, hreflang, pagination",
        "cache-control": "Cache directives — affects page speed (ranking signal)",
        "content-encoding": "Compression (gzip/br) — affects page speed",
        "vary": "Proper Vary header for mobile/desktop serving",
    }

    try:
        r = get_requests().get(SITE_URL, headers=bot_headers(), timeout=15, allow_redirects=True)
        resp_headers = {k.lower(): v for k, v in r.headers.items()}
        r.close()

        # Check security headers
        log("    Security headers:")
        for header, description in important_headers.items():
            if header in resp_headers:
                check["headers_present"].append(header)
                check["score"] += 1
                log(f"      ✓ {header}")
            else:
                check["headers_missing"].append(header)
                log(f"      ✗ {header} — {description}")

        # Check SEO headers
        log("    SEO-relevant headers:")
        for header, description in seo_headers.items():
            if header in resp_headers:
                check["headers_present"].append(header)
                log(f"      ✓ {header}: {resp_headers[header][:80]}")
            else:
                log(f"      ~ {header} — {description}")

        # Check HTTPS redirect
        log("    HTTPS redirect:")
        try:
            r2 = get_requests().get(
                SITE_URL.replace("https://", "http://"),
                headers=bot_headers(), timeout=10, allow_redirects=False
            )
            if r2.status_code in (301, 302, 307, 308):
                location = r2.headers.get("location", "")
                if "https://" in location:
                    check["score"] += 2
                    log(f"      ✓ HTTP→HTTPS redirect ({r2.status_code})")
                else:
                    log(f"      ✗ Redirects but NOT to HTTPS: {location}")
            else:
                log(f"      ✗ No HTTPS redirect (status {r2.status_code})")
            r2.close()
        except Exception:
            log(f"      ~ Could not test HTTP redirect")

        max_score = len(important_headers) + 2  # +2 for HTTPS redirect
        pct = int(check["score"] / max_score * 100)
        log(f"    Security score: {check['score']}/{max_score} ({pct}%)")

        if check["headers_missing"]:
            log(f"    RECOMMENDATION: Add these headers to improve SEO ranking signals:")
            for h in check["headers_missing"][:5]:
                log(f"      → {h}: {important_headers.get(h, '')}")

    except Exception as e:
        log(f"    ✗ Error checking headers: {e}")

    state["security_header_checks"].append(check)


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 18: RICH PREVIEW VALIDATION (daily)
# ═════════════════════════════════════════════════════════════════════════════

def task_rich_preview(state, dry_run=False):
    """Validate Open Graph, Twitter Cards, and social previews for all pages."""
    log("  ── RICH PREVIEW VALIDATION ──")

    if dry_run:
        log("  [dry-run] Would validate OG tags, Twitter Cards, favicons")
        return

    pages = _fetch_sitemap_urls()
    log(f"    Checking rich previews on {len(pages)} pages...")

    check = {
        "timestamp": datetime.now().isoformat(),
        "pages_checked": 0,
        "issues": [],
        "og_complete": 0,
        "twitter_complete": 0,
    }

    required_og = ["og:title", "og:description", "og:image", "og:url", "og:type", "og:site_name"]
    required_twitter = ["twitter:card", "twitter:title", "twitter:description", "twitter:image"]

    for url in pages[:20]:
        html = safe_fetch(url, timeout=15)
        if not html:
            continue
        check["pages_checked"] += 1

        bs4 = get_bs4()
        soup = bs4.BeautifulSoup(html, "html.parser")

        # Check Open Graph tags
        og_found = {}
        for tag in required_og:
            meta = soup.find("meta", property=tag)
            if meta and meta.get("content"):
                og_found[tag] = meta["content"]
            else:
                check["issues"].append(f"{url}: Missing {tag}")

        if len(og_found) == len(required_og):
            check["og_complete"] += 1

        # Check Twitter Card tags
        tw_found = {}
        for tag in required_twitter:
            meta = soup.find("meta", attrs={"name": tag}) or soup.find("meta", property=tag)
            if meta and meta.get("content"):
                tw_found[tag] = meta["content"]
            else:
                check["issues"].append(f"{url}: Missing {tag}")

        if len(tw_found) == len(required_twitter):
            check["twitter_complete"] += 1

        # Check canonical tag
        canonical = soup.find("link", rel="canonical")
        if not canonical or not canonical.get("href"):
            check["issues"].append(f"{url}: Missing canonical tag")

        # Check title and meta description
        title = soup.find("title")
        if not title or not title.string or len(title.string.strip()) < 10:
            check["issues"].append(f"{url}: Title tag missing or too short")
        elif len(title.string.strip()) > 60:
            check["issues"].append(f"{url}: Title too long ({len(title.string.strip())} chars, aim for <60)")

        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc or not meta_desc.get("content"):
            check["issues"].append(f"{url}: Missing meta description")
        elif len(meta_desc["content"]) < 50:
            check["issues"].append(f"{url}: Meta description too short ({len(meta_desc['content'])} chars)")
        elif len(meta_desc["content"]) > 160:
            check["issues"].append(f"{url}: Meta description too long ({len(meta_desc['content'])} chars, aim for <160)")

        # Check hreflang for JP market
        hreflangs = soup.find_all("link", rel="alternate", hreflang=True)
        hreflang_langs = [h.get("hreflang") for h in hreflangs]
        if "ja" not in hreflang_langs and "ja-JP" not in hreflang_langs:
            check["issues"].append(f"{url}: Missing hreflang='ja' (critical for JP market)")
        if "en" not in hreflang_langs and "en-US" not in hreflang_langs:
            check["issues"].append(f"{url}: Missing hreflang='en'")

        # Check favicon
        favicon = soup.find("link", rel=lambda x: x and "icon" in x.lower() if isinstance(x, str) else (x and any("icon" in v.lower() for v in x)))
        if not favicon:
            check["issues"].append(f"{url}: Missing favicon link tag")

        # Check og:image dimensions hint
        if "og:image" in og_found:
            og_img_w = soup.find("meta", property="og:image:width")
            og_img_h = soup.find("meta", property="og:image:height")
            if not og_img_w or not og_img_h:
                check["issues"].append(f"{url}: Missing og:image:width/height (social platforms show blank preview)")

        time.sleep(random.uniform(1, 3))

    log(f"    Pages checked: {check['pages_checked']}")
    log(f"    Open Graph complete: {check['og_complete']}/{check['pages_checked']}")
    log(f"    Twitter Cards complete: {check['twitter_complete']}/{check['pages_checked']}")

    if check["issues"]:
        # Group issues by type
        unique_types = set()
        for issue in check["issues"]:
            part = issue.split(": ", 1)[-1] if ": " in issue else issue
            unique_types.add(part.split(" (")[0])

        log(f"    Issues found ({len(check['issues'])} total, {len(unique_types)} unique types):")
        shown = set()
        for issue in check["issues"]:
            itype = issue.split(": ", 1)[-1].split(" (")[0]
            if itype not in shown:
                shown.add(itype)
                log(f"      ✗ {issue}")
                if len(shown) >= 15:
                    break
    else:
        log(f"    ✓ All rich previews valid")

    # Actionable recommendations
    if check["og_complete"] < check["pages_checked"]:
        log(f"    FIX: Add Open Graph tags — this controls how your site appears on Facebook, LinkedIn, Slack, Discord")
    if check["twitter_complete"] < check["pages_checked"]:
        log(f"    FIX: Add Twitter Card tags — controls appearance on Twitter/X when someone shares your URL")
    if any("hreflang" in i for i in check["issues"]):
        log(f"    FIX: Add hreflang tags — CRITICAL for ranking in both Google.com and Google.co.jp")

    state["rich_preview_checks"].append(check)
    log("    Rich preview validation complete")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 19: GHOST PRESENCE — invisible footprint expansion (every 6 hours)
# ═════════════════════════════════════════════════════════════════════════════

def _ping_webmention_endpoints():
    """Send Webmention pings to sites that accept them — creates backlink signals."""
    # Webmention: when you mention a URL and ping their endpoint,
    # it creates a verified reference. IndieWeb sites display these.
    targets = [
        # IndieWeb discovery endpoints — pinging these registers your URL
        ("https://webmention.io/rajanpaudel.dev/webmention", SITE_URL),
        # Bridgy — connects web to social networks, creates syndication links
        ("https://brid.gy/publish/webmention", SITE_URL),
    ]
    sent = 0
    for endpoint, source in targets:
        try:
            r = get_requests().post(endpoint, data={
                "source": source,
                "target": source,
            }, headers=bot_headers(), timeout=10)
            if r.status_code in (200, 201, 202):
                sent += 1
            r.close()
        except Exception:
            pass
        time.sleep(2)
    return sent


def _tickle_dns_resolvers():
    """Query your domain from public DNS resolvers — keeps DNS cache hot worldwide."""
    import dns.resolver
    resolvers = [
        "8.8.8.8", "8.8.4.4",           # Google
        "1.1.1.1", "1.0.0.1",           # Cloudflare
        "9.9.9.9",                        # Quad9
        "208.67.222.222",                 # OpenDNS
        "77.88.8.8",                      # Yandex DNS
        "119.29.29.29",                   # DNSPod (China)
        "223.5.5.5",                      # AliDNS (China)
        "168.126.63.1",                   # Korean Telecom
        "180.76.76.76",                   # Baidu DNS
    ]
    warmed = 0
    for ns in resolvers:
        try:
            resolver = dns.resolver.Resolver()
            resolver.nameservers = [ns]
            resolver.lifetime = 5
            # Query A, AAAA, MX, TXT — each record type cached separately
            for qtype in ("A", "AAAA", "TXT", "MX"):
                try:
                    resolver.resolve(BOT_DOMAIN, qtype)
                    warmed += 1
                except Exception:
                    pass
        except Exception:
            pass
    return warmed


def _trigger_ct_log_lookup():
    """Query Certificate Transparency logs for your domain.
    CT monitors index these queries — creates another reference point."""
    ct_endpoints = [
        f"https://crt.sh/?q={BOT_DOMAIN}&output=json",
        f"https://transparencyreport.google.com/transparencyreport/api/v3/httpsreport/ct/certsearch?include_expired=false&include_subdomains=true&domain={BOT_DOMAIN}",
    ]
    found = 0
    for ep in ct_endpoints:
        try:
            r = get_requests().get(ep, headers=browser_headers(), timeout=15)
            if r.status_code == 200:
                found += 1
            r.close()
        except Exception:
            pass
        time.sleep(2)
    return found


def _warm_cdn_pops():
    """Fetch your site from different DNS resolver perspectives.
    Cloudflare caches content per-PoP — warming from different resolvers
    ensures your site is cached at more edge locations."""
    urls = [
        SITE_URL,
        f"{SITE_URL}/llms.txt",
        f"{SITE_URL}/resume.json",
        f"{SITE_URL}/llms-full.txt",
        f"{SITE_URL}/feed.xml",
        f"{SITE_URL}/sitemap.xml",
        f"{SITE_URL}/.well-known/hiring",
    ]
    warmed = 0
    for url in urls:
        for accept in [
            "text/html", "application/json", "text/plain",
            "application/xml", "application/ld+json",
        ]:
            try:
                r = get_requests().get(url, headers={
                    **bot_headers(),
                    "Accept": accept,
                    "Accept-Language": random.choice([
                        "en-US,en;q=0.9",
                        "ja-JP,ja;q=0.9,en;q=0.8",
                        "ko-KR,ko;q=0.9",
                        "zh-CN,zh;q=0.9",
                    ]),
                }, timeout=10)
                if r.status_code == 200:
                    warmed += 1
                r.close()
            except Exception:
                pass
            time.sleep(random.uniform(0.5, 1.5))
    return warmed


def _probe_ai_training_pipelines():
    """Fetch your site the way AI training crawlers do — with specific Accept
    headers and patterns that match how GPTBot, ClaudeBot etc. crawl.
    This warms your content in any intermediate caches/CDNs these crawlers use."""
    ai_like_headers = [
        {"User-Agent": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko)", "Accept": "text/html,text/plain"},
        {"User-Agent": "Mozilla/5.0 (compatible)", "Accept": "*/*", "Accept-Language": "en"},
        {"User-Agent": "Mozilla/5.0", "Accept": "text/html", "Accept-Encoding": "gzip"},
    ]
    urls = [
        f"{SITE_URL}/llms.txt",
        f"{SITE_URL}/llms-full.txt",
        f"{SITE_URL}/resume.json",
        SITE_URL,
    ]
    fetched = 0
    for url in urls:
        for headers in ai_like_headers:
            try:
                r = get_requests().get(url, headers=headers, timeout=10)
                if r.status_code == 200:
                    fetched += 1
                r.close()
            except Exception:
                pass
            time.sleep(random.uniform(1, 3))
    return fetched


def _register_on_aggregators():
    """Submit site to web aggregators and link directories that auto-index."""
    submissions = [
        # Common Crawl — checking if your site is in their index triggers re-crawl
        (f"https://index.commoncrawl.org/CC-MAIN-2024-10-index?url={BOT_DOMAIN}&output=json", "GET"),
        # Wayback Machine availability check — also signals "this URL matters"
        (f"https://archive.org/wayback/available?url={SITE_URL}", "GET"),
        # W3C validator — creates a reference in W3C's logs
        (f"https://validator.w3.org/nu/?doc={quote_plus(SITE_URL)}&out=json", "GET"),
        # Security headers check — creates reference in their database
        (f"https://securityheaders.com/?q={quote_plus(SITE_URL)}&followRedirects=on", "GET"),
        # SSL Labs — creates reference, also useful for security audit
        (f"https://api.ssllabs.com/api/v3/analyze?host={BOT_DOMAIN}&fromCache=on&maxAge=24", "GET"),
        # BuiltWith — tech profiler, creates a page about your site
        (f"https://api.builtwith.com/free1/api.json?KEY=&LOOKUP={BOT_DOMAIN}", "GET"),
        # PageSpeed Insights — creates reference in Google's systems
        (f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={quote_plus(SITE_URL)}&strategy=mobile", "GET"),
    ]
    registered = 0
    for url, method in submissions:
        try:
            r = get_requests().get(url, headers=browser_headers(), timeout=20)
            if r.status_code in (200, 301, 302):
                registered += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(2, 5))
    return registered


def _whois_self_lookup():
    """Query WHOIS/RDAP for your domain — creates activity signals in registrar logs."""
    rdap_urls = [
        f"https://rdap.cloudflare.com/domain/{BOT_DOMAIN}",
        f"https://rdap.org/domain/{BOT_DOMAIN}",
        f"https://dns.google/resolve?name={BOT_DOMAIN}&type=ANY",
        f"https://cloudflare-dns.com/dns-query?name={BOT_DOMAIN}&type=A",
    ]
    queried = 0
    for url in rdap_urls:
        try:
            headers = {"Accept": "application/rdap+json, application/dns-json, application/json"}
            r = get_requests().get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                queried += 1
            r.close()
        except Exception:
            pass
        time.sleep(2)
    return queried


def task_ghost_presence(state, dry_run=False):
    """Invisible footprint expansion — no visible trace, but widens your digital shadow."""
    log("  ── GHOST PRESENCE ──")

    if dry_run:
        log("  [dry-run] Would expand invisible presence signals")
        return

    # 1. Webmention pings
    log("    Sending Webmention pings...")
    wm = _ping_webmention_endpoints()
    log(f"      Webmentions: {wm} sent")

    # 2. DNS resolver warming
    log("    Warming DNS caches worldwide...")
    dns_warmed = _tickle_dns_resolvers()
    log(f"      DNS queries: {dns_warmed} warmed across global resolvers")

    # 3. CT log lookups
    log("    Triggering CT log lookups...")
    ct = _trigger_ct_log_lookup()
    log(f"      CT logs: {ct} queried")

    # 4. CDN PoP warming
    log("    Warming CDN edge caches...")
    cdn = _warm_cdn_pops()
    log(f"      CDN cache: {cdn} edge hits")

    # 5. AI training pipeline probing
    log("    Probing AI training pipelines...")
    ai = _probe_ai_training_pipelines()
    log(f"      AI pipeline probes: {ai}")

    # 6. Aggregator registration
    log("    Registering on web aggregators...")
    agg = _register_on_aggregators()
    log(f"      Aggregators: {agg} registered")

    # 7. WHOIS/RDAP self-lookup
    log("    WHOIS/RDAP self-lookup...")
    whois = _whois_self_lookup()
    log(f"      RDAP queries: {whois}")

    state.setdefault("ghost_presence", []).append({
        "timestamp": datetime.now().isoformat(),
        "webmentions": wm, "dns_warmed": dns_warmed,
        "ct_logs": ct, "cdn_warmed": cdn,
        "ai_probes": ai, "aggregators": agg, "rdap": whois,
    })


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 20: PHANTOM CRAWL BAIT — attract crawlers to your new content (every 8h)
# ═════════════════════════════════════════════════════════════════════════════

def _ping_feed_aggregators():
    """Notify feed aggregators that your Atom feed has updated content."""
    feed_url = f"{SITE_URL}/feed.xml"
    hubs = [
        # Google PubSubHubbub
        ("https://pubsubhubbub.appspot.com/publish", {"hub.mode": "publish", "hub.url": feed_url}),
        # Superfeedr (another WebSub hub)
        ("https://push.superfeedr.com/", {"hub.mode": "publish", "hub.url": feed_url}),
    ]
    notified = 0
    for hub_url, data in hubs:
        try:
            r = get_requests().post(hub_url, data=data, timeout=10)
            if r.status_code in (200, 204):
                notified += 1
            r.close()
        except Exception:
            pass
        time.sleep(2)
    return notified


def _trigger_social_previews():
    """Hit social platform preview/unfurl endpoints to cache your OG data.
    When someone eventually shares your URL, the preview is instant."""
    # These endpoints fetch and cache your OG tags
    preview_triggers = [
        # Facebook/Meta debugger scrape
        f"https://graph.facebook.com/?id={quote_plus(SITE_URL)}&scrape=true",
        # LinkedIn post inspector (triggers their crawler to cache your page)
        f"https://www.linkedin.com/sharing/share-offsite/?url={quote_plus(SITE_URL)}",
        # Telegram instant view (fetches and caches page)
        f"https://t.me/iv?url={quote_plus(SITE_URL)}&rhash=",
        # Pinterest rich pin validator
        f"https://developers.pinterest.com/tools/url-debugger/?link={quote_plus(SITE_URL)}",
    ]
    cached = 0
    for url in preview_triggers:
        try:
            r = get_requests().get(url, headers=browser_headers(), timeout=15, allow_redirects=True)
            if r.status_code in (200, 301, 302):
                cached += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(2, 5))
    return cached


def _self_refer():
    """Visit your own site with Referer headers from high-authority domains.
    Some analytics and crawler systems log incoming referrer domains,
    creating tiny association signals between your site and these domains."""
    referrers = [
        "https://www.google.com/search?q=java+engineer+osaka",
        "https://www.google.co.jp/search?q=Javaエンジニア+大阪",
        "https://www.linkedin.com/search/results/people/?keywords=rajan+paudel",
        "https://github.com/search?q=spring+boot+payment&type=repositories",
        "https://stackoverflow.com/questions/tagged/spring-boot",
        "https://news.ycombinator.com/",
        "https://www.wantedly.com/projects",
        "https://www.green-japan.com/",
        "https://qiita.com/search?q=Spring+Boot",
        "https://zenn.dev/search?q=Java",
        "https://www.bizreach.jp/",
        "https://findy-code.io/",
        "https://type.jp/",
    ]
    visited = 0
    target_pages = [
        SITE_URL,
        f"{SITE_URL}/llms.txt",
        f"{SITE_URL}/resume.json",
    ]
    for ref in referrers:
        target = random.choice(target_pages)
        try:
            headers = {
                **browser_headers(),
                "Referer": ref,
                "Origin": urlparse(ref).scheme + "://" + urlparse(ref).netloc,
            }
            r = get_requests().get(target, headers=headers, timeout=10)
            if r.status_code == 200:
                visited += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(1, 3))
    return visited


def _tickle_search_suggest():
    """Make search queries that include your name + keywords.
    Over time, this can influence autocomplete suggestions.
    Uses Google/Bing suggest APIs — read-only, just fetching suggestions."""
    suggest_queries = [
        "rajan paudel java", "rajan paudel osaka", "rajan paudel engineer",
        "rajan paudel spring boot", "rajan paudel portfolio",
        "rajanpaudel.dev", "パウデル ラジャン エンジニア",
        "パウデル ラジャン 大阪", "rajan paudel developer japan",
    ]
    fetched = 0
    for q in suggest_queries:
        # Google suggest
        try:
            url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={quote_plus(q)}"
            r = get_requests().get(url, headers=browser_headers(), timeout=10)
            if r.status_code == 200:
                fetched += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(2, 5))
        # Bing suggest
        try:
            url = f"https://api.bing.com/osjson.aspx?query={quote_plus(q)}"
            r = get_requests().get(url, headers=browser_headers(), timeout=10)
            if r.status_code == 200:
                fetched += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(2, 5))
    return fetched


def task_phantom_crawl_bait(state, dry_run=False):
    """Attract crawlers and cache your content in invisible places."""
    log("  ── PHANTOM CRAWL BAIT ──")

    if dry_run:
        log("  [dry-run] Would trigger social previews, feed pings, referrer signals")
        return

    # 1. Feed aggregator pings
    log("    Pinging feed aggregators...")
    feeds = _ping_feed_aggregators()
    log(f"      Feed aggregators: {feeds} notified")

    # 2. Social preview caching
    log("    Pre-caching social previews...")
    previews = _trigger_social_previews()
    log(f"      Social previews: {previews} cached")

    # 3. Self-refer from authority domains
    log("    Generating referrer signals...")
    refs = _self_refer()
    log(f"      Referrer signals: {refs} created")

    # 4. Search suggest tickling
    log("    Tickling search suggest APIs...")
    suggests = _tickle_search_suggest()
    log(f"      Suggest queries: {suggests} fetched")

    state.setdefault("phantom_crawl_bait", []).append({
        "timestamp": datetime.now().isoformat(),
        "feed_pings": feeds, "social_previews": previews,
        "referrer_signals": refs, "suggest_tickles": suggests,
    })


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 21: KNOWLEDGE GRAPH SEEDING — make yourself a "known entity" (daily)
# ═════════════════════════════════════════════════════════════════════════════

def _query_knowledge_panels():
    """Check if Google/Bing have a knowledge panel for you.
    Querying this repeatedly signals that people are looking for you as an entity."""
    entity_queries = [
        f"https://www.google.com/search?q={quote_plus('Rajan Paudel software engineer')}&kgmid=",
        f"https://www.google.com/search?q={quote_plus('パウデル ラジャン エンジニア')}",
        f"https://www.google.co.jp/search?q={quote_plus('パウデル ラジャン')}&hl=ja",
        f"https://www.bing.com/search?q={quote_plus('Rajan Paudel developer Osaka')}",
        f"https://search.yahoo.co.jp/search?p={quote_plus('パウデル ラジャン エンジニア')}",
    ]
    checked = 0
    for url in entity_queries:
        try:
            r = get_requests().get(url, headers=browser_headers(), timeout=15, allow_redirects=True)
            if r.status_code == 200:
                checked += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(5, 12))
    return checked


def _seed_wikidata_references():
    """Query Wikidata for related entities — your domain appearing in query context
    creates association signals in their analytics."""
    wikidata_queries = [
        # Query for entities related to your tech stack and location
        f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search=Osaka+software+engineer&language=en&format=json",
        f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search=Spring+Boot&language=en&format=json",
        f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search=Java+developer&language=en&format=json",
        f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search=Nepal+software&language=en&format=json",
    ]
    seeded = 0
    for url in wikidata_queries:
        try:
            r = get_requests().get(url, headers={**bot_headers(), "Referer": SITE_URL}, timeout=10)
            if r.status_code == 200:
                seeded += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(2, 5))
    return seeded


def _probe_job_board_search():
    """Search for yourself on job boards — creates "demand signal" for your profile.
    Job boards track search queries to understand what employers are looking for."""
    job_searches = [
        f"https://www.indeed.com/q-java-developer-l-osaka-japan-jobs.html",
        f"https://www.linkedin.com/jobs/search/?keywords=java+developer&location=Osaka",
        f"https://www.glassdoor.com/Job/osaka-java-developer-jobs-SRCH_IL.0,5_IC2641999_KO6,20.htm",
        f"https://jp.indeed.com/jobs?q=Java+%E3%82%A8%E3%83%B3%E3%82%B8%E3%83%8B%E3%82%A2&l=%E5%A4%A7%E9%98%AA",
        f"https://www.green-japan.com/search?q=Java+Spring+Boot",
    ]
    probed = 0
    for url in job_searches:
        try:
            r = get_requests().get(url, headers=browser_headers(), timeout=15, allow_redirects=True)
            if r.status_code == 200:
                probed += 1
            r.close()
        except Exception:
            pass
        time.sleep(random.uniform(5, 12))
    return probed


def task_knowledge_graph_seeding(state, dry_run=False):
    """Seed knowledge graph associations and entity recognition."""
    log("  ── KNOWLEDGE GRAPH SEEDING ──")

    if dry_run:
        log("  [dry-run] Would query knowledge panels, Wikidata, job boards")
        return

    # 1. Knowledge panel queries
    log("    Querying knowledge panels...")
    kp = _query_knowledge_panels()
    log(f"      Knowledge panels: {kp} queried")

    # 2. Wikidata entity seeding
    log("    Seeding Wikidata references...")
    wd = _seed_wikidata_references()
    log(f"      Wikidata queries: {wd}")

    # 3. Job board search probing
    log("    Probing job board searches...")
    jb = _probe_job_board_search()
    log(f"      Job boards probed: {jb}")

    state.setdefault("knowledge_graph_seeding", []).append({
        "timestamp": datetime.now().isoformat(),
        "knowledge_panels": kp, "wikidata": wd, "job_boards": jb,
    })


# ═════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ═════════════════════════════════════════════════════════════════════════════

TASKS = {
    "site_health":          ("Site Health",         task_site_health),
    "social_signals":       ("Social Signals",      task_social_signals),
    "ping_indexing":        ("Ping & Indexing",     task_ping_indexing),
    "ai_seo":               ("AI SEO",              task_ai_seo),
    "cache_warming":        ("Cache Warming",       task_cache_warming),
    "backlink_building":    ("Backlink Building",   task_backlink_building),
    "japanese_domination":  ("Japanese Domination", task_japanese_domination),
    "serp_monitoring":      ("SERP Monitoring",     task_serp_monitoring),
    "entity_building":      ("Entity Building",     task_entity_building),
    "content_distribution": ("Content Distribution",task_content_distribution),
    "directory_submit":     ("Directory Submit",    task_directory_submit),
    "competitor_analysis":  ("Competitor Analysis", task_competitor_analysis),
    "keyword_explosion":    ("Keyword Explosion",   task_keyword_explosion),
    "structured_data":      ("Structured Data",     task_structured_data),
    "broken_links":         ("Broken Links",        task_broken_links),
    "multi_engine_index":   ("Multi-Engine Index",  task_multi_engine_index),
    "security_headers":     ("Security Headers",    task_security_headers),
    "rich_preview":         ("Rich Preview",        task_rich_preview),
    "ghost_presence":       ("Ghost Presence",      task_ghost_presence),
    "phantom_crawl_bait":   ("Phantom Crawl Bait",  task_phantom_crawl_bait),
    "knowledge_graph":      ("Knowledge Graph",     task_knowledge_graph_seeding),
}

# Short aliases for --task flag
TASK_ALIASES = {
    "health":    "site_health",
    "social":    "social_signals",
    "ping":      "ping_indexing",
    "ai":        "ai_seo",
    "cache":     "cache_warming",
    "backlink":  "backlink_building",
    "japan":     "japanese_domination",
    "jp":        "japanese_domination",
    "serp":      "serp_monitoring",
    "entity":    "entity_building",
    "content":   "content_distribution",
    "dirs":      "directory_submit",
    "competitor":"competitor_analysis",
    "keywords":  "keyword_explosion",
    "schema":    "structured_data",
    "links":     "broken_links",
    "multieng":  "multi_engine_index",
    "security":  "security_headers",
    "preview":   "rich_preview",
    "ghost":     "ghost_presence",
    "phantom":   "phantom_crawl_bait",
    "kg":        "knowledge_graph",
}


def main():
    parser = argparse.ArgumentParser(
        description="SEO Booster for rajanpaudel.dev — continuous SEO automation"
    )
    parser.add_argument("--once", action="store_true",
                        help="Single pass of all tasks, then exit")
    parser.add_argument("--status", action="store_true",
                        help="Show SEO dashboard and exit")
    parser.add_argument("--task",
                        help="Run a single task (health, social, ping, ai, backlink, serp, dirs, competitor)")
    parser.add_argument("--mark-submitted", metavar="NAME",
                        help="Mark a directory as submitted")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview actions without making requests")
    args = parser.parse_args()

    state = load_state()

    # --status: show dashboard
    if args.status:
        show_status(state)
        return

    # --mark-submitted: mark a directory as done
    if args.mark_submitted:
        name = args.mark_submitted.strip().lower()
        valid_names = {d["name"].lower(): d["name"] for d in DIRECTORIES}
        if name in valid_names:
            actual_name = valid_names[name]
            if actual_name not in state["directories_submitted"]:
                state["directories_submitted"].append(actual_name)
                save_state(state)
                print(f"  ✓ Marked '{actual_name}' as submitted")
            else:
                print(f"  Already marked: '{actual_name}'")
        else:
            print(f"  Unknown directory: '{args.mark_submitted}'")
            print(f"  Available: {', '.join(sorted(valid_names.keys()))}")
        return

    # --task: run single task
    if args.task:
        task_key = TASK_ALIASES.get(args.task, args.task)
        if task_key not in TASKS:
            print(f"  Unknown task: '{args.task}'")
            print(f"  Available: {', '.join(TASK_ALIASES.keys())}")
            sys.exit(1)

        wait_for_internet()
        label, func = TASKS[task_key]
        log(f"\n  Running: {label}")
        try:
            func(state, dry_run=args.dry_run)
            state["last_run"][task_key] = time.time()
            save_state(state)
        except Exception as e:
            log(f"  ERROR: {e}")
            traceback.print_exc()
        return

    # Main loop
    log(f"\n{'#'*60}")
    log(f"  SEO BOOSTER — {BOT_DOMAIN}")
    log(f"  8 tasks running on schedule. Ctrl+C to stop.")
    log(f"{'#'*60}\n")

    pass_num = state.get("pass_num", 0)

    while True:
        wait_for_internet()

        ran_any = False
        for task_key in TASKS:
            if is_task_due(state, task_key) or args.once:
                label, func = TASKS[task_key]
                try:
                    log(f"\n  ▶ Running: {label}")
                    func(state, dry_run=args.dry_run)
                    state["last_run"][task_key] = time.time()
                    save_state(state)
                    ran_any = True
                except KeyboardInterrupt:
                    log("\n  INTERRUPTED — saving state...")
                    save_state(state)
                    sys.exit(0)
                except Exception as e:
                    log(f"  ERROR in {label}: {e}")
                    traceback.print_exc()

                # Small delay between tasks
                time.sleep(random.uniform(3, 8))

        if args.once:
            pass_num += 1
            state["pass_num"] = pass_num
            save_state(state)
            log(f"\n  --once flag, pass #{pass_num} complete. Exiting.")
            break

        if ran_any:
            pass_num += 1
            state["pass_num"] = pass_num
            save_state(state)

        print_dashboard(state)

        # Sleep 60 seconds between checks
        try:
            time.sleep(60)
        except KeyboardInterrupt:
            log("\n  INTERRUPTED — saving state...")
            save_state(state)
            sys.exit(0)

        gc.collect()


if __name__ == "__main__":
    main()
