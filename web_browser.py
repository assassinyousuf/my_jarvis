"""
Web Browser Module
Provides internet access for the AI to search and learn from the web
"""

import logging
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import re
from urllib.parse import quote_plus, urlparse
import time

logger = logging.getLogger(__name__)


class WebBrowser:
    """
    Web browsing capabilities for the AI
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.last_request_time = 0
        self.rate_limit_delay = 1.0  # Seconds between requests
        
    def _rate_limit(self):
        """Enforce rate limiting"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self.last_request_time = time.time()
    
    def search(self, query: str, max_results: int = 5) -> Dict:
        """
        Search the web using DuckDuckGo
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Dict with search results
        """
        try:
            self._rate_limit()
            
            # Use DuckDuckGo HTML (no API key needed)
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            
            logger.info(f"🔍 Searching for: {query}")
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            result_divs = soup.find_all('div', class_='result')[:max_results]
            
            for div in result_divs:
                try:
                    title_elem = div.find('a', class_='result__a')
                    snippet_elem = div.find('a', class_='result__snippet')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        url = title_elem.get('href', '')
                        
                        # Extract actual URL from DuckDuckGo redirect
                        from urllib.parse import parse_qs, unquote
                        if 'uddg=' in url:
                            # Parse redirect URL
                            parsed = urlparse(url)
                            params = parse_qs(parsed.query)
                            if 'uddg' in params:
                                url = unquote(params['uddg'][0])
                        
                        # Fix relative URLs
                        if url.startswith('//'):
                            url = 'https:' + url
                        elif not url.startswith('http'):
                            url = 'https://duckduckgo.com' + url
                        
                        snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                        
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet
                        })
                except Exception as e:
                    logger.debug(f"Error parsing result: {e}")
                    continue
            
            logger.info(f"✓ Found {len(results)} results")
            
            return {
                'success': True,
                'query': query,
                'results': results,
                'count': len(results)
            }
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'query': query,
                'results': []
            }
    
    def fetch_page(self, url: str, max_length: int = 5000) -> Dict:
        """
        Fetch and extract text content from a webpage
        
        Args:
            url: URL to fetch
            max_length: Maximum text length to return
            
        Returns:
            Dict with page content
        """
        try:
            self._rate_limit()
            
            logger.info(f"📄 Fetching: {url}")
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extract title
            title = soup.title.string if soup.title else "No title"
            
            # Extract main content
            # Try to find main content areas
            main_content = None
            for tag in ['article', 'main', 'div[role="main"]', '.content', '#content']:
                main_content = soup.select_one(tag)
                if main_content:
                    break
            
            if not main_content:
                main_content = soup.body
            
            if not main_content:
                main_content = soup
            
            # Get text
            text = main_content.get_text(separator='\n', strip=True)
            
            # Clean up text
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = '\n'.join(lines)
            
            # Truncate if too long
            if len(text) > max_length:
                text = text[:max_length] + f"\n\n[...content truncated, total length: {len(text)} chars]"
            
            logger.info(f"✓ Fetched {len(text)} characters")
            
            return {
                'success': True,
                'url': url,
                'title': title,
                'content': text,
                'length': len(text)
            }
            
        except Exception as e:
            logger.error(f"Fetch failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'url': url
            }
    
    def search_and_read(self, query: str, num_pages: int = 3) -> Dict:
        """
        Search and read top results
        
        Args:
            query: Search query
            num_pages: Number of pages to read
            
        Returns:
            Dict with search results and page contents
        """
        try:
            # Search first
            search_results = self.search(query, max_results=num_pages)
            
            if not search_results['success']:
                return search_results
            
            # Read top results
            pages = []
            for result in search_results['results'][:num_pages]:
                page_content = self.fetch_page(result['url'], max_length=3000)
                
                if page_content['success']:
                    pages.append({
                        'title': result['title'],
                        'url': result['url'],
                        'snippet': result['snippet'],
                        'content': page_content['content']
                    })
                    
                    # Brief delay between pages
                    time.sleep(0.5)
            
            logger.info(f"✓ Read {len(pages)} pages")
            
            return {
                'success': True,
                'query': query,
                'pages': pages,
                'count': len(pages)
            }
            
        except Exception as e:
            logger.error(f"Search and read failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'query': query
            }
    
    def quick_answer(self, question: str) -> Dict:
        """
        Get a quick answer to a question by searching and reading
        
        Args:
            question: Question to answer
            
        Returns:
            Dict with answer information
        """
        try:
            logger.info(f"❓ Getting answer for: {question}")
            
            # Search and read top 2 results
            result = self.search_and_read(question, num_pages=2)
            
            if not result['success']:
                return result
            
            # Combine information from pages
            combined_info = []
            for page in result['pages']:
                combined_info.append(f"**{page['title']}**\n{page['snippet']}\n\n{page['content'][:1000]}...")
            
            answer_text = "\n\n---\n\n".join(combined_info)
            
            return {
                'success': True,
                'question': question,
                'answer': answer_text,
                'sources': [{'title': p['title'], 'url': p['url']} for p in result['pages']]
            }
            
        except Exception as e:
            logger.error(f"Quick answer failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'question': question
            }
    
    def check_url_valid(self, url: str) -> bool:
        """Check if URL is valid and accessible"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False


# Test function
def test_web_browser():
    """Test the web browser"""
    browser = WebBrowser()
    
    print("=" * 60)
    print("WEB BROWSER TEST")
    print("=" * 60)
    
    # Test search
    print("\n1. Testing search...")
    result = browser.search("Python programming", max_results=3)
    if result['success']:
        print(f"✓ Found {result['count']} results")
        for i, r in enumerate(result['results'], 1):
            print(f"  {i}. {r['title']}")
            print(f"     {r['url']}")
    else:
        print(f"✗ Search failed: {result.get('error')}")
    
    # Test fetch
    print("\n2. Testing page fetch...")
    if result['success'] and result['results']:
        url = result['results'][0]['url']
        page = browser.fetch_page(url)
        if page['success']:
            print(f"✓ Fetched: {page['title']}")
            print(f"  Content length: {page['length']} chars")
            print(f"  Preview: {page['content'][:200]}...")
        else:
            print(f"✗ Fetch failed: {page.get('error')}")
    
    # Test quick answer
    print("\n3. Testing quick answer...")
    answer = browser.quick_answer("What is machine learning?")
    if answer['success']:
        print(f"✓ Got answer from {len(answer['sources'])} sources")
        print(f"  Preview: {answer['answer'][:300]}...")
    else:
        print(f"✗ Answer failed: {answer.get('error')}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    test_web_browser()
