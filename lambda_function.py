"""
AWS Lambda function to query the Adzuna API for new jobs.
"""
import json
from datetime import datetime

from config import Config
from linkedin_client import AdzunaClient


_CONFIG = None
_CONFIG_SOURCE = None
_ADZUNA_CLIENT = None
_ADZUNA_CLIENT_SOURCE = None


def _get_config():
    """Load and cache configuration for the Lambda execution environment."""
    global _CONFIG
    global _CONFIG_SOURCE

    if _CONFIG is None or _CONFIG_SOURCE is not Config:
        _CONFIG = Config()
        _CONFIG_SOURCE = Config

    return _CONFIG


# Must move this inside the handler if we want multi tenant support && take the parameter name from the event instead of the environment variable
def _get_adzuna_client():
    """Create and cache the Adzuna client for warm Lambda invocations."""
    global _ADZUNA_CLIENT
    global _ADZUNA_CLIENT_SOURCE

    if _ADZUNA_CLIENT is None or _ADZUNA_CLIENT_SOURCE is not AdzunaClient:
        config = _get_config()
        _ADZUNA_CLIENT = AdzunaClient(
            app_id=config.adzuna_app_id,
            app_key=config.adzuna_app_key,
            country=config.adzuna_country,
        )
        _ADZUNA_CLIENT_SOURCE = AdzunaClient

    return _ADZUNA_CLIENT


def lambda_handler(event, context):
    """
    Main Lambda handler function.
    
    Args:
        event: Lambda event object containing query parameters
        context: Lambda context object
        
    Returns:
        dict: Response with statusCode and body containing job results
    """
    try:
        # Initialize configuration
        config = _get_config()
        
        # Extract parameters from event
        keywords = event.get("what", event.get("keywords", config.default_keywords))
        location = event.get("where", event.get("location", config.default_location))
        what_exclude = event.get("whatExclude", event.get("what_exclude", config.default_what_exclude))
        distance = int(event.get("distance", config.default_distance))
        max_days_old = int(event.get("maxDaysOld", config.default_max_days_old))
        category = event.get("category", config.default_category)
        results_per_page = int(event.get("resultsPerPage", config.default_results_per_page))
        salary_include_unknown = bool(int(event.get("salaryIncludeUnknown", 1 if config.default_salary_include_unknown else 0)))
        full_time = bool(int(event.get("fullTime", 1 if config.default_full_time else 0)))
        page = int(event.get("page", 1))

        # Reuse the cached Adzuna client across warm invocations
        adzuna_client = _get_adzuna_client()

        # Query for jobs
        print(f"Searching for jobs: keywords={keywords}, location={location}")
        search_response = adzuna_client.search_jobs(
            keywords=keywords,
            location=location,
            what_exclude=what_exclude,
            distance=distance,
            max_days_old=max_days_old,
            category=category,
            salary_include_unknown=salary_include_unknown,
            full_time=full_time,
            results_per_page=results_per_page,
            page=page,
        )
        if isinstance(search_response, list):
            search_response = {"results": search_response}

        jobs = search_response.get("results", [])
        
        # Format response
        response_body = {
            'timestamp': datetime.utcnow().isoformat(),
            'mean': search_response.get('mean'),
            'count': search_response.get('count', len(jobs)),
            'query': {
                'what': keywords,
                'where': location,
                'whatExclude': what_exclude,
                'distance': distance,
                'maxDaysOld': max_days_old,
                'category': category,
                'resultsPerPage': results_per_page,
                'salaryIncludeUnknown': salary_include_unknown,
                'fullTime': full_time,
                'page': page,
            },
            'jobCount': len(jobs),
            'jobs': jobs
        }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json'
            },
            'body': json.dumps(response_body)
        }
        
    except ValueError as ve:
        print(f"Validation error: {str(ve)}")
        return {
            'statusCode': 400,
            'body': json.dumps({
                'error': 'Bad Request',
                'message': str(ve)
            })
        }
        
    except Exception as e:
        print(f"Error querying Adzuna API: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Internal Server Error',
                'message': 'Failed to query Adzuna API'
            })
        }
