"""Fetch the real GitHub numbers used by the profile SVGs into tools/data.json.

Needs the GitHub CLI (`gh`) logged in, or GH_TOKEN set (as in the refresh workflow).
Run:  python tools/fetch_data.py [login]
"""
import json
import subprocess
import sys
from pathlib import Path

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "ahmedgalalxxx"
QUERY = """
query($login:String!){user(login:$login){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER,first:100,isFork:false){totalCount nodes{stargazerCount primaryLanguage{name}}}
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    contributionCalendar{totalContributions weeks{contributionDays{date contributionLevel contributionCount}}}
  }
}}"""

raw = subprocess.run(["gh", "api", "graphql", "-F", f"login={LOGIN}", "-f", f"query={QUERY}"],
                     check=True, capture_output=True, text=True).stdout
user = json.loads(raw)["data"]["user"]
repos = user["repositories"]
langs: dict[str, int] = {}
for node in repos["nodes"]:
    if node["primaryLanguage"]:
        name = node["primaryLanguage"]["name"]
        langs[name] = langs.get(name, 0) + 1
col = user["contributionsCollection"]
data = {
    "commits": col["totalCommitContributions"],
    "prs": col["totalPullRequestContributions"],
    "issues": col["totalIssueContributions"],
    "repos": repos["totalCount"],
    "stars": sum(n["stargazerCount"] for n in repos["nodes"]),
    "languages": sorted(langs.items(), key=lambda kv: -kv[1])[:6],
    "calendar": col["contributionCalendar"],
}
Path(__file__).with_name("data.json").write_text(json.dumps(data), encoding="utf-8")
print({k: v for k, v in data.items() if k != "calendar"}, "total", data["calendar"]["totalContributions"])
