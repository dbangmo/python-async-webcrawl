import requests
import asyncio
import aiohttp

from bs4 import BeautifulSoup
from urllib.parse import urlparse
from urllib.parse import urljoin


def normalize_url(url):
    parsed_url = urlparse(url)
    # Combine the domain and the path
    full_path = f"{parsed_url.netloc}{parsed_url.path}".lower()
    
    # Remove trailing slashes
    if len(full_path) > 0 and full_path[-1] == "/":
        return full_path[:-1]
    return full_path

#assignment on extracting
def get_heading_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    # Try to find h1 first
    heading = soup.find('h1')
    # If h1 is None, try h2
    if heading is None:
        heading = soup.find('h2')
    
    # Return the text if found, otherwise empty string
    return heading.get_text() if heading else ""

def get_first_paragraph_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    p_tag = soup.find('p')
    return p_tag.get_text() if p_tag else ""

def get_urls_from_html(html, base_url):
    urls = []
    soup = BeautifulSoup(html, 'html.parser')
    # find_all returns a list of all <a> tags
    for anchor in soup.find_all('a'):
        href = anchor.get('href')
        if href:
            # urljoin handles absolute vs relative logic
            resolved_url = urljoin(base_url, href)
            urls.append(resolved_url)
    return urls

def get_images_from_html(html, base_url):
    images = []
    soup = BeautifulSoup(html, 'html.parser')
    # img tags use 'src' instead of 'href'
    for img in soup.find_all('img'):
        src = img.get('src')
        if src:
            resolved_url = urljoin(base_url, src)
            images.append(resolved_url)
    return images

def extract_page_data(html, page_url):
    # Use the functions you've already built!
    return {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url)
    } 

def get_html(url):
    try:
        # 1. Set the User-Agent and fetch the URL
        response = requests.get(
            url, 
            headers={"User-Agent": "BootCrawler/1.0"},
            timeout=10 # Good practice to add a timeout so it doesn't hang forever
        )

        # 2. Check for 400+ status codes
        # raise_for_status() is a helper that raises an exception for 4xx or 5xx codes
        response.raise_for_status()

        # Use "in" to be flexible with character sets (e.g., text/html; charset=utf-8)
        if "text/html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError(f"Expected HTML, got {response.headers.get('Content-Type')}")

        return response.text
    except Exception as e:
        # If the course test is looking for specific output, 
        # make sure you aren't suppressing the error.
        raise e

        # 3. Check if the content is actually HTML
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            raise ValueError(f"Expected HTML but got {content_type}")

        # 4. Return the HTML string
        return response.text

    except Exception as e:
        # Re-raise the error so the caller knows something went wrong
        raise Exception(f"Failed to fetch {url}: {e}")
    

#had def crawl_page here.  Replaced with Async below
    
    
    

#add modification for max_pages
class AsyncCrawler:
    def __init__(self, base_url, max_concurrency=5, max_pages=10):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.max_pages=max_pages
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        #new safety fields for max pages
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()
        self.pages_visited=0
        self.pages_started = set()
        self.pages_finished = 0

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, current_url):
        normalized = normalize_url(current_url)
        async with self.lock:
            if self.should_stop:
                return False
            
            # Check if ALREADY in dictionary (fully crawled)
            if normalized in self.page_data:
                return False
            
            # If we've already reached the limit of allowed STARTING pages
            if len(self.pages_started) >= self.max_pages:
                return False
            
            # Mark it as started
            self.pages_started.add(normalized)
            return True
            
            # Check limit
            # Use a counter for 'Intent to crawl' so we hit exactly 25
        if self.pages_visited >= self.max_pages:
            self.should_stop = True
            print("Reached maximum number of pages to crawl.")
            for task in self.all_tasks:
                if not task.done():
                    task.cancel()
            return False
        
        # Increment immediately so other tasks see we've taken a "slot"
        self.pages_visited += 1
        return True
               
    async def get_html(self, url):
        headers = {"User-Agent": "BootCrawler/1.0"}
        try:
            async with self.session.get(url, headers=headers, timeout=10) as response:
                if response.status >= 400:
                    return None
                
                content_type = response.headers.get("Content-Type", "")
                if "text/html" not in content_type:
                    return None
                
                return await response.text()
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
        
    async def crawl_page(self, current_url):
        if self.should_stop:
            return

        if urlparse(current_url).netloc != self.base_domain:
            return

        
        if not await self.add_page_visit(current_url):
            return

        async with self.semaphore:
            print(f"Crawling: {current_url}")
            html = await self.get_html(current_url)
        
        if html is None or self.should_stop:
            return

        data = extract_page_data(html, current_url)

        async with self.lock:
            normalized = normalize_url(current_url)
            self.page_data[normalized] = data
            self.pages_finished += 1
        
            # NOW check if we've reached the limit of FINISHED pages
            if self.pages_finished >= self.max_pages:
                self.should_stop = True
                # Cancel other pending tasks so we stop immediately
                for task in self.all_tasks:
                    if not task.done():
                        task.cancel()

        local_tasks = []
        for link in data["outgoing_links"]:
            if self.should_stop:
                break
            
            # Create the task and track it
            task = asyncio.create_task(self.crawl_page(link))
            self.all_tasks.add(task)
            
            # Track it locally (to wait for it right here)
            local_tasks.append(task)

        # THE CRITICAL PART: Wait for the children of THIS page to finish
        if local_tasks:
            try:
                # This line keeps this function 'alive' until sub-pages are done
                await asyncio.gather(*local_tasks, return_exceptions=True)
            finally:
                # Cleanup the global set
                for task in local_tasks:
                    self.all_tasks.discard(task)


    async def crawl(self):
        await self.crawl_page(self.base_url)
        # We use return_exceptions=True so that if we cancelled tasks, 
        # gather doesn't crash our whole program.
        if self.all_tasks:
            await asyncio.gather(*self.all_tasks, return_exceptions=True)
        return self.page_data
    
 # In crawl.py or main.py    Putting it here in crawl.py also add max pages
async def crawl_site_async(base_url, max_concurrency, max_pages):
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl()
        
