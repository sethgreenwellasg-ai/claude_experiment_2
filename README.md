# Grok Stock Predictor

A Python-based stock sentiment analysis and prediction system using xAI's Grok API with configurable prompt templates for different analysis strategies.

## Project Overview

This tool leverages Grok's Live Search capabilities to analyze real-time social media sentiment (X/Twitter, Reddit, Stocktwits, etc.) and predict short-term stock movements. Built with flexibility in mind, it supports multiple analysis approaches through customizable prompt templates.

## Goals

1. **Multi-Platform Sentiment Analysis**: Aggregate signals from X (Twitter), Reddit, Stocktwits, YouTube, LinkedIn, Quora, and other platforms
2. **Flexible Analysis Strategies**: Support different analytical approaches through configurable prompt templates
3. **Batch Processing**: Analyze multiple stocks in a single run
4. **Historical & Current Analysis**: Work with both historical dates and current market conditions
5. **Detailed Output**: Generate comprehensive reports with predictions, confidence levels, and supporting reasoning

## Project Structure

```
claude_experiment_2/
├── code/
│   └── grok_stock_predictor.py    # Main analysis script
├── prompts/
│   ├── prompts.json                # Prompt configuration index
│   ├── Earnings.txt                # Predictive linguistics prompt
│   ├── Technical.txt               # Technical analysis prompt (placeholder)
│   └── FDA_Approval.txt            # FDA event analysis prompt (placeholder)
├── output/                         # Generated analysis reports
├── .vscode/                        # VSCode settings (auto-activates venv)
├── .claude_settings.json           # Claude Code permissions
├── .gitignore                      # Git ignore patterns
├── api_keys.txt                    # API keys (NOT committed to git)
└── README.md                       # This file
```

## Key Features

### Configurable Prompt System
- **Multiple Prompts**: Switch between different analysis strategies (earnings, technical, FDA events, etc.)
- **Template Variables**: Prompts support `[Company Name]`, `[Company Stock Ticker]`, and `[Date]` placeholders
- **Easy to Extend**: Add new prompts by creating a .txt file and registering it in `prompts.json`

### Intelligent File Naming
Output files follow the convention:
```
grok_stock_predictor_<prompt>_<yymmdd>_<hhmmss>_<ticker>.txt
```
Example: `grok_stock_predictor_earnings_251104_002718_AAPL.txt`

This allows easy sorting and identification of:
- Which prompt was used
- When the analysis was run
- Which stock was analyzed

### Date Handling
- **TARGET_DATE**: The end date of your analysis window (Day N)
- **LOOKBACK_DAYS**: How many days back to analyze (M days)
- Analysis window: `[TARGET_DATE - LOOKBACK_DAYS]` to `TARGET_DATE` (inclusive)
- Works with both historical dates and current market data

## Configuration

### Main Settings (`code/grok_stock_predictor.py`)

```python
# Stock Configuration
STOCK_TICKERS = ["AAPL", "TSLA", "NVDA"]  # List of tickers to analyze
TARGET_DATE = "2025-01-30"                 # Day N (YYYY-MM-DD format)
LOOKBACK_DAYS = 5                          # M days lookback window
SELECTED_PROMPT = "earnings"               # Which prompt to use

# Company Name Mapping
COMPANY_NAMES = {
    "AAPL": "Apple Inc.",
    "TSLA": "Tesla Inc.",
    "NVDA": "NVIDIA Corporation",
    # Add more as needed
}
```

### Prompt Management

1. **Create a new prompt**: Add a `.txt` file in `prompts/` directory
2. **Register it**: Add entry to `prompts/prompts.json`:
   ```json
   {
     "my_prompt": {
       "name": "My Custom Analysis",
       "description": "Description of what this prompt does",
       "file": "my_prompt.txt"
     }
   }
   ```
3. **Use it**: Set `SELECTED_PROMPT = "my_prompt"` in the config

### Prompt Template Variables

When writing prompts, use these placeholders:
- `[Company Name]` → Full company name (e.g., "Apple Inc.")
- `[Company Stock Ticker]` → Stock ticker (e.g., "AAPL")
- `[Date]` → Target date in readable format (e.g., "January 30, 2025")

## Usage

### Basic Run

```bash
# Activate virtual environment (auto-activates in VSCode terminal)
source venv/bin/activate

# Run the analysis
python code/grok_stock_predictor.py
```

### Workflow

1. **Configure** your analysis in `grok_stock_predictor.py`:
   - Set stock tickers
   - Choose target date and lookback period
   - Select prompt type

2. **Run** the script - it will:
   - Load the selected prompt template
   - Substitute company/ticker/date variables
   - Call Grok API with Live Search for each stock
   - Generate detailed reports in `output/` directory
   - Display preview in console

