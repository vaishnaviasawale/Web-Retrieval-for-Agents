# CODE NOT TESTED - TAKING WAY TOO LONG TO RUN

import asyncio
import json
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig, LLMConfig
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from pydantic import BaseModel, Field


# 1. Define your extraction schema
class ProductComplianceData(BaseModel):
    product_name: str = Field(description="The full title of the toy/product")
    seller_name: str = Field(
        description="The seller, vendor, or merchant name listed under 'Sold by' or similar"
    )
    price: str = Field(
        description="The current selling price including currency symbol"
    )


async def extract_with_local_qwen(url: str):
    # 2. Configure LLM Strategy with local Ollama qwen3:4b
    llm_strategy = LLMExtractionStrategy(
        llm_config=LLMConfig(
            provider="ollama/qwen3:4b",  # Exact tag from your `ollama list`
            base_url="http://localhost:11434",
        ),
        schema=ProductComplianceData.model_json_schema(),
        extraction_type="schema",
        instruction="Extract the product title, seller/vendor name, and price from this product page.",
    )

    # 3. Use CacheMode.BYPASS instead of bypass_cache=True
    config = CrawlerRunConfig(
        extraction_strategy=llm_strategy,
        cache_mode=CacheMode.BYPASS,  # FIXED HERE!
    )

    async with AsyncWebCrawler(verbose=True) as crawler:
        print(f"🤖 Processing with local Qwen model: {url}")
        result = await crawler.arun(url=url, config=config)

        if result.success:
            extracted_json = json.loads(result.extracted_content)
            print("\n✅ Extracted Data:")
            print(json.dumps(extracted_json, indent=2))
        else:
            print(f"❌ Extraction failed: {result.error_message}")


if __name__ == "__main__":
    test_url = "https://www.amazon.in/dp/B0BXLSFTR6"
    asyncio.run(extract_with_local_qwen(test_url))