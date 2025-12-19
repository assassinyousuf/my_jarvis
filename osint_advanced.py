"""
Advanced OSINT Module
Combines multiple search methods for comprehensive people search
"""

import logging
import re
from typing import Dict, List
from sherlock_osint import sherlock_osint
from web_browser import WebBrowser

logger = logging.getLogger(__name__)

class AdvancedOSINT:
    """Advanced OSINT search combining multiple techniques"""
    
    def __init__(self):
        self.web_browser = WebBrowser()
        logger.info("Advanced OSINT initialized")
    
    def search_person(self, query: str) -> Dict:
        """
        Comprehensive search for a person by name or username
        
        Args:
            query: Name or username to search
            
        Returns:
            Dict with comprehensive results
        """
        try:
            logger.info(f"🔍 Advanced OSINT search for: {query}")
            
            # Determine if it's a username or real name
            is_username = self._is_username(query)
            
            results = {
                "query": query,
                "type": "username" if is_username else "name",
                "sherlock_results": None,
                "web_results": None,
                "social_profiles": [],
                "found_count": 0
            }
            
            # 1. If it looks like a username, use Sherlock
            if is_username and sherlock_osint and sherlock_osint.available:
                logger.info(f"→ Running Sherlock search for username: {query}")
                sherlock_results = sherlock_osint.search_username(query, timeout=20)
                if sherlock_results.get("success"):
                    results["sherlock_results"] = sherlock_results
                    results["social_profiles"].extend(sherlock_results.get("profiles", []))
                    results["found_count"] += sherlock_results.get("found_count", 0)
            
            # 2. Web search for additional context
            logger.info(f"→ Running web search for: {query}")
            web_search = self.web_browser.search(query + " social media profile")
            
            if web_search.get("success"):
                results["web_results"] = web_search
                
                # Extract social media links from web results
                for result in web_search.get("results", [])[:5]:
                    url = result.get("url", "")
                    title = result.get("title", "")
                    
                    # Check if it's a social media profile
                    social_sites = {
                        "twitter.com": "Twitter/X",
                        "instagram.com": "Instagram", 
                        "facebook.com": "Facebook",
                        "linkedin.com": "LinkedIn",
                        "github.com": "GitHub",
                        "youtube.com": "YouTube",
                        "tiktok.com": "TikTok",
                        "reddit.com": "Reddit"
                    }
                    
                    for domain, platform in social_sites.items():
                        if domain in url and query.lower() in url.lower():
                            results["social_profiles"].append({
                                "site": platform,
                                "url": url,
                                "status": "Found via web search",
                                "title": title
                            })
                            results["found_count"] += 1
                            break
            
            # 3. Search for email patterns (if query looks like it could be part of email)
            if "@" not in query and len(query) > 3:
                email_search = self.web_browser.search(f'"{query}" email contact')
                if email_search.get("success"):
                    # Look for email patterns in results
                    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                    for result in email_search.get("results", [])[:3]:
                        snippet = result.get("snippet", "")
                        emails = re.findall(email_pattern, snippet)
                        if emails:
                            results["emails_found"] = list(set(emails))[:3]
            
            return {
                "success": True,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Advanced OSINT error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _is_username(self, query: str) -> bool:
        """Determine if query is likely a username vs real name"""
        # Usernames typically:
        # - Have no spaces
        # - May have underscores or numbers
        # - Are shorter
        # - Don't start with capital letters (usually)
        
        if " " in query:
            return False  # Real names have spaces
        
        if "_" in query or any(c.isdigit() for c in query):
            return True  # Likely username
        
        if query.islower() or query.isupper():
            return True  # All lowercase/uppercase = username style
        
        return len(query) < 20  # Short strings more likely usernames
    
    def format_results(self, search_results: Dict) -> str:
        """Format comprehensive search results"""
        if not search_results.get("success"):
            return f"❌ Search failed: {search_results.get('error', 'Unknown error')}"
        
        results = search_results.get("results", {})
        query = results.get("query", "")
        search_type = results.get("type", "unknown")
        found_count = results.get("found_count", 0)
        
        if found_count == 0:
            return (
                f"🔍 **OSINT Search Results for: {query}**\n\n"
                f"❌ No profiles found.\n\n"
                f"This person/username may not have public social media presence, "
                f"or may use different variations of their name."
            )
        
        # Build formatted output
        output = [
            f"🔍 **OSINT Search Results for: {query}**",
            f"📊 Search Type: {'Username' if search_type == 'username' else 'Name'}",
            f"✅ Found **{found_count}** potential matches:\n"
        ]
        
        # Social profiles
        profiles = results.get("social_profiles", [])
        if profiles:
            # Remove duplicates
            seen_urls = set()
            unique_profiles = []
            for p in profiles:
                url = p.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    unique_profiles.append(p)
            
            # Categorize
            social_media = []
            professional = []
            other = []
            
            for profile in unique_profiles[:15]:  # Limit to 15
                site = profile.get("site", "")
                url = profile.get("url", "")
                title = profile.get("title", "")
                
                display = f"  🔗 **{site}**: {url}"
                if title and title != site:
                    display = f"  🔗 **{site}**: [{title[:50]}]({url})"
                
                if any(x in site.lower() for x in ['twitter', 'instagram', 'facebook', 'tiktok', 'snapchat', 'reddit']):
                    social_media.append(display)
                elif any(x in site.lower() for x in ['github', 'linkedin', 'stackoverflow', 'medium']):
                    professional.append(display)
                else:
                    other.append(display)
            
            if social_media:
                output.append("\n📱 **Social Media:**")
                output.extend(social_media)
            
            if professional:
                output.append("\n\n💼 **Professional Platforms:**")
                output.extend(professional)
            
            if other:
                output.append("\n\n🌐 **Other Platforms:**")
                output.extend(other)
        
        # Email addresses found
        emails = results.get("emails_found", [])
        if emails:
            output.append("\n\n📧 **Potential Email Addresses:**")
            for email in emails[:3]:
                output.append(f"  • {email}")
        
        # Sherlock specific info
        sherlock_results = results.get("sherlock_results", {})
        if sherlock_results and sherlock_results.get("found_count", 0) > 0:
            output.append(f"\n\n_Sherlock OSINT found {sherlock_results['found_count']} username matches_")
        
        output.append("\n\n⚠️ **Disclaimer**: Verify information independently. Results may include false positives.")
        
        return "\n".join(output)


# Global instance
advanced_osint = AdvancedOSINT()


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    
    query = sys.argv[1] if len(sys.argv) > 1 else "test_user"
    
    print(f"\n{'='*70}")
    print(f"ADVANCED OSINT SEARCH - Query: {query}")
    print(f"{'='*70}\n")
    
    results = advanced_osint.search_person(query)
    formatted = advanced_osint.format_results(results)
    
    print(formatted)
    print(f"\n{'='*70}\n")
