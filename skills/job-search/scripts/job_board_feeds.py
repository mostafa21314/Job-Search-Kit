"""List open jobs from employers' public job boards.

    python job_board_feeds.py --output results.json

Reads which employers to check from boards.json (next to this file) and what
to look for from shared/search_config.json. It only reads public listings: it
never applies, signs in or sends anything. It filters by title, level and
place only, so every result still needs the checks in SKILL.md.

Python standard library only.
"""

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[2]
FEEDS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true",
    "lever": "https://api.lever.co/v0/postings/{board}?mode=json",
    "smartrecruiters": "https://api.smartrecruiters.com/v1/companies/{board}/postings?limit=100&offset=0",
    "workable": "https://apply.workable.com/api/v1/widget/accounts/{board}?details=true",
}


def word_pattern(words):
    """Match any of the words as whole words, or None if the list is empty."""
    words = [word.strip() for word in words or [] if word.strip()]
    if not words:
        return None
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(word) for word in words) + r")(?!\w)", re.I)


class Filter:
    def __init__(self, config):
        self.title = word_pattern(config.get("title_words"))
        self.exclude = word_pattern(config.get("exclude_title_words"))
        self.level = word_pattern(config.get("level_words"))
        self.experience = word_pattern(config.get("experience_phrases"))
        self.place = word_pattern(config.get("locations"))
        self.remote = config.get("include_remote", True)
        self.keywords = config.get("level_words") or [""]

    def title_fits(self, title):
        return (not self.title or bool(self.title.search(title))) and not (self.exclude and self.exclude.search(title))

    def place_fits(self, location):
        if not self.place or not location or self.place.search(location):
            return True
        return self.remote and bool(re.search(r"\bremote\b", location, re.I))

    def level_fits(self, title, body):
        if not self.level and not self.experience:
            return True
        return bool((self.level and self.level.search(title)) or (self.experience and self.experience.search(body)))


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "Personal job search/1.0", "Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def plain(html):
    spaced = re.sub(r"<(?:br\b[^>]*|/(?:p|li|h[1-6]|div|tr))\s*>", "\n", unescape(html or ""), flags=re.I)
    return re.sub(r"[ \t]+", " ", unescape(re.sub(r"<[^>]+>", " ", spaced))).strip()


def smart_search(endpoint, entries, keywords):
    """SmartRecruiters returns 100 at a time, so search the big boards by level word."""
    base, found = endpoint.split("?", 1)[0], {job["id"]: job for job in entries}
    for keyword in keywords:
        for offset in range(0, 300, 100):
            page = fetch_json(f"{base}?{urlencode({'q': keyword, 'limit': 100, 'offset': offset})}")
            hits = page.get("content", [])
            found.update({job["id"]: job for job in hits})
            if len(hits) < 100:
                break
    return list(found.values())


def normalize(provider, job):
    """Return title, location, link, date posted, description, pay."""
    if provider == "greenhouse":
        return (job["title"], (job.get("location") or {}).get("name", ""), job.get("absolute_url"),
                job.get("first_published"), plain(job.get("content")), None)
    if provider == "ashby":
        if job.get("isListed") is False:
            return None
        places = [job.get("location"), *(p.get("location") for p in job.get("secondaryLocations") or []), job.get("workplaceType")]
        return (job["title"], ", ".join(filter(None, places)), job.get("jobUrl"), job.get("publishedAt"),
                job.get("descriptionPlain") or plain(job.get("descriptionHtml")),
                (job.get("compensation") or {}).get("compensationTierSummary"))
    if provider == "lever":
        categories = job.get("categories") or {}
        places = categories.get("allLocations") or [categories.get("location") or ""]
        body = "\n".join([job.get("descriptionPlain") or plain(job.get("description")),
                          *(plain(block.get("content")) for block in job.get("lists", [])),
                          job.get("additionalPlain") or ""])
        return job["text"], ", ".join([*places, job.get("workplaceType") or ""]).strip(", "), job.get("hostedUrl"), None, body, None
    if provider == "workable":
        places = [job.get("city"), job.get("country"), "Remote" if job.get("telecommuting") else None]
        body = "\n".join(plain(job.get(key)) for key in ("description", "requirements", "benefits"))
        return (job["title"], ", ".join(filter(None, places)), job.get("url") or job.get("shortlink"),
                job.get("published_on") or job.get("published"), body, None)
    place = job.get("location") or {}
    places = [place.get("city"), place.get("country"), "Remote" if place.get("remote") else None]
    link = f"https://jobs.smartrecruiters.com/{(job.get('company') or {}).get('identifier')}/{job['id']}"
    return job["name"], ", ".join(filter(None, places)), link, job.get("releasedDate"), "", None


