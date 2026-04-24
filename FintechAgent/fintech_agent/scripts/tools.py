import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List
import re

from ..state import NewsItem

def search_fintech_news(query: str, last_24h: bool = True) -> List[NewsItem]:
    """
    Search for real-time fintech news using Google News RSS.
    """
    # Build query
    encoded_query = urllib.parse.quote(query)
    if last_24h:
        encoded_query += urllib.parse.quote(" when:24h")
        
    url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
    
    articles = []
    try:
        # Fetch RSS XML
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            xml_data = response.read()
            
        root = ET.fromstring(xml_data)
        channel = root.find("channel")
        
        # Limit to top 15 articles to save LLM tokens and quota
        for item in channel.findall("item")[:15]:
            title = item.findtext("title")
            link = item.findtext("link")
            pub_date = item.findtext("pubDate")
            description = item.findtext("description") or ""
            
            # Google news titles often have the publication at the end after a " - "
            parts = title.rsplit(" - ", 1)
            clean_title = parts[0] if len(parts) > 1 else title
            publication = parts[1] if len(parts) > 1 else "Unknown Publication"
            
            # Clean HTML from description for snippet
            snippet = re.sub(r'<[^>]+>', '', description)
            if not snippet.strip():
                snippet = clean_title
            
            articles.append({
                "title": clean_title,
                "snippet": snippet[:500], # truncate to 500 chars max
                "publication": publication,
                "url": link,
                "published_time": pub_date
            })
            
        print(f"  -> Fetched {len(articles)} real-time articles from Google News.")
    except Exception as e:
        print(f"  [ERROR] Failed fetching real-time news: {e}")
        
    return articles
