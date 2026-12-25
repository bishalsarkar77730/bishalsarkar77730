"""Reads the chart's numbers from GitHub."""
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timezone


def query(q, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-sketch"},
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        body = json.load(res)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


def fetch(name):
    user = query(
        """query($u:String!){user(login:$u){createdAt
        repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
        contributionsCollection{contributionYears contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
        u=name,
    )
    total = 0
    for year in user["contributionsCollection"]["contributionYears"]:
        part = query(
            """query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){
            contributionsCollection(from:$a,to:$b){contributionCalendar{totalContributions}}}}""",
            u=name, a=f"{year}-01-01T00:00:00Z", b=f"{year}-12-31T23:59:59Z",
        )
        total += part["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    months = Counter()
    for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for day in week["contributionDays"]:
            months[day["date"][:7]] += day["contributionCount"]
    now, joined = datetime.now(timezone.utc), datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    return {
        "repos": user["repositories"]["totalCount"],
        "contributions": total,
        "years": now.year - joined.year - ((now.month, now.day) < (joined.month, joined.day)),
        "months": [[m, months[m]] for m in sorted(months)[-12:]],
    }
