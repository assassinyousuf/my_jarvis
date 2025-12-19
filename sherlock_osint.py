"""
Sherlock OSINT Integration
Search for usernames across social networks
"""

import logging
import json
from typing import Dict, List
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

class SherlockOSINT:
    """Wrapper for Sherlock username search tool"""
    
    def __init__(self):
        self.available = self._check_availability()
        if self.available:
            logger.info("✓ Sherlock OSINT tool available")
        else:
            logger.warning("⚠️ Sherlock not available")
    
    def _check_availability(self) -> bool:
        """Check if sherlock is available"""
        try:
            # Try importing sherlock module
            import sherlock_project
            return True
        except ImportError:
            try:
                # Alternative import path
                from sherlock_project import sherlock
                return True
            except ImportError:
                return False
    
    def search_username(self, username: str, timeout: int = 30) -> Dict:
        """
        Search for username across social networks
        
        Args:
            username: Username to search for
            timeout: Timeout per site in seconds
            
        Returns:
            Dict with results
        """
        if not self.available:
            return {
                "success": False,
                "error": "Sherlock not installed. Install with: pip install sherlock-project"
            }
        
        try:
            logger.info(f"🔍 Searching for username: {username}")
            
            # Import and use sherlock
            try:
                from sherlock_project import sherlock as sh_module
                from sherlock_project.sherlock import main as sherlock_main
            except ImportError:
                from sherlock import sherlock as sh_module
                from sherlock.sherlock import main as sherlock_main
            
            # Create temp file for results
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp:
                temp_path = temp.name
            
            # Run sherlock search using the actual CLI arguments
            import sys
            old_argv = sys.argv
            try:
                sys.argv = ['sherlock', username, '--timeout', str(timeout), '--output', temp_path, '--quiet']
                results = sh_module.sherlock(
                    username,
                    timeout=timeout,
                    output=temp_path,
                    folderoutput=None,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    proxy=None,
                    print_all=False,
                    print_found=True,
                    no_color=True,
                    browse=False,
                    local=False
                )
            finally:
                sys.argv = old_argv
            
            # Parse results
            found_sites = []
            for site_name, site_data in results.items():
                if site_data.get('status'):
                    found_sites.append({
                        'site': site_name,
                        'url': site_data.get('url_user', ''),
                        'status': 'Found'
                    })
            
            # Read detailed output
            try:
                with open(temp_path, 'r', encoding='utf-8') as f:
                    detailed_output = f.read()
                Path(temp_path).unlink(missing_ok=True)
            except:
                detailed_output = ""
            
            if found_sites:
                logger.info(f"✓ Found {len(found_sites)} profiles for '{username}'")
                return {
                    "success": True,
                    "username": username,
                    "found_count": len(found_sites),
                    "profiles": found_sites[:20],  # Limit to top 20
                    "detailed_output": detailed_output
                }
            else:
                logger.info(f"No profiles found for '{username}'")
                return {
                    "success": True,
                    "username": username,
                    "found_count": 0,
                    "profiles": [],
                    "message": f"No profiles found for username '{username}'"
                }
        
        except Exception as e:
            logger.error(f"Sherlock search error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def format_results(self, results: Dict) -> str:
        """Format search results for display"""
        if not results.get("success"):
            return f"❌ Search failed: {results.get('error', 'Unknown error')}"
        
        username = results.get("username", "")
        profiles = results.get("profiles", [])
        found_count = results.get("found_count", 0)
        
        if found_count == 0:
            return f"🔍 No profiles found for username **{username}**\n\nThe username might not exist or is not registered on popular platforms."
        
        # Create formatted output
        output = [
            f"🔍 **OSINT Search Results for: {username}**",
            f"\n✓ Found **{found_count}** profiles:\n"
        ]
        
        # Group by category if possible
        social_media = []
        professional = []
        other = []
        
        for profile in profiles:
            site = profile['site']
            url = profile['url']
            
            # Categorize
            if any(x in site.lower() for x in ['twitter', 'instagram', 'facebook', 'tiktok', 'snapchat', 'reddit']):
                social_media.append(f"  🔗 [{site}]({url})")
            elif any(x in site.lower() for x in ['github', 'linkedin', 'stackoverflow', 'medium']):
                professional.append(f"  🔗 [{site}]({url})")
            else:
                other.append(f"  🔗 [{site}]({url})")
        
        if social_media:
            output.append("\n📱 **Social Media:**")
            output.extend(social_media[:8])
        
        if professional:
            output.append("\n\n💼 **Professional:**")
            output.extend(professional[:8])
        
        if other:
            output.append("\n\n🌐 **Other Platforms:**")
            output.extend(other[:8])
        
        if found_count > 20:
            output.append(f"\n\n_...and {found_count - 20} more profiles_")
        
        return "\n".join(output)


# Global instance
sherlock_osint = SherlockOSINT()


if __name__ == "__main__":
    # Test
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) > 1:
        username = sys.argv[1]
    else:
        username = "test_user_12345"
    
    print(f"\n{'='*60}")
    print(f"SHERLOCK OSINT TEST - Searching for: {username}")
    print(f"{'='*60}\n")
    
    results = sherlock_osint.search_username(username)
    formatted = sherlock_osint.format_results(results)
    
    print(formatted)
    print(f"\n{'='*60}\n")
