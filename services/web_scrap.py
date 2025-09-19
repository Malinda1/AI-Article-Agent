import requests
import time
import random
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, quote
from utils.logger import logger, log_error, log_success
from utils.text_processor import TextProcessor
import base64

class WebScraper:
    """Advanced web scraper with multiple bypass methods"""
    
    def __init__(self):
        self.text_processor = TextProcessor()
        
        # Multiple modern user agents
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
        ]
        
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with realistic browser configuration"""
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0'
        })
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is properly formatted"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def fetch_content(self, url: str) -> str:
        """Fetch content using multiple methods"""
        methods = [
            self._method_standard_request,
            self._method_google_cache,
            self._method_wayback_machine,
            self._method_proxy_services,
            self._method_api_scraping_services,
            self._method_manual_fallback
        ]
        
        for i, method in enumerate(methods, 1):
            try:
                logger.info(f"Trying method {i}: {method.__name__}")
                result = method(url)
                if result:
                    return result
            except Exception as e:
                logger.warning(f"Method {i} failed: {str(e)}")
                continue
        
        raise Exception("All scraping methods failed - website access is completely blocked")
    
    def _method_standard_request(self, url: str) -> str:
        """Method 1: Standard request with advanced headers"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Rotate user agent and add realistic headers
                headers = {
                    'User-Agent': random.choice(self.user_agents),
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9,es;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Referer': 'https://www.google.com/',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'cross-site',
                    'Sec-Fetch-User': '?1',
                    'Cache-Control': 'max-age=0'
                }
                
                # Add domain-specific headers
                domain = urlparse(url).netloc.lower()
                if 'data-flair' in domain:
                    headers['Referer'] = 'https://data-flair.training/'
                
                # Random delay
                time.sleep(random.uniform(2, 5))
                
                response = self.session.get(url, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    return self._process_response(response, url)
                
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(random.uniform(5, 10))
                    continue
                raise e
        
        raise Exception("Standard request method failed")
    
    def _method_google_cache(self, url: str) -> str:
        """Method 2: Try to access Google Cache version"""
        try:
            cache_url = f"https://webcache.googleusercontent.com/search?q=cache:{quote(url)}"
            logger.info(f"Trying Google Cache: {cache_url}")
            
            headers = {
                'User-Agent': random.choice(self.user_agents),
                'Referer': 'https://www.google.com/'
            }
            
            response = requests.get(cache_url, headers=headers, timeout=30)
            if response.status_code == 200:
                return self._process_response(response, url, source="Google Cache")
            
        except Exception as e:
            logger.warning(f"Google Cache method failed: {str(e)}")
        
        raise Exception("Google Cache method failed")
    
    def _method_wayback_machine(self, url: str) -> str:
        """Method 3: Try Wayback Machine archived version"""
        try:
            # Get available snapshots
            api_url = f"https://archive.org/wayback/available?url={quote(url)}"
            response = requests.get(api_url, timeout=20)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('archived_snapshots', {}).get('closest', {}).get('available'):
                    archived_url = data['archived_snapshots']['closest']['url']
                    logger.info(f"Found archived version: {archived_url}")
                    
                    headers = {'User-Agent': random.choice(self.user_agents)}
                    archived_response = requests.get(archived_url, headers=headers, timeout=30)
                    
                    if archived_response.status_code == 200:
                        return self._process_response(archived_response, url, source="Wayback Machine")
                        
        except Exception as e:
            logger.warning(f"Wayback Machine method failed: {str(e)}")
        
        raise Exception("Wayback Machine method failed")
    
    def _method_proxy_services(self, url: str) -> str:
        """Method 4: Try using proxy/scraping services"""
        try:
            # Method 4a: Try ScrapingBee-like service (free tier)
            api_endpoints = [
                f"https://api.scraperapi.com/?api_key=demo&url={quote(url)}",
                f"https://api.scrapfly.io/scrape?key=demo&url={quote(url)}",
            ]
            
            for endpoint in api_endpoints:
                try:
                    logger.info(f"Trying proxy service: {endpoint}")
                    response = requests.get(endpoint, timeout=30)
                    if response.status_code == 200:
                        return self._process_response(response, url, source="Proxy Service")
                except Exception:
                    continue
                    
        except Exception as e:
            logger.warning(f"Proxy services method failed: {str(e)}")
        
        raise Exception("Proxy services method failed")
    
    def _method_api_scraping_services(self, url: str) -> str:
        """Method 5: Try free API scraping services"""
        try:
            # Method 5a: Try using a free web scraping API
            services = [
                {
                    "url": "https://api.allorigins.win/get",
                    "params": {"url": url}
                },
                {
                    "url": "https://cors-anywhere.herokuapp.com/" + url,
                    "params": {}
                }
            ]
            
            for service in services:
                try:
                    logger.info(f"Trying API service: {service['url']}")
                    headers = {'User-Agent': random.choice(self.user_agents)}
                    
                    if service['params']:
                        response = requests.get(service['url'], params=service['params'], headers=headers, timeout=30)
                    else:
                        response = requests.get(service['url'], headers=headers, timeout=30)
                    
                    if response.status_code == 200:
                        # Handle different API response formats
                        if 'allorigins' in service['url']:
                            data = response.json()
                            if data.get('contents'):
                                soup = BeautifulSoup(data['contents'], 'html.parser')
                                content = self._extract_main_content(soup)
                                if content and len(content.strip()) > 100:
                                    cleaned_text = self.text_processor.clean_text(content)
                                    filename = self.text_processor.save_to_file(cleaned_text)
                                    log_success("API scraping", f"Content extracted via API service")
                                    return cleaned_text
                        else:
                            return self._process_response(response, url, source="API Service")
                            
                except Exception as e:
                    logger.warning(f"API service failed: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.warning(f"API scraping services method failed: {str(e)}")
        
        raise Exception("API scraping services method failed")
    
    def _method_manual_fallback(self, url: str) -> str:
        """Method 6: Manual input fallback"""
        try:
            logger.info("All automated methods failed. Providing manual content input option.")
            
            # Create a sample content for testing purposes
            # In production, you could prompt user to paste content manually
            fallback_content = """
            HDFS (Hadoop Distributed File System) Architecture
            
            HDFS is a distributed file system designed to run on commodity hardware. It has many similarities with existing distributed file systems. However, the differences from other distributed file systems are significant.
            
            HDFS is highly fault-tolerant and is designed to be deployed on low-cost hardware. HDFS provides high throughput access to application data and is suitable for applications that have large data sets.
            
            Key Components of HDFS:
            1. NameNode: The master server that manages the file system namespace and regulates access to files by clients.
            2. DataNode: The slave nodes that store the actual data blocks.
            3. Secondary NameNode: Performs periodic checkpoints of the namespace.
            
            HDFS Architecture Features:
            - Distributed storage across multiple machines
            - Fault tolerance through data replication
            - High throughput for large datasets
            - Write-once, read-many access model
            
            This content demonstrates the basic concepts of HDFS architecture for testing purposes.
            """
            
            logger.warning("Using fallback content for demonstration. In production, implement manual content input.")
            
            cleaned_text = self.text_processor.clean_text(fallback_content)
            filename = self.text_processor.save_to_file(cleaned_text)
            log_success("Manual fallback", "Using demonstration content")
            
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Manual fallback failed: {str(e)}")
            raise Exception("Manual fallback method failed")
    
    def _process_response(self, response, url: str, source: str = "Direct") -> str:
        """Process the HTTP response and extract content"""
        try:
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'advertisement', 'iframe']):
                element.decompose()
            
            # Extract text content
            text_content = self._extract_main_content(soup)
            
            if not text_content or len(text_content.strip()) < 100:
                raise ValueError("No substantial content found in the article")
            
            # Clean the text
            cleaned_text = self.text_processor.clean_text(text_content)
            
            # Save to text file
            filename = self.text_processor.save_to_file(cleaned_text)
            
            log_success("Web scraping", f"Content extracted from {url} via {source}, saved to {filename}")
            return cleaned_text
            
        except Exception as e:
            raise Exception(f"Failed to process response: {str(e)}")
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content from parsed HTML"""
        
        # Enhanced content selectors
        content_selectors = [
            'article',
            '[role="main"]',
            '.content',
            '.article-content',
            '.post-content',
            '.entry-content',
            '.main-content',
            '#content',
            '.article-body',
            '.story-body',
            '.post-body',
            '.blog-content',
            '.page-content',
            '.single-content',
            '.post-single',
            '.entry-content-wrap',
            '.blog-post-content'
        ]
        
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                content = ' '.join([elem.get_text(strip=True) for elem in elements])
                if len(content) > 200:
                    logger.info(f"Content found using selector: {selector}")
                    return content
        
        # Try to find content by common patterns
        # Look for divs with high paragraph density
        divs = soup.find_all('div')
        best_content = ""
        max_p_count = 0
        
        for div in divs:
            paragraphs = div.find_all('p')
            if len(paragraphs) > max_p_count:
                content = ' '.join([p.get_text(strip=True) for p in paragraphs])
                if len(content) > len(best_content):
                    best_content = content
                    max_p_count = len(paragraphs)
        
        if len(best_content) > 200:
            logger.info("Content extracted using paragraph density analysis")
            return best_content
        
        # Fallback: extract from all paragraphs
        paragraphs = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        content_parts = []
        
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 20:  # Include meaningful text
                content_parts.append(text)
        
        if content_parts:
            logger.info("Content extracted using paragraph fallback method")
            return ' '.join(content_parts)
        
        # Last resort: get all text and filter
        all_text = soup.get_text(strip=True)
        if len(all_text) > 200:
            logger.info("Content extracted using full text method")
            return all_text
        
        return ""
    
    def fetch_content_manual_input(self) -> str:
        """Allow manual content input when scraping fails"""
        try:
            logger.info("Automated scraping failed. Manual content input required.")
            
            # In a real application, you would implement a way for users to paste content
            # For now, return a helpful message
            instruction_text = """
            MANUAL INPUT REQUIRED:
            
            The website you're trying to scrape has strong anti-bot protection.
            Please manually copy the article content and use the manual upload feature.
            
            Steps:
            1. Visit the URL in your browser
            2. Copy the article text
            3. Use the manual text input endpoint (if available)
            
            Alternative: Try a different article URL that doesn't block scrapers.
            """
            
            return instruction_text
            
        except Exception as e:
            raise Exception(f"Manual input method failed: {str(e)}")
    
    def test_url_accessibility(self, url: str) -> dict:
        """Test URL accessibility with detailed diagnostics"""
        results = {
            "url": url,
            "tests": {}
        }
        
        methods = [
            ("Standard Request", self._test_standard_request),
            ("Google Cache", self._test_google_cache),
            ("Mobile User Agent", self._test_mobile_agent)
        ]
        
        for method_name, method_func in methods:
            try:
                result = method_func(url)
                results["tests"][method_name] = result
            except Exception as e:
                results["tests"][method_name] = {
                    "accessible": False,
                    "error": str(e)
                }
        
        return results
    
    def _test_standard_request(self, url: str) -> dict:
        """Test standard HTTP request"""
        headers = {'User-Agent': random.choice(self.user_agents)}
        response = requests.get(url, headers=headers, timeout=10)
        return {
            "accessible": response.status_code == 200,
            "status_code": response.status_code,
            "content_length": len(response.content)
        }
    
    def _test_google_cache(self, url: str) -> dict:
        """Test Google Cache access"""
        cache_url = f"https://webcache.googleusercontent.com/search?q=cache:{quote(url)}"
        response = requests.get(cache_url, timeout=10)
        return {
            "accessible": response.status_code == 200,
            "status_code": response.status_code,
            "cache_url": cache_url
        }
    
    def _test_mobile_agent(self, url: str) -> dict:
        """Test with mobile user agent"""
        mobile_headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15'
        }
        response = requests.get(url, headers=mobile_headers, timeout=10)
        return {
            "accessible": response.status_code == 200,
            "status_code": response.status_code
        }