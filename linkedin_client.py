"""
Adzuna job search client.
"""
from typing import Any, Dict, Optional

import requests


class AdzunaClient:
    """Client for Adzuna job search."""

    BASE_URL = "https://api.adzuna.com/v1/api/jobs"

    def __init__(self, app_id: str, app_key: str, country: str = "us"):
        """
        Initialize Adzuna API client.

        Args:
            app_id: Adzuna application id
            app_key: Adzuna application key
            country: Adzuna country code
        """
        if not app_id:
            raise ValueError("Adzuna app_id is required")
        if not app_key:
            raise ValueError("Adzuna app_key is required")

        self.app_id = app_id
        self.app_key = app_key
        self.country = country

    def search_jobs(
        self,
        keywords: Optional[str] = None,
        location: Optional[str] = None,
        what_exclude: Optional[str] = None,
        distance: int = 50,
        max_days_old: int = 7,
        category: str = "it-jobs",
        salary_include_unknown: bool = True,
        full_time: bool = True,
        results_per_page: int = 10,
        page: int = 1,
    ) -> Dict[str, Any]:
        """
        Search for jobs on Adzuna.

        Args:
            keywords: Search term for the job title/description
            location: Job location
            what_exclude: Terms to exclude from the search
            distance: Search radius in miles
            max_days_old: Maximum age of job postings in days
            category: Adzuna category slug
            salary_include_unknown: Include jobs with unknown salary
            full_time: Restrict results to full-time roles
            results_per_page: Number of results per page
            page: Result page to fetch

        Returns:
            Dictionary containing Adzuna metadata and parsed job results
        """
        params = {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "results_per_page": results_per_page,
            "distance": distance,
            "max_days_old": max_days_old,
            "category": category,
            "salary_include_unknown": 1 if salary_include_unknown else 0,
            "full_time": 1 if full_time else 0,
        }

        if keywords:
            params["what"] = keywords
        if what_exclude:
            params["what_exclude"] = what_exclude
        if location:
            params["where"] = location

        url = f"{self.BASE_URL}/{self.country}/search/{page}"

        try:
            response = requests.get(url, params=params, timeout=30, headers={"accept": "application/json"})
            response.raise_for_status()

            return self._parse_search_response(response.json())
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {str(e)}")
            raise Exception(f"Adzuna API request failed: {str(e)}")

    def _parse_search_response(self, data: Dict) -> Dict[str, Any]:
        """
        Parse the Adzuna API response.

        Args:
            data: Raw API response data

        Returns:
            Normalized search response
        """
        jobs = []

        for element in data.get("results", []):
            jobs.append(
                {
                    "id": element.get("id", ""),
                    "title": element.get("title", ""),
                    "company": element.get("company", {}).get("display_name", ""),
                    "location": element.get("location", {}).get("display_name", ""),
                    "description": element.get("description", ""),
                    "postedDate": element.get("created", ""),
                    "jobUrl": element.get("redirect_url", ""),
                    "adref": element.get("adref", ""),
                    "contractType": element.get("contract_type", ""),
                    "contractTime": element.get("contract_time", ""),
                    "category": element.get("category", {}).get("label", ""),
                    "salaryMin": element.get("salary_min"),
                    "salaryMax": element.get("salary_max"),
                    "salaryIsPredicted": element.get("salary_is_predicted"),
                    "latitude": element.get("latitude"),
                    "longitude": element.get("longitude"),
                }
            )

        return {
            "mean": data.get("mean"),
            "count": data.get("count", len(jobs)),
            "results": jobs,
        }


LinkedInClient = AdzunaClient
