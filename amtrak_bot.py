#!/usr/bin/env python3
"""
Amtrak Ticket Search Bot
========================

A Selenium-based bot to search for Amtrak tickets between specified stations.
This bot navigates to the Amtrak website and performs ticket searches.

Author: AI Assistant
Date: 2024
"""

import time
import logging
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('amtrak_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AmtrakBot:
    """
    A bot to search for Amtrak tickets using Selenium WebDriver.
    """
    
    def __init__(self, headless=False):
        """
        Initialize the AmtrakBot.
        
        Args:
            headless (bool): Whether to run the browser in headless mode
        """
        self.driver = None
        self.wait = None
        self.headless = headless
        self.base_url = "https://www.amtrak.com/home.html"
        
    def setup_driver(self):
        """Set up the Chrome WebDriver with appropriate options."""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            # Add other useful options
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Disable notifications and location requests
            prefs = {
                "profile.default_content_setting_values.notifications": 2,
                "profile.default_content_setting_values.geolocation": 2
            }
            chrome_options.add_experimental_option("prefs", prefs)
            
            # Try to set up the driver with fallback options
            try:
                # First try with ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                logger.warning(f"ChromeDriverManager failed: {str(e)}")
                logger.info("Trying to use system Chrome driver...")
                
                # Fallback: try to use system Chrome driver
                try:
                    self.driver = webdriver.Chrome(options=chrome_options)
                except Exception as e2:
                    logger.error(f"System Chrome driver also failed: {str(e2)}")
                    raise Exception(f"Could not initialize Chrome driver. Original error: {str(e)}, Fallback error: {str(e2)}")
            
            self.wait = WebDriverWait(self.driver, 20)
            
            # Execute script to hide automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    def navigate_to_amtrak(self):
        """Navigate to the Amtrak homepage."""
        try:
            logger.info(f"Navigating to {self.base_url}")
            self.driver.get(self.base_url)
            
            # Wait for the page to load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            logger.info("Successfully loaded Amtrak homepage")
            
            # Handle any cookie banners or popups
            self.handle_popups()
            
        except TimeoutException:
            logger.error("Timeout while loading Amtrak homepage")
            raise
        except Exception as e:
            logger.error(f"Error navigating to Amtrak: {str(e)}")
            raise
    
    def handle_popups(self):
        """Handle cookie banners and other popups that might appear."""
        try:
            # Wait a moment for popups to appear
            time.sleep(2)
            
            # Try to close cookie banner if it exists
            cookie_selectors = [
                "button[aria-label='Close']",
                ".gdpr-button",
                "button.icon-close",
                "[data-modalclose]",
                ".close-button"
            ]
            
            for selector in cookie_selectors:
                try:
                    close_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if close_button.is_displayed():
                        close_button.click()
                        logger.info(f"Closed popup using selector: {selector}")
                        time.sleep(1)
                        break
                except NoSuchElementException:
                    continue
                except Exception as e:
                    logger.debug(f"Could not click element with selector {selector}: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.debug(f"Error handling popups: {str(e)}")
    
    def fill_station_field(self, field_type, station_name):
        """
        Fill in a station field (From or To).
        
        Args:
            field_type (str): Either 'from' or 'to'
            station_name (str): Name of the station to search for
        """
        try:
            logger.info(f"Filling {field_type} field with: {station_name}")
            
            # Multiple selectors to try for the input fields
            selectors = [
                f"input[name='inputStation{field_type.capitalize()}Search']",
                f"input[placeholder='{field_type.capitalize()}']",
                f"input[aria-label='{field_type} station']",
                f"input[data-automation-id='inp{field_type.capitalize()}Station']",
                f".search-destination-field__inp[name='inputStation{field_type.capitalize()}Search']"
            ]
            
            input_field = None
            for selector in selectors:
                try:
                    input_field = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    logger.info(f"Found {field_type} field using selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not input_field:
                # Try a more general approach
                fare_finder = self.driver.find_element(By.TAG_NAME, "amt-md-farefinder")
                inputs = fare_finder.find_elements(By.TAG_NAME, "input")
                
                if field_type == 'from' and len(inputs) >= 1:
                    input_field = inputs[0]
                elif field_type == 'to' and len(inputs) >= 2:
                    input_field = inputs[1]
            
            if input_field:
                # Clear the field and enter the station name
                input_field.clear()
                input_field.send_keys(station_name)
                time.sleep(2)  # Wait for autocomplete suggestions
                
                # Try to select from dropdown if it appears
                self.select_from_dropdown(station_name)
                
                logger.info(f"Successfully filled {field_type} field")
            else:
                raise Exception(f"Could not find {field_type} input field")
                
        except Exception as e:
            logger.error(f"Error filling {field_type} field: {str(e)}")
            raise
    
    def select_from_dropdown(self, station_name):
        """Select a station from the autocomplete dropdown."""
        try:
            # Wait for dropdown to appear
            time.sleep(1)
            
            # Look for dropdown options
            dropdown_selectors = [
                ".search-destination-dropdown__stations_list li",
                ".dropdown-item",
                "[role='option']",
                ".autocomplete-option"
            ]
            
            for selector in dropdown_selectors:
                try:
                    options = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for option in options:
                        if station_name.lower() in option.text.lower():
                            option.click()
                            logger.info(f"Selected option: {option.text}")
                            return
                except Exception:
                    continue
            
            # If no dropdown option found, just press Enter
            active_element = self.driver.switch_to.active_element
            active_element.send_keys(Keys.ENTER)
            
        except Exception as e:
            logger.debug(f"Could not select from dropdown: {str(e)}")
    
    def click_search_button(self):
        """Click the search/find trains button."""
        try:
            logger.info("Looking for search button")
            
            # Multiple selectors for the search button
            button_selectors = [
                "button:contains('FIND TRAINS')",
                "[data-automation-id='btnFindTrains']",
                "button[type='submit']",
                ".find-train-btn",
                "button.am-btn--secondary"
            ]
            
            search_button = None
            for selector in button_selectors:
                try:
                    if ":contains" in selector:
                        # Use XPath for text-based search
                        xpath = f"//button[contains(text(), 'FIND TRAINS')]"
                        search_button = self.wait.until(
                            EC.element_to_be_clickable((By.XPATH, xpath))
                        )
                    else:
                        search_button = self.wait.until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    logger.info(f"Found search button using selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if search_button:
                # Scroll to button if needed
                self.driver.execute_script("arguments[0].scrollIntoView(true);", search_button)
                time.sleep(1)
                
                # Try to click the button
                try:
                    search_button.click()
                except ElementClickInterceptedException:
                    # If normal click fails, try JavaScript click
                    self.driver.execute_script("arguments[0].click();", search_button)
                
                logger.info("Successfully clicked search button")
                
                # Wait for results page to load
                time.sleep(5)
                
            else:
                raise Exception("Could not find search button")
                
        except Exception as e:
            logger.error(f"Error clicking search button: {str(e)}")
            raise
    
    def search_tickets(self, from_station="Philadelphia", to_station="Newark", travel_date=None):
        """
        Search for tickets between two stations.
        
        Args:
            from_station (str): Departure station
            to_station (str): Arrival station
            travel_date (str): Travel date in YYYY-MM-DD format (optional)
        """
        try:
            logger.info(f"Searching for tickets from {from_station} to {to_station}")
            
            # Fill in the from station
            self.fill_station_field("from", from_station)
            time.sleep(1)
            
            # Fill in the to station
            self.fill_station_field("to", to_station)
            time.sleep(1)
            
            # If travel date is provided, set it
            if travel_date:
                self.set_travel_date(travel_date)
            
            # Click search button
            self.click_search_button()
            
            logger.info("Ticket search initiated successfully")
            
        except Exception as e:
            logger.error(f"Error during ticket search: {str(e)}")
            raise
    
    def set_travel_date(self, travel_date):
        """Set the travel date (if needed)."""
        try:
            logger.info(f"Setting travel date to: {travel_date}")
            
            # Look for date input field
            date_selectors = [
                "input[placeholder*='Date']",
                "input[type='date']",
                ".calendar-input",
                "input[aria-label*='Date']"
            ]
            
            for selector in date_selectors:
                try:
                    date_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    date_field.clear()
                    date_field.send_keys(travel_date)
                    logger.info("Travel date set successfully")
                    return
                except NoSuchElementException:
                    continue
            
            logger.info("No date field found, using default date")
            
        except Exception as e:
            logger.debug(f"Could not set travel date: {str(e)}")
    
    def take_screenshot(self, filename=None):
        """Take a screenshot of the current page."""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"amtrak_screenshot_{timestamp}.png"
            
            self.driver.save_screenshot(filename)
            logger.info(f"Screenshot saved as: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {str(e)}")
            return None
    
    def get_search_results(self):
        """Extract search results from the page."""
        try:
            logger.info("Extracting search results")
            
            # Wait for results to load
            time.sleep(5)
            
            # Look for results or error messages
            current_url = self.driver.current_url
            page_title = self.driver.title
            
            logger.info(f"Current URL: {current_url}")
            logger.info(f"Page title: {page_title}")
            
            # Check if we're on a results page
            if "select" in current_url.lower() or "results" in current_url.lower():
                logger.info("Successfully reached results page")
                return {"status": "success", "url": current_url, "title": page_title}
            else:
                logger.info("Search completed, checking page content")
                return {"status": "completed", "url": current_url, "title": page_title}
                
        except Exception as e:
            logger.error(f"Error getting search results: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    def run_search(self, from_station="Philadelphia", to_station="Newark", travel_date=None, take_screenshot=True):
        """
        Run the complete ticket search process.
        
        Args:
            from_station (str): Departure station
            to_station (str): Arrival station
            travel_date (str): Travel date in YYYY-MM-DD format (optional)
            take_screenshot (bool): Whether to take a screenshot of results
        """
        try:
            logger.info("Starting Amtrak ticket search bot")
            
            # Set up the driver
            self.setup_driver()
            
            # Navigate to Amtrak
            self.navigate_to_amtrak()
            
            # Search for tickets
            self.search_tickets(from_station, to_station, travel_date)
            
            # Get results
            results = self.get_search_results()
            
            # Take screenshot if requested
            if take_screenshot:
                screenshot_file = self.take_screenshot()
                results["screenshot"] = screenshot_file
            
            logger.info("Amtrak ticket search completed successfully")
            return results
            
        except Exception as e:
            logger.error(f"Error during bot execution: {str(e)}")
            if self.driver:
                self.take_screenshot("error_screenshot.png")
            raise
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed successfully")
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")


def main():
    """Main function to run the bot."""
    try:
        # Create bot instance
        bot = AmtrakBot(headless=False)  # Set to True for headless mode
        
        # Run the search
        results = bot.run_search(
            from_station="Philadelphia",
            to_station="Newark",
            travel_date=None,  # Use None for default date or specify like "2024-12-25"
            take_screenshot=True
        )
        
        print("\n" + "="*50)
        print("SEARCH RESULTS")
        print("="*50)
        print(f"Status: {results.get('status', 'Unknown')}")
        print(f"URL: {results.get('url', 'N/A')}")
        print(f"Title: {results.get('title', 'N/A')}")
        if results.get('screenshot'):
            print(f"Screenshot: {results['screenshot']}")
        print("="*50)
        
    except Exception as e:
        logger.error(f"Bot execution failed: {str(e)}")
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
