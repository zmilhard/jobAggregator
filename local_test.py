"""
Local testing script for the Adzuna Job Hunter Lambda function.
This allows you to test the function locally without deploying to AWS.
"""
import json
import os
from lambda_function import lambda_handler


def load_test_event(event_file='events/test_event.json'):
    """Load test event from file."""
    with open(event_file, 'r') as f:
        return json.load(f)


def main():
    """Run the Lambda function locally."""
    # Set environment variables for testing
    os.environ['ADZUNA_APP_ID'] = 'your_adzuna_app_id_here'
    os.environ['ADZUNA_APP_KEY'] = 'your_adzuna_app_key_here'
    os.environ['DEFAULT_KEYWORDS'] = 'software'
    os.environ['DEFAULT_LOCATION'] = 'New York'
    os.environ['DEFAULT_WHAT_EXCLUDE'] = 'manager'
    
    print("Loading test event...")
    event = load_test_event()
    
    print(f"Testing with event: {json.dumps(event, indent=2)}")
    print("\nInvoking Lambda function...\n")
    
    # Create mock context
    class Context:
        function_name = 'linkedin-job-hunter'
        function_version = '1'
        invoked_function_arn = 'arn:aws:lambda:us-east-1:123456789:function:linkedin-job-hunter'
        memory_limit_in_mb = 256
        aws_request_id = 'test-request-id'
        log_group_name = '/aws/lambda/linkedin-job-hunter'
        log_stream_name = 'test-stream'
        
        @staticmethod
        def get_remaining_time_in_millis():
            return 30000
    
    context = Context()
    
    # Invoke the function
    try:
        response = lambda_handler(event, context)
        
        print("Response:")
        print(f"Status Code: {response['statusCode']}")
        print(f"Body:\n{json.dumps(json.loads(response['body']), indent=2)}")
        
    except Exception as e:
        print(f"Error invoking function: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
