import requests
import logging
from config import Config

logger = logging.getLogger(__name__)

class NewsAPIClient:
    def __init__(self):
        self.api_key = Config.NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2"
    
    def get_top_news(self, category="technology", country="us", page_size=5):
        try:
            if not self.api_key:
                logger.warning("NewsAPI key not configured")
                return []
                
            url = f"{self.base_url}/top-headlines"
            params = {
                "category": category,
                "country": country,
                "pageSize": page_size,
                "apiKey": self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            articles = data.get("articles", [])
            
            formatted_articles = []
            for article in articles:
                formatted_articles.append({
                    "title": article.get("title", "No title"),
                    "description": article.get("description", "No description"),
                    "url": article.get("url", ""),
                    "image_url": article.get("urlToImage", "")
                })
            
            return formatted_articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in NewsAPI: {e}")
            return []