3. **Review** generated reports in the `output/` folder

## API Keys

Store your API keys in `api_keys.txt` (not tracked by git):

```
GROK API
--------
API Key: xai-your-key-here
Documentation: https://docs.x.ai/docs/overview
Console: https://console.x.ai
Model: grok-4-latest
```

**Important**: Never commit `api_keys.txt` to version control!

## Conventions & Preferences

### File Naming
- Code files: `snake_case.py`
- Prompt files: `PascalCase.txt`
- Output files: `scriptname_promptname_yymmdd_hhmmss_ticker.txt`

### Code Organization
- Configuration at top of script
- Functions organized logically (helpers → API calls → main)
- Clear docstrings for all functions
- Type hints where helpful

### Git Workflow
- Descriptive commit messages
- Don't commit sensitive data (API keys, `.env` files)
- Include Claude Code attribution in commits

### Prompt Design Philosophy
- **Event-Agnostic**: Prompts should work for any date, not be tied to specific events
- **Multi-Platform**: Leverage multiple data sources to reduce echo chambers
- **Structured Output**: Request specific formats (tables, bullet points, predictions)
- **Confidence Scoring**: Ask for probabilistic assessments (0-100%)

## Current Prompts

### Earnings (Active)
**File**: `prompts/Earnings.txt`
**Style**: Clif High's predictive linguistics + Jim Simons' quantitative rigor
**Approach**:
- Multi-platform sentiment aggregation (X, Reddit, Stocktwits, YouTube, LinkedIn, Quora, eToro, NAGA)
- Prescient language pattern detection
- Anomaly flagging (PP - possibly prescient)
- Emotional archetype analysis
- Trade recommendations with confidence scores

**Output Format**:
- Summary table of key events
- Prescient signals with counts
- Numbered predictions with confidence
- Trade recommendations with scores (0-100%)
- Citations from all platforms

### Technical (Placeholder)
**File**: `prompts/Technical.txt`
**Status**: Ready for your custom technical analysis prompt

### FDA Approval (Placeholder)
**File**: `prompts/FDA_Approval.txt`
**Status**: Ready for your custom FDA event analysis prompt

## Example Output

```
================================================================================
GROK STOCK PREDICTION ANALYSIS
================================================================================

Stock Ticker: AAPL
Prompt Used: earnings
Target Date: 2025-01-30
Analysis Period: 2025-01-25 to 2025-01-30
Lookback Days: 5
Generated: 2025-11-04 00:27:18

================================================================================
GROK RESPONSE
================================================================================

[Detailed analysis with predictions, confidence levels, and recommendations]
```

## Development Notes

### Adding New Company Names

Edit the `COMPANY_NAMES` dictionary in `grok_stock_predictor.py`:

```python
COMPANY_NAMES = {
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corporation",
    # Add your new mapping here
}
```

If a ticker isn't in the mapping, the script uses the ticker symbol as the company name.

### Extending Functionality

The modular design makes it easy to:
- Add new prompt strategies
- Modify API call parameters
- Customize output formats
- Add new data sources

### Claude Code Integration

This project is designed to work seamlessly with Claude Code:
- `.claude_settings.json` configures tool permissions and auto-approvals
- `.vscode/settings.json` auto-activates the Python virtual environment
- Git integration for version control

## Dependencies

- Python 3.13+
- `requests` library for API calls
- Virtual environment (venv) for isolation

Install dependencies:
```bash
pip install requests
```

## Troubleshooting

### API Errors
- Verify your Grok API key in `api_keys.txt`
- Check API key has proper permissions (chat:write)
- Ensure you're using `grok-4-latest` model

### Prompt Not Found
- Check `SELECTED_PROMPT` matches a key in `prompts/prompts.json`
- Verify the prompt file exists in `prompts/` directory

### Company Name Not Substituting
- Add the ticker to `COMPANY_NAMES` dictionary
- Restart the script after editing

## Future Enhancements

Potential improvements:
- [ ] Command-line arguments for configuration
- [ ] Multi-prompt comparison mode
- [ ] Result aggregation and comparison tools
- [ ] Real-time streaming mode
- [ ] Integration with additional APIs (Alpha Vantage, etc.)
- [ ] Automated backtesting framework

## Credits

Built with Claude Code and xAI's Grok API.

Inspired by:
- Clif High's predictive linguistics methodology
- Jim Simons' quantitative trading approaches
- Multi-platform sentiment analysis best practices

---

**Note**: This tool provides speculative analysis for research and educational purposes. Always perform your own due diligence before making investment decisions.
