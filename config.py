"""
Configuration management for the Adzuna job hunter Lambda function.
"""
import os

import boto3


class Config:
    """Configuration class for managing environment variables and settings."""

    def __init__(self):
        """Initialize configuration from environment variables and Parameter Store."""
        self.aws_region = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))

        self.adzuna_app_id = self._load_parameter(
            env_value_name="ADZUNA_APP_ID",
            parameter_name_env="ADZUNA_APP_ID_PARAMETER",
            default_parameter_name="/jobhunt/adzuna/app_id",
            with_decryption=False,
        )
        self.adzuna_app_key = self._load_parameter(
            env_value_name="ADZUNA_APP_KEY",
            parameter_name_env="ADZUNA_APP_KEY_PARAMETER",
            default_parameter_name="/jobhunt/adzuna/app_key",
            with_decryption=True,
        )

        self.adzuna_country = os.environ.get("ADZUNA_COUNTRY", "us")
        self.adzuna_api_version = os.environ.get("ADZUNA_API_VERSION", "1")
        self.adzuna_base_url = os.environ.get(
            "ADZUNA_BASE_URL",
            f"https://api.adzuna.com/v1/api/jobs/{self.adzuna_country}/search/{self.adzuna_api_version}",
        )

        self.default_keywords = os.environ.get("DEFAULT_KEYWORDS", "software")
        self.default_location = os.environ.get("DEFAULT_LOCATION", "New York")
        self.default_what_exclude = os.environ.get("DEFAULT_WHAT_EXCLUDE", "manager")
        self.default_distance = int(os.environ.get("DEFAULT_DISTANCE", "50"))
        self.default_max_days_old = int(os.environ.get("DEFAULT_MAX_DAYS_OLD", "7"))
        self.default_category = os.environ.get("DEFAULT_CATEGORY", "it-jobs")
        self.default_results_per_page = int(os.environ.get("DEFAULT_RESULTS_PER_PAGE", "10"))
        self.default_salary_include_unknown = os.environ.get("DEFAULT_SALARY_INCLUDE_UNKNOWN", "1") == "1"
        self.default_full_time = os.environ.get("DEFAULT_FULL_TIME", "1") == "1"

        self.save_results = os.environ.get("SAVE_RESULTS", "false").lower() == "true"
        self.results_bucket = os.environ.get("RESULTS_S3_BUCKET", "")

        self.max_requests_per_execution = int(os.environ.get("MAX_REQUESTS", "10"))

    def _load_parameter(
        self,
        env_value_name: str,
        parameter_name_env: str,
        default_parameter_name: str,
        with_decryption: bool,
    ) -> str:
        """Load a value directly from the environment or from SSM Parameter Store."""
        direct_value = os.environ.get(env_value_name)
        if direct_value:
            return direct_value

        parameter_name = os.environ.get(parameter_name_env, default_parameter_name)
        ssm_client = boto3.client("ssm", region_name=self.aws_region)
        response = ssm_client.get_parameter(Name=parameter_name, WithDecryption=with_decryption)
        return response["Parameter"]["Value"]

    def validate(self):
        """Validate required configuration values."""
        if not self.adzuna_app_id:
            raise ValueError("ADZUNA_APP_ID must be configured")
        if not self.adzuna_app_key:
            raise ValueError("ADZUNA_APP_KEY must be configured")

        return True
