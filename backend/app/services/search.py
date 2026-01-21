import requests
import os

# API KEYS
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

def search_openalex(query, limit=5):
    """
    Search academic papers using OpenAlex.
    """
    base_url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "sort": "cited_by_count:desc",
        "per_page": limit,
        "select": "id,title,abstract_inverted_index,authorships,publication_year,cited_by_count,host_venue"
    }
    
    try:
        print(f"Searching OpenAlex for: {query}")
        response = requests.get(base_url, params=params, timeout=15)
        print(f"OpenAlex Status: {response.status_code}")
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("results", []):
            # Reconstruct abstract from inverted index (simplified)
            abstract = "No abstract available."
            if item.get("abstract_inverted_index"):
                # This is complex to reconstruct perfectly, so we take a simplified approach or just skip for now
                # Ideally we reconstruct it. For this MVP, we might use title as intro.
                index = item.get("abstract_inverted_index")
                # Fast reconstruction logic could go here, but for speed we'll put a placeholder
                # or try to grab a truncated version if accessible.
                # Actually, OpenAlex inverted index is heavy. Let's look for 'display_name' or similar.
                abstract = " Abstract available in full paper."

            authors = [a.get("author", {}).get("display_name", "Unknown") for a in item.get("authorships", [])]
            
            venue = "Unknown Venue"
            if item.get("host_venue") and item.get("host_venue").get("display_name"):
                 venue = item.get("host_venue").get("display_name")

            results.append({
                "id": item.get("id"),
                "title": item.get("title"),
                "abstract": abstract,
                "authors": authors[:3], # Top 3 authors
                "year": item.get("publication_year"),
                "citations": item.get("cited_by_count"),
                "venue": venue,
                "source": "OpenAlex",
                "url": item.get("id") # OpenAlex ID is a URL
            })
        return results
    except Exception as e:
        print(f"OpenAlex Error: {e}")
        return []

def search_tavily(query, limit=5):
    """
    Search the web using Tavily.
    """
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "search_depth": "basic",
        "max_results": limit
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("results", []):
            results.append({
                "id": item.get("url"), # Use URL as ID
                "title": item.get("title"),
                "abstract": item.get("content", "")[:200] + "...",
                "authors": ["Web Scraped"],
                "year": "2024", # Placeholder
                "citations": 0,
                "venue": "Web",
                "source": "Tavily",
                "url": item.get("url")
            })
        return results
    except Exception as e:
        print(f"Tavily Error: {e}")
        return []
