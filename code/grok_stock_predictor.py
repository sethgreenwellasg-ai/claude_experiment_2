#!/usr/bin/env python3
"""
Grok Stock Predictor
Uses Grok API's x_search to analyze Twitter/X sentiment and predict stock movement
"""

import requests
import json
from datetime import datetime, timedelta
import os

# ============================================================================
# CONFIGURATION - Edit these variables
# ============================================================================
STOCK_TICKERS = ["AAPL", "TSLA", "NVDA"]  # List of stock tickers to analyze
TARGET_DATE = "2025-01-30"  # Day N (format: YYYY-MM-DD)
LOOKBACK_DAYS = 5           # M days to look back for sentiment
SELECTED_PROMPT = "earnings"  # Which prompt to use from prompts.json

# Load API key from api_keys.txt (not committed to git)
def load_api_key():
    """Load Grok API key from api_keys.txt"""
    try:
        with open("api_keys.txt", "r") as f:
            for line in f:
                if line.startswith("API Key:"):
                    return line.split(":", 1)[1].strip()
    except FileNotFoundError:
        raise FileNotFoundError("api_keys.txt not found. Please create it with your Grok API key.")
    raise ValueError("API key not found in api_keys.txt")

GROK_API_KEY = load_api_key()

# Company name mapping (ticker -> full company name)
COMPANY_NAMES = {
    "AAPL": "Apple Inc.",
    "TSLA": "Tesla Inc.",
    "NVDA": "NVIDIA Corporation",
    "MSFT": "Microsoft Corporation",
    "GOOGL": "Alphabet Inc.",
    "AMZN": "Amazon.com Inc.",
    "META": "Meta Platforms Inc."
}

# ============================================================================
# SCRIPT LOGIC
# ============================================================================

def calculate_date_range(target_date_str, lookback_days):
    """Calculate the date range for sentiment analysis"""
    target_date = datetime.strptime(target_date_str, "%Y-%m-%d")
    start_date = target_date - timedelta(days=lookback_days)
    return start_date, target_date

def load_prompt_config():
    """Load the prompts configuration from prompts.json"""
    prompts_json_path = os.path.join("prompts", "prompts.json")
    with open(prompts_json_path, 'r') as f:
        return json.load(f)

def load_prompt_template(prompt_id):
    """Load a specific prompt template from file"""
    config = load_prompt_config()

    if prompt_id not in config:
        raise ValueError(f"Prompt '{prompt_id}' not found in prompts.json. Available: {list(config.keys())}")

    prompt_file = config[prompt_id]["file"]
    prompt_path = os.path.join("prompts", prompt_file)

    with open(prompt_path, 'r') as f:
        return f.read()

def build_prompt(ticker, target_date):
    """Build the prompt by loading template and substituting variables"""
    # Load the selected prompt template
    template = load_prompt_template(SELECTED_PROMPT)

    # Get company name (fallback to ticker if not found)
    company_name = COMPANY_NAMES.get(ticker, ticker)

    # Substitute variables in the template
    prompt = template.replace("[Company Name]", company_name)
    prompt = prompt.replace("[Company Stock Ticker]", ticker)
    prompt = prompt.replace("[Date]", target_date.strftime("%B %d, %Y"))

    return prompt

