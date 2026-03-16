import urllib.request
import urllib.parse
import sys

AI_CRAWLERS = [
    {"name": "GPTBot",          "company": "OpenAI (ChatGPT)"},
    {"name": "ClaudeBot",       "company": "Anthropic (Claude)"},
    {"name": "PerplexityBot",   "company": "Perplexity"},
    {"name": "GoogleExtended",  "company": "Google (AI Overviews / Gemini)"},
    {"name": "OAI-SearchBot",   "company": "OpenAI (Search)"},
    {"name": "cohere-ai",       "company": "Cohere"},
    {"name": "FacebookBot",     "company": "Meta AI"},
    {"name": "Applebot",        "company": "Apple"},
    {"name": "Bytespider",      "company": "TikTok / ByteDance"},
    {"name": "CCBot",           "company": "Common Crawl (training data)"},
]

def fetch_robots(domain):
    if not domain.startswith("http"):
        domain = "https://" + domain
    parsed = urllib.parse.urlparse(domain)
    base = f"{parsed.scheme}://{parsed.netloc}"
    url = base + "/robots.txt"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.read().decode("utf-8", errors="ignore"), url
    except Exception as e:
        return None, url

def parse_robots(content):
    blocked = []
    allowed = []
    not_mentioned = []

    lines = content.lower().splitlines()

    for crawler in AI_CRAWLERS:
        name_lower = crawler["name"].lower()
        is_blocked = False
        is_allowed = False
        current_agent = False

        for line in lines:
            line = line.strip()
            if line.startswith("user-agent:"):
                agent = line.replace("user-agent:", "").strip()
                current_agent = (agent == name_lower or agent == "*")
            if current_agent:
                if line.startswith("disallow:") and line.replace("disallow:", "").strip() in ["/", "*"]:
                    is_blocked = True
                if line.startswith("allow:") and line.replace("allow:", "").strip() in ["/", "*"]:
                    is_allowed = True

        if is_blocked:
            blocked.append(crawler)
        elif is_allowed or any(crawler["name"].lower() in l for l in lines):
            allowed.append(crawler)
        else:
            not_mentioned.append(crawler)

    return blocked, allowed, not_mentioned

def print_separator():
    print("─" * 60)

def run(domain):
    print()
    print_separator()
    print(f"  FOUND. — AI Crawler Checker")
    print(f"  Analyse de : {domain}")
    print_separator()

    content, url = fetch_robots(domain)

    if not content:
        print(f"\n  Impossible de récupérer {url}")
        print("  Vérifiez que le domaine est correct et accessible.")
        return

    print(f"\n  robots.txt trouvé : {url}\n")

    blocked, allowed, not_mentioned = parse_robots(content)

    if blocked:
        print(f"  BLOQUÉS ({len(blocked)}) — Ces IA ne peuvent pas lire votre site :")
        print()
        for c in blocked:
            print(f"    ✗  {c['name']:<20} {c['company']}")
        print()

    if allowed:
        print(f"  AUTORISÉS ({len(allowed)}) — Ces IA peuvent accéder à votre site :")
        print()
        for c in allowed:
            print(f"    ✓  {c['name']:<20} {c['company']}")
        print()

    if not_mentioned:
        print(f"  NON MENTIONNÉS ({len(not_mentioned)}) — Accès selon règle générale :")
        print()
        for c in not_mentioned:
            print(f"    ?  {c['name']:<20} {c['company']}")
        print()

    print_separator()
    total = len(AI_CRAWLERS)
    pct = round(len(blocked) / total * 100)
    print(f"\n  Score de visibilité IA : {total - len(blocked)}/{total} crawlers autorisés")
    print(f"  {pct}% des moteurs IA sont bloqués sur ce site.")
    print()

    if len(blocked) == 0:
        print("  Votre site est ouvert à tous les crawlers IA.")
    elif len(blocked) <= 3:
        print("  Quelques crawlers sont bloqués — corrections simples à faire.")
    else:
        print("  Attention : votre site est largement invisible pour les IA.")

    print()
    print("  Pour un audit GEO complet → getfound.co")
    print_separator()
    print()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        domain = input("  Entrez l'URL à analyser (ex: apple.com) : ").strip()
    else:
        domain = sys.argv[1]
    run(domain)
