#for analysis and design of algorithms by Julius Kruger 
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque
import time

class WebCrawler:
    def __init__(self, start_url, max_pages=20, delay=1): #max_pages and delay are random variable 
        self.start_url = start_url
        self.max_pages = max_pages
        self.delay = delay  # Be polite - delay between requests
        self.visited = set() # set data type, unsorted, does not allow duplicates – perfect for tracking visited sites
        self.domain = urlparse(start_url).netloc #urlparse breaks down the url, netloc extracts the network location (domain and host)

    def is_valid_url(self, url):
        #check if url is valid and in the same domain (remain on the same domain)
        parsed = urlparse(url) # assign broken down url to a variable 
        return bool(parsed.netloc) and bool(parsed.scheme) and parsed.netloc == self.domain #checks if all necessary parts are actually there. bools convert the output - if none - false, if output there its true, which is the wanted state
        # is netloc there yes/no is scheme there (http/https etc) yes/no , does the domain match the inital domain yes/no

    def get_links(self, url, html):
        # get all the links from a page 
        soup = BeautifulSoup(html, 'html.parser') # beautifulsoup is a py library to extract html xml data | turns raw html string into searchable tree
        links = set() # set to assure links are unique
        for anchor in soup.find_all('a', href=True): # finds all <a> tags in which href=trure | a tags are anchor tags in html and href is their reference link
            full_url = urljoin(url, anchor['href']) #makes absolute links
            full_url = full_url.split('#')[0] #strips url fragments (#section) to avoid crawling the same part 
            if self.is_valid_url(full_url): #calls valid funvtion to check if url meets criteria 
                links.add(full_url) #absolute (+ valid) urls added to the set 
        return links

    def crawl(self):
        #use bfs 
        queue = deque([self.start_url]) #deque used for bfs
        results = []

        while queue and len(self.visited) < self.max_pages: #checks for how many urls are crawled (given there are more availanle in the domain)
            url = queue.popleft() #oldest added page is looked at girs 

            if url in self.visited: #if the url has already been crawled this loop iteration will be skipped 
                continue

            try:
                print(f"Crawling: {url}")
                response = requests.get(url, timeout=5, headers={ #http get request to get the html
                    'User-Agent': 'Mozilla/5.0 (compatible; SimpleCrawler/1.0)' #act like im the browser cause py calls 
                })

                if response.status_code == 200: #successful http response 
                    self.visited.add(url) #add url to the set of visited urls
                    soup = BeautifulSoup(response.text, 'html.parser') #scraps the data to look for title
                    title = soup.title.string.strip() if soup.title else "No title" #strip the page header if there 
                    #its arbitrary what I parse, could have also been something else instead of header
                    results.append({'url': url, 'title': title}) #save url with header to the results

                    #add new links to the queue
                    new_links = self.get_links(url, response.text) #call get links function
                    for link in new_links: #all newly added links are checked if they have been parsed already 
                        if link not in self.visited:
                            queue.append(link) #add all not already parsed links

                time.sleep(self.delay) #avoid overloading a server and reduces risk for getting banned

            except requests.RequestException as e: # catches failed tries from "try" and prints the error message from the url 
                print(f"Error crawling {url}: {e}")

        return results


if __name__ == "__main__":
    crawler = WebCrawler("https://example.com", max_pages=10, delay=1) #delay in s 
    pages = crawler.crawl()

    print(f"\n--- Found {len(pages)} pages ---")
    for page in pages:
        print(f"{page['title']}\n  {page['url']}\n")