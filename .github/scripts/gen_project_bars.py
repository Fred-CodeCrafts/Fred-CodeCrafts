import os
from datetime import datetime, timedelta, timezone
from html import escape

import requests

API_ROOT = "https://api.github.com"
USER = "Fred-CodeCrafts"
PROFILE_REPOSITORY = f"{USER}/{USER}".lower()
HEADERS = {
    "Authorization": f"Bearer {os.environ.get('METRICS_TOKEN', '')}",
    "Accept": "application/vnd.github+json",
}
COLORS = ["#58a6ff", "#3fb950", "#d2a8ff", "#ffa657"]


def get_json(url, params=None):
    response = requests.get(url, headers=HEADERS, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_repositories():
    if not os.environ.get("METRICS_TOKEN"):
        raise RuntimeError("METRICS_TOKEN is required to fetch profile repository data.")

    repos = []
    url = f"{API_ROOT}/user/repos"
    params = {
        "per_page": 100,
        "affiliation": "owner,collaborator,organization_member",
        "visibility": "all",
        "sort": "updated",
    }
    while url:
        response = requests.get(url, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()
        page = response.json()
        if not isinstance(page, list):
            raise RuntimeError("GitHub repository API returned an unexpected response.")
        repos.extend(page)
        url = response.links.get("next", {}).get("url")
        params = None

    return [
        repo
        for repo in repos
        if not repo.get("fork")
        and (
            not repo.get("private")
            or (repo.get("owner") or {}).get("login", "").lower() == USER.lower()
        )
        and (repo.get("full_name") or "").lower() != PROFILE_REPOSITORY
    ]


def fetch_project_activity(repos, since):
    projects = []
    for repo in repos:
        full_name = repo.get("full_name")
        if not full_name:
            raise RuntimeError("GitHub repository data is missing a full name.")

        url = f"{API_ROOT}/repos/{full_name}/commits"
        params = {"author": USER, "since": since, "per_page": 100}
        commit_count = 0
        latest_commit = None
        while url:
            response = requests.get(url, headers=HEADERS, params=params, timeout=30)
            if response.status_code == 409:
                error = response.json()
                if isinstance(error, dict) and error.get("message") == "Git Repository is empty.":
                    break
            response.raise_for_status()
            page = response.json()
            if not isinstance(page, list):
                raise RuntimeError(f"GitHub returned invalid commit data for {full_name}.")

            for commit in page:
                commit_data = commit.get("commit") if isinstance(commit, dict) else None
                committer = commit_data.get("committer") if isinstance(commit_data, dict) else None
                commit_date = committer.get("date") if isinstance(committer, dict) else None
                if not isinstance(commit_date, str):
                    raise RuntimeError(f"GitHub returned a commit without a date for {full_name}.")
                commit_count += 1
                if latest_commit is None or commit_date > latest_commit:
                    latest_commit = commit_date

            url = response.links.get("next", {}).get("url")
            params = None

        if commit_count:
            count_label = "commit" if commit_count == 1 else "commits"
            detail = f"{commit_count} {count_label}"
            if repo.get("private"):
                detail += " · Private"
            projects.append((repo.get("name") or full_name, commit_count, latest_commit, detail))

    projects.sort(key=lambda project: (project[1], project[2]), reverse=True)
    return [(name, count, detail) for name, count, _, detail in projects[:4]]


def fetch_language_totals(repos):
    totals = {}
    for repo in repos:
        if repo.get("private"):
            continue
        language_url = repo.get("languages_url")
        if not language_url:
            raise RuntimeError(f"Repository {repo.get('full_name', '(unknown)')} has no languages URL.")
        languages = get_json(language_url)
        if not isinstance(languages, dict):
            raise RuntimeError(f"GitHub returned invalid language data for {repo.get('full_name')}.")
        for language, byte_count in languages.items():
            if not isinstance(byte_count, int) or byte_count < 0:
                raise RuntimeError(f"GitHub returned an invalid size for language {language}.")
            totals[language] = totals.get(language, 0) + byte_count
    return totals


def make_chart(title, entries, empty_message):
    entries = [entry for entry in entries if entry[1] > 0]
    width = 500
    height = 46 + max(1, len(entries)) * 32
    rows = []
    total = sum(entry[1] for entry in entries)

    if not entries:
        rows.append(
            f'<text x="16" y="62" fill="#8b949e" font-family="sans-serif" font-size="11">'
            f"{escape(empty_message)}</text>"
        )
    else:
        for index, (name, value, detail) in enumerate(entries):
            percentage = value / total * 100
            bar_width = max(8, int(percentage / 100 * 468))
            y = 42 + index * 32
            color = COLORS[index % len(COLORS)]
            rows.append(
                f'<text x="16" y="{y}" fill="#c9d1d9" font-family="sans-serif" '
                f'font-size="11.5" font-weight="600">{escape(name)}</text>'
                f'<text x="484" y="{y}" fill="#8b949e" font-family="monospace" '
                f'font-size="10.5" text-anchor="end">{escape(detail)} · {percentage:.1f}%</text>'
                f'<rect x="16" y="{y + 5}" width="468" height="7" rx="3.5" fill="#21262d"/>'
                f'<rect x="16" y="{y + 5}" width="{bar_width}" height="7" rx="3.5" fill="{color}"/>'
            )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<rect x="0.5" y="0.5" width="499" height="{height - 1}" rx="8" '
        f'fill="#0d1117" stroke="#30363d"/>'
        f'<text x="16" y="24" fill="#58a6ff" font-family="sans-serif" '
        f'font-size="12.5" font-weight="bold">{escape(title)}</text>'
        f'{"".join(rows)}</svg>\n'
    )


def main():
    repos = fetch_repositories()
    since = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    projects = fetch_project_activity(repos, since)
    languages = sorted(
        (
            (language, byte_count, language)
            for language, byte_count in fetch_language_totals(repos).items()
        ),
        key=lambda language: language[1],
        reverse=True,
    )[:8]

    os.makedirs("assets", exist_ok=True)
    with open("assets/projects-chart.svg", "w", encoding="utf-8") as file:
        file.write(make_chart("Project Activity (Last 90 Days)", projects, "No recent commits found"))
    with open("assets/languages.svg", "w", encoding="utf-8") as file:
        file.write(make_chart("Most Used Languages (Public Repos)", languages, "No public language data found"))


if __name__ == "__main__":
    main()