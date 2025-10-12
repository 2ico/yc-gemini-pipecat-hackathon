import os
from dotenv import load_dotenv
import meilisearch_python_sdk as meilisearch  # Use async client
from typing import Optional

load_dotenv()

async def search_meilisearch(query: str, category: Optional[str] = None, min_price: Optional[float] = None, max_price: Optional[float] = None):
    url = os.getenv("MEILISEARCH_HOST")
    api_key = os.getenv("MEILISEARCH_API_KEY")
    
    if not url or not api_key:
        raise ValueError("Missing MEILISEARCH_HOST or MEILISEARCH_API_KEY in .env")
    
    client = meilisearch.AsyncClient(url, api_key)
    index = client.index("allproducts")
    
    try:
        filters = []
        if category:
            filters.append(f'category = "{category}"')
        if min_price is not None:
            filters.append(f'price_amount >= {min_price}')
        if max_price is not None:
            filters.append(f'price_amount <= {max_price}')
        filter_str = " AND ".join(filters) if filters else ""
        results = await index.search(query, filter=filter_str)
        return results.hits
    except Exception as e:
        print(f"Search error: {e}")
        return []
