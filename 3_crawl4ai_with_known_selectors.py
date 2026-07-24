import asyncio
import json
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig
from ddgs import DDGS


# ==========================================
# STEP 1: Search Category Landing Pages
# ==========================================
def search_category_pages(item_name, target_sites=None):
    """Searches DDG for landing/category pages."""
    site_query = ""
    if target_sites:
        sites_formatted = " OR ".join([f"site:{site}" for site in target_sites])
        site_query = f"({sites_formatted})"

    full_query = f"{item_name} {site_query}".strip()
    print(f"🔎 [DDGS] Searching: '{full_query}'...\n")

    urls = []
    with DDGS() as ddgs:
        results = ddgs.text(full_query, max_results=5)
        for item in results:
            url = item.get("href")
            if url:
                urls.append(url)

    print(f"✓ Found {len(urls)} landing pages.\n")
    return urls


# ==========================================
# STEP 2: Extract & Filter Product URLs
# ==========================================
def extract_real_product_links(html_content, base_url, keyword="hamleys"):
    """Extracts product links and ensures they match the target brand/keyword."""
    soup = BeautifulSoup(html_content, "html.parser")
    domain = urlparse(base_url).netloc.lower()
    product_urls = set()

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        full_url = urljoin(base_url, href)
        clean_url = full_url.split("?")[0].split("/ref=")[0]

        if keyword.lower() not in clean_url.lower():
            continue

        # --- AMAZON (/dp/ or /gp/product/) ---
        if "amazon" in domain and ("/dp/" in href or "/gp/product/" in href):
            if re.search(r"/(dp|gp/product)/[A-Z0-9]{10}", clean_url):
                product_urls.add(clean_url)

        # --- FLIPKART (/p/itm...) ---
        elif "flipkart" in domain and "/p/itm" in href:
            product_urls.add(clean_url)

        # --- MYNTRA (/buy) ---
        elif "myntra" in domain and "/buy" in href:
            product_urls.add(clean_url)

    return list(product_urls)


# ==========================================
# STEP 3: Accurate Multi-Platform Extractor
# ==========================================
def parse_product_page(url, html_content):
    """Extracts accurate product name and true merchant/seller info."""
    soup = BeautifulSoup(html_content, "html.parser")
    domain = urlparse(url).netloc.lower()

    product_name = None
    seller_info = None

    # ----------------------------------------------------
    # A) MYNTRA SPECIFIC PARSER
    # ----------------------------------------------------
    if "myntra" in domain:
        h1_elem = soup.select_one("h1.pdp-name, h1.pdp-title")
        if h1_elem:
            product_name = h1_elem.get_text(strip=True)

        script_tags = soup.find_all("script")
        for script in script_tags:
            if script.string and "window.__myx__ =" in script.string:
                try:
                    raw_json = script.string.split("window.__myx__ =")[1].strip()
                    if raw_json.endswith(";"):
                        raw_json = raw_json[:-1]
                    pdp_data = json.loads(raw_json)
                    pdp_details = pdp_data.get("pdpData", {})
                    seller_info = pdp_details.get("seller", {}).get("sellerName")
                    if not product_name:
                        product_name = pdp_details.get("name")
                except Exception:
                    pass

    # ----------------------------------------------------
    # B) AMAZON SPECIFIC PARSER
    # ----------------------------------------------------
    elif "amazon" in domain:
        title_elem = soup.select_one("#productTitle")
        if title_elem:
            product_name = title_elem.get_text(strip=True)

        seller_elem = soup.select_one(
            "#merchantInfoFeature_feature_div, #sellerProfileTriggerId, #tabular-buybox"
        )
        if seller_elem:
            text = seller_elem.get_text(" ", strip=True)
            match = re.search(r"Sold by\s+([^.\n\r]+)", text, re.IGNORECASE)
            if match:
                seller_info = match.group(1).strip()
            else:
                seller_info = text[:100]

    # ----------------------------------------------------
    # C) FLIPKART SPECIFIC PARSER
    # ----------------------------------------------------
    elif "flipkart" in domain:
        title_elem = soup.select_one("span.VU-52g, h1._2xmScp, h1")
        if title_elem:
            product_name = title_elem.get_text(strip=True)

        seller_elem = soup.select_one("#sellerName, div._1RL32Y, .f4Ea2O, span[class*='seller']")
        if seller_elem:
            seller_info = seller_elem.get_text(" ", strip=True)

    # ----------------------------------------------------
    # D) GENERIC JSON-LD FALLBACK
    # ----------------------------------------------------
    if not product_name or not seller_info:
        json_scripts = soup.find_all("script", type="application/ld+json")
        for script in json_scripts:
            if not script.string:
                continue
            try:
                data = json.loads(script.string)
                items = data if isinstance(data, list) else [data]
                for item in items:
                    if isinstance(item, dict) and item.get("@type") == "Product":
                        if not product_name:
                            product_name = item.get("name")
                        if not seller_info:
                            offers = item.get("offers", {})
                            if isinstance(offers, list) and len(offers) > 0:
                                offers = offers[0]
                            if isinstance(offers, dict):
                                seller_obj = offers.get("seller") or offers.get("offeredBy")
                                if isinstance(seller_obj, dict):
                                    seller_info = seller_obj.get("name")
                                elif isinstance(seller_obj, str):
                                    seller_info = seller_obj
            except Exception:
                continue

    return {
        "domain": domain,
        "url": url,
        "product_name": product_name or "Name Not Found",
        "seller_or_distributor": seller_info or "Seller Info Not Found",
    }


# ==========================================
# STEP 4: Execution Pipeline
# ==========================================
async def main():
    search_term = "Hamleys toys"
    keyword = "hamleys"
    platforms = ["amazon.in"]

    category_urls = search_category_pages(search_term, target_sites=platforms)
    if not category_urls:
        return

    # Safe Config: Only wait for standard titles / body tag
    safe_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        wait_for="css:h1, #productTitle, body",
        page_timeout=15000,
    )

    all_product_urls = set()

    async with AsyncWebCrawler(verbose=False) as crawler:
        print(f"🌐 Extracting direct '{keyword}' product links...")
        
        # 1. Gather landing page product links
        for cat_url in category_urls:
            res = await crawler.arun(url=cat_url, config=safe_config)
            if res.success and res.html:
                extracted_urls = extract_real_product_links(res.html, res.url, keyword=keyword)
                print(f"  • Found {len(extracted_urls)} matching links from {res.url}")
                all_product_urls.update(extracted_urls)

        product_urls_list = list(all_product_urls)
        print(f"\n✓ Found {len(product_urls_list)} TOTAL filtered product URLs!")

        if not product_urls_list:
            print("No matching product URLs found.")
            return

        # 2. Sequential Scrape with Small Delay (Prevents anti-bot blocks & timeouts)
        target_product_urls = product_urls_list[:5]
        print(f"\n🚀 Scraping {len(target_product_urls)} product pages sequentially...")

        print("\n" + "=" * 60)
        print("📊 FINAL EXTRACTED PRODUCT DATA")
        print("=" * 60)

        for idx, url in enumerate(target_product_urls, 1):
            res = await crawler.arun(url=url, config=safe_config)
            if res.success and res.html:
                data = parse_product_page(res.url, res.html)
                print(f"\n[{idx}] SOURCE: {data['domain']}")
                print(f"   URL:    {data['url']}")
                print(f"   NAME:   {data['product_name'][:80]}")
                print(f"   SELLER: {data['seller_or_distributor']}")
                print("-" * 60)
            else:
                print(f"\n[{idx}] ❌ Failed to fetch: {url}")

            # Small 1-second delay keeps the session human-like
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())