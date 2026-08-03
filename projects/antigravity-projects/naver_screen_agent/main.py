import argparse
import sys
import time
import os
from playwright.sync_api import sync_playwright

def main():
    parser = argparse.ArgumentParser(description="Naver Keyword Screenshot Agent")
    parser.add_argument("keyword", help="The keyword to search on Naver")
    args = parser.parse_args()

    keyword = args.keyword
    
    # Ensure screenshots directory exists
    os.makedirs("screenshots", exist_ok=True)
    
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    # Sanitize keyword for filename
    safe_keyword = "".join(c for c in keyword if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_keyword = safe_keyword.replace(' ', '_')
    
    screenshot_path_basic = f"screenshots/{safe_keyword}_통합_{timestamp}.png"
    screenshot_path_ai = f"screenshots/{safe_keyword}_AI_{timestamp}.png"

    print(f"Starting agent to search for: '{keyword}'")
    
    with sync_playwright() as p:
        # Launch browser (headless by default)
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()

        print("Navigating to Naver...")
        page.goto("https://www.naver.com/")
        
        print("Entering search keyword...")
        page.fill("input#query", keyword)
        page.press("input#query", "Enter")
        
        print("Waiting for basic results to load...")
        page.wait_for_selector("#main_pack", timeout=10000)
        page.wait_for_timeout(2000)
        
        # Scroll down to ensure lazy-loaded images or content load
        for _ in range(3):
            page.mouse.wheel(0, 2000)
            page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        
        print(f"Capturing basic search screenshot to {screenshot_path_basic}...")
        page.screenshot(path=screenshot_path_basic, full_page=True)
        
        print("Looking for AI tab...")
        # Use a more robust locator for the AI tab (using href since innerText has 'new' badge)
        ai_tab = page.locator("a[href*='ssc=tab.ait.all']").first
        if ai_tab.count() > 0:
            print("Clicking AI tab...")
            # Wait for navigation to complete when clicking
            with page.expect_navigation():
                ai_tab.click()
            print("Waiting for AI results to load and generate...")
            # Wait 15 seconds to allow AI generation to finish
            page.wait_for_timeout(15000)
            
            # Scroll down slowly to ensure the entire AI response is rendered and fully captured
            for _ in range(5):
                page.mouse.wheel(0, 2000)
                page.wait_for_timeout(1000)
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(500)
            
            print(f"Capturing AI search screenshot to {screenshot_path_ai}...")
            page.screenshot(path=screenshot_path_ai, full_page=True)
        else:
            print("Could not find the 'AI' tab on this page.")
            
        browser.close()
        
    print("Done! Screenshots saved successfully.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error occurred: {e}", file=sys.stderr)
        sys.exit(1)
