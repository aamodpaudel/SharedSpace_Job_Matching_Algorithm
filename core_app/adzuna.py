"""
Adzuna Job API service.
Docs: https://developer.adzuna.com/docs/search
"""
import requests
from django.conf import settings


ADZUNA_BASE = "https://api.adzuna.com/v1/api/jobs"


def _auth_params():
    return {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "content-type": "application/json",
    }


def fetch_jobs(keywords="software engineer", country=None, results=10, page=1):
    """
    Fetch jobs from Adzuna and return a list of normalised dicts.
    Each dict has: title, company, location, salary, url, description, score
    """
    country = country or settings.ADZUNA_COUNTRY
    url = f"{ADZUNA_BASE}/{country}/search/{page}"

    params = {
        **_auth_params(),
        "results_per_page": results,
        "what": keywords,
        "sort_by": "date",
    }

    try:
        resp = requests.get(url, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        print(f"[Adzuna] Error fetching jobs: {exc}")
        return []

    jobs = []
    for item in data.get("results", []):
        salary_min = item.get("salary_min")
        salary_max = item.get("salary_max")
        if salary_min and salary_max:
            salary = f"${int(salary_min):,} – ${int(salary_max):,}"
        elif salary_min:
            salary = f"${int(salary_min):,}+"
        else:
            salary = "Salary not listed"

        location = item.get("location", {})
        loc_parts = location.get("display_name", "") if isinstance(location, dict) else str(location)

        company = item.get("company", {})
        company_name = company.get("display_name", "Unknown") if isinstance(company, dict) else str(company)

        jobs.append({
            "title": item.get("title", "Role"),
            "company": company_name,
            "location": loc_parts,
            "salary": salary,
            "url": item.get("redirect_url", "#"),
            "description": item.get("description", "")[:200],
            "score": None,  # Will be filled by matching algorithm later
            "tags": _extract_tags(item),
            "posted": item.get("created", ""),
            "new": True,
        })

    return jobs


def _extract_tags(item):
    tags = []
    category = item.get("category", {})
    if isinstance(category, dict) and category.get("label"):
        tags.append(category["label"])

    contract = item.get("contract_type")
    if contract:
        tags.append(contract.replace("_", " ").title())

    contract_time = item.get("contract_time")
    if contract_time:
        tags.append(contract_time.replace("_", " ").title())

    salary_min = item.get("salary_min")
    if salary_min:
        tags.append(f"${int(salary_min):,}+")

    return tags[:3]  # Max 3 tags


def fetch_jobs_for_keywords(keyword_list, results_per_keyword=5):
    """
    Fetch jobs for multiple keywords and deduplicate by title.
    Used once resume is parsed and skills are extracted.
    """
    seen_titles = set()
    all_jobs = []

    for kw in keyword_list[:3]:  # Limit API calls
        jobs = fetch_jobs(keywords=kw, results=results_per_keyword)
        for job in jobs:
            key = job["title"].lower()[:40]
            if key not in seen_titles:
                seen_titles.add(key)
                all_jobs.append(job)

    return all_jobs
