# LinkedIn Job Hunter Lambda Function

AWS Lambda function that queries the LinkedIn API to search for new job postings.

## Features

- 🔍 Search LinkedIn jobs by keywords, location, and filters
- ⚡ Serverless architecture using AWS Lambda
- 🕐 Scheduled daily job searches (configurable)
- 🌐 REST API endpoint for on-demand searches
- 📊 Structured JSON responses

## Prerequisites

- Python 3.11+
- AWS Account with Lambda access
- RapidAPI account and API key
- AWS SAM CLI (for deployment)

## RapidAPI Setup

This function uses RapidAPI to access LinkedIn job search functionality:

1. **Sign up for RapidAPI**:
   - Go to [RapidAPI](https://rapidapi.com/)
   - Create a free account

2. **Subscribe to a LinkedIn Jobs API**:
   - Search for "LinkedIn Jobs" in the RapidAPI Hub
   - Popular options:
     - [LinkedIn Jobs Search](https://rapidapi.com/rockapis-rockapis-default/api/linkedin-jobs-search/)
     - [LinkedIn API](https://rapidapi.com/hasandurgun/api/linkedin-api8/)
     - [JobSearch by APIfy](https://rapidapi.com/apify/api/linkedin-jobs-scraper/)
   - Subscribe to a plan (many have free tiers)
   - Copy your RapidAPI key from the dashboard

3. **Update Configuration**:
   - Note the `X-RapidAPI-Host` value for your chosen API
   - Update `.env` or Lambda environment variables with your key and host

**Note**: RapidAPI provides much easier access than LinkedIn's official API, which requires partnership approval.

## Project Structure

```
jobHunt/
├── lambda_function.py      # Main Lambda handler
├── linkedin_client.py      # LinkedIn API client
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── template.yaml         # AWS SAM template
├── .env.example          # Environment variables example
├── README.md            # This file
└── tests/               # Test files
```

## Installation

### 1. Clone and Setup

```bash
cd /home/zmilhard/git/jobHunt
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
# Edit .env with your LinkedIn API credentials
```

### 3. Local Testing

```bash
# Install AWS SAM CLI
pip install aws-sam-cli

# Test locally
sam local invoke LinkedInJobHunterFunction -e events/test_event.json
```

## Deployment

### Using AWS SAM

```bash
# Build the application
sam build

# Deploy to AWS
sam deploy --guided
```

Follow the prompts to configure:
- Stack name
- AWS Region
- LinkedIn Access Token (will be stored securely)

### Manual Deployment

```bash
# Create deployment package
pip install -r requirements.txt -t package/
cp *.py package/
cd package && zip -r ../deployment-package.zip . && cd ..

# Upload to AWS Lambda via AWS Console or CLI
aws lambda create-function \
  --function-name linkedin-job-hunter \
  --runtime python3.11 \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://deployment-package.zip \
  --environment Variables="{RAPIDAPI_KEY=your_key,RAPIDAPI_HOST=linkedin-api8.p.rapidapi.com}"
```

## Usage

### API Event Format

```json
{
  "keywords": "Python Developer",
  "location": "San Francisco, CA",
  "datePosted": "past24Hours",
  "experienceLevel": "mid-senior",
  "jobType": "full-time",
  "limit": 25
}
```

### Parameters

- **keywords** (string): Job search keywords (default: from config)
- **location** (string): Job location (default: from config)
- **datePosted** (string): past24Hours, pastWeek, pastMonth (default: past24Hours)
- **experienceLevel** (string): entry, associate, mid-senior, director, executive
- **jobType** (string): full-time, part-time, contract, temporary, volunteer, internship
- **limit** (integer): Maximum results to return (default: 25, max: 100)

### Response Format

```json
{
  "timestamp": "2026-07-20T12:00:00",
  "query": {
    "keywords": "Python Developer",
    "location": "San Francisco, CA",
    "datePosted": "past24Hours"
  },
  "jobCount": 15,
  "jobs": [
    {
      "id": "123456789",
      "title": "Senior Python Developer",
      "company": "Tech Corp",
      "location": "San Francisco, CA",
      "description": "...",
      "postedDate": "2026-07-20",
      "jobUrl": "https://www.linkedin.com/jobs/view/123456789",
      "employmentType": "Full-time",
      "seniorityLevel": "Mid-Senior level"
    }
  ]
}
```

## Testing

```bash
# Run unit tests
python -m pytest tests/

# Test with sample event
python -c "from lambda_function import lambda_handler; print(lambda_handler({'keywords': 'Python'}, None))"
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| RAPIDAPI_KEY | Yes | Your RapidAPI key |
| RAPIDAPI_HOST | Yes | RapidAPI host (e.g., linkedin-api8.p.rapidapi.com) |
| DEFAULT_KEYWORDS | No | Default search keywords |
| DEFAULT_LOCATION | No | Default job location |
| SAVE_RESULTS | No | Save results to S3 (true/false) |
| RESULTS_S3_BUCKET | No | S3 bucket for results |
| MAX_REQUESTS | No | Max API requests per execution |

## Scheduled Execution

The SAM template includes a CloudWatch Events rule that triggers the Lambda daily. To modify the schedule:

```yaml
Schedule: rate(1 day)  # Options: rate(1 hour), cron(0 12 * * ? *)
```

## Cost Considerations

- **Lambda**: Free tier includes 1M requests/month and 400,000 GB-seconds compute
- **API Gateway**: Free tier includes 1M API calls/month
- **CloudWatch Logs**: First 5GB free, then $0.50/GB

## Troubleshooting

### "RAPIDAPI_KEY environment variable is required"
- Ensure the environment variable is set in your Lambda configuration
- Verify you've copied the key correctly from RapidAPI dashboard

### API Request Failed
- Verify your RapidAPI key is valid and active
- Check your RapidAPI subscription status and rate limits
- Ensure the RAPIDAPI_HOST matches your chosen API provider
- Some APIs require warming up - try the request again

### Import Errors
- Make sure all dependencies are included in the deployment package
- Use `pip install -r requirements.txt -t .` to install in the function directory

## Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guidelines
- All tests pass
- Documentation is updated

## License

MIT License - See LICENSE file for details

## Disclaimer

This project is not affiliated with LinkedIn or RapidAPI. Ensure you comply with:
- RapidAPI's Terms of Service
- Your chosen API provider's usage policies
- LinkedIn's Terms of Service (data usage restrictions)
