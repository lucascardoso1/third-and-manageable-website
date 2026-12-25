#!/usr/bin/env python3
"""Check public support links and AI disclosures without sending mail.

Run python3 verify-pages.py for the published GitHub Pages site, or pass the path to
the generated out folder to check the static HTML from a production build.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
from urllib.parse import parse_qs, unquote, urlsplit

SITE = "https://lucascardoso1.github.io/third-and-manageable-website"
MAIL = "support@thirdmanageable.com"
SUBJECTS = {
    "support": ["General Support Request", "Account Help", "Safety Report"],
    "account-deletion": ["Account Deletion Request"],
    "privacy": [""],
    "terms": [""],
}

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.words = [], []
        self.ignore = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"style", "script", "template", "head"}:
            self.ignore += 1
        if not self.ignore and tag == "a":
            self.hrefs.append(dict(attrs).get("href") or "")

    def handle_endtag(self, tag):
        if tag in {"style", "script", "template", "head"}:
            self.ignore -= 1

    def handle_data(self, data):
        if not self.ignore:
            self.words.append(data)

def load_page(route):
    if len(sys.argv) == 2:
        return (Path(sys.argv[1]) / route / "index.html").read_text(encoding="utf-8")
    return subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--max-time", "20", "--retry", "1",
        "--header", "Cache-Control: no-cache", SITE + "/" + route + "/",
    ]).decode("utf-8")

def check(route):
    parser = Page()
    parser.feed(load_page(route))
    parser.close()
    visible = " ".join("".join(parser.words).split())
    errors, subjects, recipients = [], [], []
    for href in parser.hrefs:
        url = urlsplit(href)
        if url.scheme != "mailto":
            continue
        recipient = unquote(url.path)
        recipients.append(recipient)
        params = parse_qs(url.query, keep_blank_values=True)
        subjects.extend(params.get("subject", [""]))
        if recipient != MAIL or url.netloc or set(params) - {"subject", "body"}:
            errors.append("incorrect recipient or mail parameters")
        if route == "account-deletion" and "Account email:" not in params.get("body", [""])[0]:
            errors.append("missing account email prompt")
    if len(recipients) != len(SUBJECTS[route]) or Counter(subjects) != Counter(SUBJECTS[route]):
        errors.append("unexpected mail links or subjects")
    if "thirdandmanageable.com" in visible.lower():
        errors.append("outdated contact text")
    if route == "privacy":
        for phrase in ("OpenAI", "OpenCode", "Clipboard settings", "30 days", "health details"):
            if phrase not in visible:
                errors.append("missing " + phrase)
        if "https://platform.openai.com/docs/guides/your-data" not in parser.hrefs:
            errors.append("missing OpenAI data policy link")
    print("FAIL" if errors else "PASS", "/" + route, len(recipients), "mail links",
          ", ".join(sorted(set(recipients))), " | ".join(dict.fromkeys(errors)))
    return bool(errors)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("usage: python3 verify-pages.py [path/to/out]")
    failed = False
    for name in SUBJECTS:
        try:
            failed |= check(name)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print("FAIL", "/" + name, exc)
            failed = True
    sys.exit(int(failed))
