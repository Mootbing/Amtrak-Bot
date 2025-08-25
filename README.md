# Amtrak Ticket Search Bot

A Selenium-based Python bot that automates ticket searches on the Amtrak website. This bot can search for train tickets between specified stations, handle popups, and capture screenshots of results.

## Features

- 🚂 Automated ticket search between any two Amtrak stations
- 🖥️ Headless or visible browser mode
- 📸 Screenshot capture of search results
- 🛡️ Robust error handling and popup management
- 📝 Comprehensive logging
- ⏰ Configurable travel dates
- 🔄 Retry mechanisms for reliability

## Prerequisites

- Python 3.7 or higher
- Chrome browser installed
- Internet connection

## Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd Amtrak-Bot
   ```

2. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

   The bot will automatically download and manage the Chrome WebDriver.

## Usage

### Basic Usage

Run the bot with default settings (Philadelphia to Newark):

```bash
python amtrak_bot.py
```

### Programmatic Usage

```python
from amtrak_bot import AmtrakBot

# Create bot instance
bot = AmtrakBot(headless=False)  # Set True for headless mode

# Run search
results = bot.run_search(
    from_station="Philadelphia",
    to_station="Newark",
    travel_date="2024-12-25",  # Optional: YYYY-MM-DD format
    take_screenshot=True
)

print(f"Search status: {results['status']}")
print(f"Results URL: {results['url']}")
```

### Customization Options

```python
# Different stations
results = bot.run_search(
    from_station="New York",
    to_station="Washington",
    travel_date="2024-01-15"
)

# Headless mode (no browser window)
bot = AmtrakBot(headless=True)

# Custom screenshot filename
bot.take_screenshot("my_search_results.png")
```

## Configuration

### Station Names
The bot accepts various station name formats:
- Full city names: "Philadelphia", "Newark", "New York"
- Station codes: "PHL", "NWK", "NYP" (if supported)
- Partial names: "Phila", "New York Penn"

### Travel Dates
- Format: `YYYY-MM-DD` (e.g., "2024-12-25")
- Leave as `None` for default/today's date
- The bot will use Amtrak's default date selection if not specified

### Browser Options
- `headless=False`: Shows browser window (default, good for debugging)
- `headless=True`: Runs in background (faster, good for automation)

## Output

The bot generates several types of output:

### 1. Console Output
Real-time logging of bot activities and progress.

### 2. Log File
Detailed logs are saved to `amtrak_bot.log` for debugging and monitoring.

### 3. Screenshots
- Automatic screenshots of search results
- Error screenshots if something goes wrong
- Saved as PNG files with timestamps

### 4. Return Data
```python
{
    "status": "success",  # success, completed, or error
    "url": "https://...",  # Final URL after search
    "title": "Page Title",  # Page title
    "screenshot": "screenshot_file.png"  # Screenshot filename
}
```

## Troubleshooting

### Common Issues

1. **Chrome Driver Issues**
   ```
   Error: Chrome driver not found
   ```
   **Solution**: The bot automatically downloads the driver. Ensure you have internet access and Chrome installed.

2. **Element Not Found**
   ```
   Error: Could not find from input field
   ```
   **Solution**: Amtrak may have updated their website. Check the logs and consider updating selectors.

3. **Timeout Errors**
   ```
   TimeoutException: Element not found within 20 seconds
   ```
   **Solution**: Slow internet connection. The bot will retry automatically.

4. **Popup Blocking Search**
   ```
   Error: Could not click search button
   ```
   **Solution**: The bot handles most popups automatically. Check if new popups have appeared.

### Debug Mode

For troubleshooting, run with visible browser:
```python
bot = AmtrakBot(headless=False)
```

Check the log file `amtrak_bot.log` for detailed error information.

### Manual Intervention

If the bot gets stuck:
1. Check the browser window (if not headless)
2. Look for unexpected popups or captchas
3. Verify the station names are correct
4. Check your internet connection

## Logging

The bot creates detailed logs in `amtrak_bot.log`:
- INFO: Normal operations and progress
- ERROR: Problems that stop execution
- DEBUG: Detailed technical information

Log levels can be adjusted in the script if needed.

## Limitations

- **Rate Limiting**: Don't run too frequently to avoid being blocked
- **Captchas**: May encounter captchas during heavy usage
- **Website Changes**: Amtrak may update their website, requiring bot updates
- **Dynamic Content**: Some elements load dynamically and may need additional wait time

## Legal and Ethical Use

- This bot is for educational and personal use only
- Respect Amtrak's terms of service and robots.txt
- Don't overload their servers with excessive requests
- Use reasonable delays between searches
- Consider the impact on Amtrak's website performance

## Contributing

To improve the bot:

1. **Update Selectors**: If Amtrak changes their website
2. **Add Features**: Date selection, passenger count, etc.
3. **Improve Error Handling**: Handle new edge cases
4. **Optimize Performance**: Reduce wait times where possible

## Version History

- **v1.0**: Initial release with basic search functionality
- **v1.1**: Added popup handling and improved error handling
- **v1.2**: Enhanced station name recognition and screenshot features

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review the log file for detailed error information
3. Ensure all dependencies are installed correctly
4. Verify Chrome browser is up to date

## Example Output

```
2024-01-15 10:30:15 - INFO - Starting Amtrak ticket search bot
2024-01-15 10:30:16 - INFO - Chrome WebDriver initialized successfully
2024-01-15 10:30:18 - INFO - Successfully loaded Amtrak homepage
2024-01-15 10:30:20 - INFO - Filling from field with: Philadelphia
2024-01-15 10:30:22 - INFO - Filling to field with: Newark
2024-01-15 10:30:25 - INFO - Successfully clicked search button
2024-01-15 10:30:30 - INFO - Successfully reached results page
2024-01-15 10:30:31 - INFO - Screenshot saved as: amtrak_screenshot_20240115_103031.png
2024-01-15 10:30:32 - INFO - Amtrak ticket search completed successfully

==================================================
SEARCH RESULTS
==================================================
Status: success
URL: https://tickets.amtrak.com/itd/amtrak/availability/...
Title: Amtrak - Train Schedules, Reservations & Travel Planning
Screenshot: amtrak_screenshot_20240115_103031.png
==================================================
```

---

**Disclaimer**: This bot is not affiliated with Amtrak. Use responsibly and in accordance with Amtrak's terms of service.