def scan(spec, wanted):
    provider, board, company = spec
    endpoint = FEEDS[provider].format(board=board)
    stats, jobs = {"provider": provider, "board": board, "company": company}, []
    try:
        result = fetch_json(endpoint)
        entries = result if isinstance(result, list) else result.get("jobs", result.get("content", []))
        if provider == "smartrecruiters" and result.get("totalFound", 0) > len(entries):
            entries = smart_search(endpoint, entries, wanted.keywords)
        stats.update(status="checked", postings=len(entries))
        for job in entries:
            values = normalize(provider, job)
            if not values:
                continue
            title, location, link, posted, body, pay = values
            if not link or not wanted.title_fits(title) or not wanted.place_fits(location):
                continue
            if provider == "smartrecruiters":
                sections = fetch_json(job["ref"]).get("jobAd", {}).get("sections", {})
                body = "\n".join(plain(part.get("text", "")) for part in sections.values())
            if wanted.level_fits(title, body):
                jobs.append({"company": company, "title": title, "location": location, "url": link, "posted": posted,
                             "pay": pay, "provider": provider, "description": body})
    except HTTPError as exc:
        stats["status"] = f"HTTP {exc.code}"
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        stats["status"] = f"{type(exc).__name__}: {exc}"
    stats["matches"] = len(jobs)
    return stats, jobs


def read_json(path, fix):
    if not path.exists():
        sys.exit(f"Can't find {path}. {fix}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"{path.name} isn't valid JSON: line {exc.lineno}, {exc.msg}")


def main():
    parser = argparse.ArgumentParser(description="List open jobs from employers' public job boards.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--config", type=Path, default=KIT / "shared" / "search_config.json")
    parser.add_argument("--boards", type=Path, default=HERE / "boards.json")
    parser.add_argument("--provider", choices=FEEDS, action="append", help="check only this job board type (repeatable)")
    args = parser.parse_args()

    config = read_json(args.config, "Run the setup first (START_HERE.md, step 1).")
    if "[[" in json.dumps(config):
        sys.exit("search_config.json still has setup questions in it. Finish the setup first.")
    boards, wanted = read_json(args.boards, "Restore boards.json from the original kit."), Filter(config)
    specs = [(provider, board, company) for provider, group in boards.items()
             if provider in (args.provider or FEEDS) for board, company in group.items()]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda spec: scan(spec, wanted), specs))

    unique = {}
    for _, jobs in results:
        for job in jobs:
            unique.setdefault(job["url"], job)
    coverage = [stats for stats, _ in results]
    args.output.write_text(json.dumps({"coverage": coverage, "jobs": list(unique.values())}, ensure_ascii=False, indent=2),
                           encoding="utf-8")
    checked = sum(item["status"] == "checked" for item in coverage)
    print(f"Checked {checked} of {len(coverage)} boards. {len(unique)} possible matches saved to {args.output}")
    for item in coverage:
        if item["status"] != "checked":
            print(f"  not checked: {item['company']} ({item['provider']}): {item['status']}")


if __name__ == "__main__":
    main()