def call_grok_api(prompt, api_key, start_date, end_date):
    """Call the Grok API with Live Search enabled for X (Twitter) data"""
    url = "https://api.x.ai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "grok-4-latest",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "temperature": 0.7,
        "search_parameters": {
            "mode": "on",  # Force search to be enabled
            "type": "x",   # Search X (Twitter) specifically
            "from_date": start_date.strftime("%Y-%m-%d"),
            "to_date": end_date.strftime("%Y-%m-%d"),
            "return_citations": True  # Include source URLs
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()

def save_output(ticker, target_date, start_date, response_data, prompt_name):
    """Save the prediction output to a file"""
    # Create output filename: grok_stock_predictor_<prompt>_<yymmdd>_<hhmmss>_<ticker>.txt
    timestamp = datetime.now().strftime("%y%m%d_%H%M%S")
    filename = f"output/grok_stock_predictor_{prompt_name}_{timestamp}_{ticker}.txt"

    # Extract the response content
    try:
        prediction_text = response_data['choices'][0]['message']['content']
    except (KeyError, IndexError):
        prediction_text = "Error: Could not parse response"

    # Build output content
    output_content = f"""{'='*80}
GROK STOCK PREDICTION ANALYSIS
{'='*80}

Stock Ticker: {ticker}
Prompt Used: {prompt_name}
Target Date: {target_date.strftime('%Y-%m-%d')}
Analysis Period: {start_date.strftime('%Y-%m-%d')} to {target_date.strftime('%Y-%m-%d')}
Lookback Days: {LOOKBACK_DAYS}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'='*80}
GROK RESPONSE
{'='*80}

{prediction_text}

{'='*80}
RAW API RESPONSE (for debugging)
{'='*80}

{json.dumps(response_data, indent=2)}
"""

    # Ensure output directory exists
    os.makedirs("output", exist_ok=True)

    # Write to file
    with open(filename, 'w') as f:
        f.write(output_content)

    return filename

def analyze_stock(ticker, start_date, target_date):
    """Analyze a single stock ticker"""
    print("="*80)
    print(f"ANALYZING: {ticker}")
    print("="*80)

    # Build prompt
    print(f"Loading '{SELECTED_PROMPT}' prompt template...")
    prompt = build_prompt(ticker, target_date)
    print()

    # Call Grok API
    print("Calling Grok API with Live Search for X (Twitter) data...")
    print("This may take a moment as Grok searches X posts...")
    try:
        response = call_grok_api(prompt, GROK_API_KEY, start_date, target_date)
        print("✓ API call successful!")
        print()

        # Save output
        output_file = save_output(ticker, target_date, start_date, response, SELECTED_PROMPT)
        print(f"✓ Results saved to: {output_file}")
        print()

        # Display preview
        print("="*80)
        print("PREDICTION PREVIEW")
        print("="*80)
        try:
            prediction_text = response['choices'][0]['message']['content']
            print(prediction_text)
        except (KeyError, IndexError):
            print("Could not parse prediction text")
        print()

        return True

    except requests.exceptions.RequestException as e:
        print(f"✗ API Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        print()
        return False
    except Exception as e:
        print(f"✗ Unexpected Error: {e}")
        print()
        return False

def main():
    """Main execution function"""
    print("="*80)
    print("GROK STOCK PREDICTOR - MULTI-STOCK ANALYSIS")
    print("="*80)

    # Load and display prompt info
    try:
        config = load_prompt_config()
        prompt_info = config[SELECTED_PROMPT]
        print(f"Prompt: {prompt_info['name']}")
        print(f"Description: {prompt_info['description']}")
    except Exception as e:
        print(f"Warning: Could not load prompt info: {e}")

    print(f"Stocks to analyze: {', '.join(STOCK_TICKERS)}")
    print(f"Target Date: {TARGET_DATE}")
    print(f"Lookback Days: {LOOKBACK_DAYS}")
    print()

    # Calculate date range
    start_date, target_date = calculate_date_range(TARGET_DATE, LOOKBACK_DAYS)
    print(f"Analyzing sentiment from {start_date.strftime('%Y-%m-%d')} to {target_date.strftime('%Y-%m-%d')}")
    print()
    print("="*80)
    print()

    # Analyze each stock
    results = {}
    for ticker in STOCK_TICKERS:
        success = analyze_stock(ticker, start_date, target_date)
        results[ticker] = "✓ Success" if success else "✗ Failed"
        print()

    # Summary
    print("="*80)
    print("ANALYSIS SUMMARY")
    print("="*80)
    for ticker, status in results.items():
        print(f"{ticker}: {status}")
    print()
    print("="*80)
    print("DONE!")
    print("="*80)

    # Return 0 if all succeeded, 1 if any failed
    return 0 if all("Success" in s for s in results.values()) else 1

if __name__ == "__main__":
    exit(main())
