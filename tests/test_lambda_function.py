"""
Unit tests for Adzuna Job Hunter Lambda function.
"""
import json
from unittest.mock import Mock, patch

import pytest

from config import Config
from lambda_function import lambda_handler
from linkedin_client import AdzunaClient


class TestLambdaHandler:
    """Test cases for the Lambda handler function."""
    
    @patch('lambda_function.Config')
    @patch('lambda_function.AdzunaClient')
    def test_lambda_handler_success(self, mock_adzuna_client, mock_config):
        """Test successful job search."""
        # Setup mocks
        mock_config_instance = Mock()
        mock_config_instance.adzuna_app_id = 'test_app_id'
        mock_config_instance.adzuna_app_key = 'test_app_key'
        mock_config_instance.adzuna_country = 'us'
        mock_config_instance.default_keywords = 'software'
        mock_config_instance.default_location = 'New York'
        mock_config_instance.default_what_exclude = 'manager'
        mock_config_instance.default_distance = 50
        mock_config_instance.default_max_days_old = 7
        mock_config_instance.default_category = 'it-jobs'
        mock_config_instance.default_results_per_page = 10
        mock_config_instance.default_salary_include_unknown = True
        mock_config_instance.default_full_time = True
        mock_config.return_value = mock_config_instance
        
        mock_client_instance = Mock()
        mock_client_instance.search_jobs.return_value = [
            {
                'id': '123',
                'title': 'Software Engineer',
                'company': 'Test Corp',
                'location': 'San Francisco, CA'
            }
        ]
        mock_adzuna_client.return_value = mock_client_instance
        
        # Create test event
        event = {
            'what': 'Python Developer',
            'where': 'San Francisco',
            'resultsPerPage': 10
        }
        context = {}
        
        # Execute
        response = lambda_handler(event, context)
        
        # Assert
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert body['jobCount'] == 1
        assert body['count'] == 1
        assert len(body['jobs']) == 1
        assert body['jobs'][0]['title'] == 'Software Engineer'
    
    @patch('lambda_function.Config')
    @patch('lambda_function.AdzunaClient')
    def test_lambda_handler_api_error(self, mock_adzuna_client, mock_config):
        """Test handling of API errors."""
        # Setup mocks
        mock_config_instance = Mock()
        mock_config_instance.adzuna_app_id = 'test_app_id'
        mock_config_instance.adzuna_app_key = 'test_app_key'
        mock_config_instance.adzuna_country = 'us'
        mock_config_instance.default_keywords = 'software'
        mock_config_instance.default_location = 'New York'
        mock_config_instance.default_what_exclude = 'manager'
        mock_config_instance.default_distance = 50
        mock_config_instance.default_max_days_old = 7
        mock_config_instance.default_category = 'it-jobs'
        mock_config_instance.default_results_per_page = 10
        mock_config_instance.default_salary_include_unknown = True
        mock_config_instance.default_full_time = True
        mock_config.return_value = mock_config_instance
        
        mock_client_instance = Mock()
        mock_client_instance.search_jobs.side_effect = Exception('API Error')
        mock_adzuna_client.return_value = mock_client_instance
        
        # Create test event
        event = {'what': 'Python'}
        context = {}
        
        # Execute
        response = lambda_handler(event, context)
        
        # Assert
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert 'error' in body


class TestAdzunaClient:
    """Test cases for Adzuna API client."""
    
    def test_client_initialization(self):
        """Test client initialization with API key."""
        client = AdzunaClient(app_id='test_app_id', app_key='test_app_key')
        assert client.app_id == 'test_app_id'
        assert client.app_key == 'test_app_key'
        assert client.country == 'us'
    
    def test_client_missing_key(self):
        """Test client initialization fails without API key."""
        with pytest.raises(ValueError):
            AdzunaClient(app_id='', app_key='test_key')

        with pytest.raises(ValueError):
            AdzunaClient(app_id='test_app_id', app_key='')
    
    @patch('linkedin_client.requests.get')
    def test_search_jobs_success(self, mock_get):
        """Test successful job search."""
        # Setup mock response
        mock_response = Mock()
        mock_response.json.return_value = {
            'mean': 150011.12,
            'count': 358,
            'results': [
                {
                    'title': 'Python Developer',
                    'company': {'display_name': 'Test Corp'},
                    'location': {'display_name': 'San Francisco, CA'},
                    'id': '123',
                    'redirect_url': 'https://example.com/job/123',
                    'adref': 'ref',
                    'salary_min': 100000,
                    'salary_max': 150000,
                    'salary_is_predicted': '1',
                    'contract_time': 'full_time',
                    'category': {'label': 'IT Jobs'},
                    'created': '2026-07-24T19:03:50Z',
                    'latitude': 40.7553,
                    'longitude': -73.8268,
                }
            ]
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = AdzunaClient(app_id='test_app_id', app_key='test_app_key')
        jobs = client.search_jobs(keywords='Python', location='SF')
        
        # Assert
        assert jobs['mean'] == 150011.12
        assert jobs['count'] == 358
        assert len(jobs['results']) == 1
        assert jobs['results'][0]['title'] == 'Python Developer'
        assert jobs['results'][0]['company'] == 'Test Corp'
        assert jobs['results'][0]['jobUrl'] == 'https://example.com/job/123'
        assert jobs['results'][0]['salaryIsPredicted'] == '1'
        assert jobs['results'][0]['salaryMin'] == 100000

        called_url = mock_get.call_args.args[0]
        called_params = mock_get.call_args.kwargs['params']
        assert called_url == 'https://api.adzuna.com/v1/api/jobs/us/search/1'
        assert called_params['app_id'] == 'test_app_id'
        assert called_params['app_key'] == 'test_app_key'
        assert called_params['what'] == 'Python'
        assert called_params['where'] == 'SF'


class TestConfig:
    """Test cases for configuration management."""
    
    @patch.dict('os.environ', {
        'ADZUNA_APP_ID': 'test_app_id',
        'ADZUNA_APP_KEY': 'test_app_key',
    }, clear=True)
    def test_config_with_direct_env_values(self):
        """Test configuration loads successfully from environment variables."""
        config = Config()
        assert config.adzuna_app_id == 'test_app_id'
        assert config.adzuna_app_key == 'test_app_key'
    
    @patch('config.boto3.client')
    @patch.dict('os.environ', {}, clear=True)
    def test_config_loads_from_parameter_store(self, mock_boto_client):
        """Test configuration loads credentials from Parameter Store when env vars are absent."""
        mock_ssm = Mock()
        mock_ssm.get_parameter.side_effect = [
            {'Parameter': {'Value': 'ssm_app_id'}},
            {'Parameter': {'Value': 'ssm_app_key'}},
        ]
        mock_boto_client.return_value = mock_ssm

        config = Config()

        assert config.adzuna_app_id == 'ssm_app_id'
        assert config.adzuna_app_key == 'ssm_app_key'
        assert mock_ssm.get_parameter.call_count == 2
