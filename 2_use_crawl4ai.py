import asyncio
from crawl4ai import AsyncWebCrawler


async def fetch_page_details(url):
    print(f"🌐 Opening page in headless browser: {url}\n")
    
    async with AsyncWebCrawler(verbose=True) as crawler:
        result = await crawler.arun(
            url=url,
            bypass_cache=True, # Ensure fresh data
            # Waits for JavaScript/AJAX execution before grabbing content
            wait_for="css:body" 
        )
        
        if result.success:
            print("✓ Page successfully fetched and rendered!")
            # Crawl4ai automatically cleans raw HTML into Markdown
            cleaned_markdown = result.markdown
            
            # Print the first 1,000 characters to see what the page looks like
            print("\n--- EXTRACTED PAGE CONTENT (PREVIEW) ---")
            print(cleaned_markdown)
            print("\n---------------------------------------")
            
            return cleaned_markdown
        else:
            print(f"❌ Failed to fetch page: {result.error_message}")
            return None

# --- Testing with one of your Amazon search URLs ---
if __name__ == "__main__":
    target_url = "https://www.amazon.in/stores/Hamleys/page/4B987CD0-6CB3-4C1D-8C04-32CA87235799"
    markdown_content = asyncio.run(fetch_page_details(target_url))