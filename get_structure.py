import requests
from bs4 import BeautifulSoup
import json
import time


class StructureGenerator:
    def __init__(self, topic_file):
        with open(topic_file, 'r') as f:
            self.topics = json.load(f)['topics']

        # Human-like session setup
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })

    def get_families(self, topic_url):
        try:
            # Adding a small delay before the request to avoid rapid-fire triggers
            time.sleep(2)
            response = self.session.get(topic_url, timeout=20)

            if response.status_code != 200:
                print(f"      Blocked? Status Code: {response.status_code}")
                return []

            soup = BeautifulSoup(response.content, 'html.parser')
            families = []
            seen_urls = set()

            # Target all anchor tags that might be product families
            # Looking for links inside h3 or links that contain "som", "sbc", or product names
            all_links = soup.find_all('a', href=True)

            for link in all_links:
                url = link['href']
                name = link.get_text(strip=True)

                # Filter logic:
                # 1. Links must be from solid-run.com
                # 2. Must not be social media or common nav items
                if "solid-run.com" in url and name:
                    # Clean the URL
                    full_url = url.split('?')[0].split('#')[0]

                    # Ignore non-product paths
                    blacklist = ['/contact', '/about', '/privacy',
                                 '/blog', '/careers', '/partners', '/shop']
                    if any(word in full_url.lower() for word in blacklist):
                        continue

                    if full_url not in seen_urls and len(name) > 3:
                        # Check if the link is inside an H3 or has a specific class (optional but safer)
                        families.append({
                            "family_name": name,
                            "url": full_url
                        })
                        seen_urls.add(full_url)

            return families
        except Exception as e:
            print(f"      Error: {e}")
            return []

    def build(self):
        full_structure = []
        for topic in self.topics:
            print(f"Scanning {topic['name']}...")
            families = self.get_families(topic['url'])

            # If still 0, we'll try an alternate selector approach
            print(f"Found {len(families)} links.")

            full_structure.append({
                "category": topic['name'],
                "families": families
            })

        with open('full_structure.json', 'w') as f:
            json.dump(full_structure, f, indent=4)
        print("\nStructure built. Check full_structure.json now.")


if __name__ == "__main__":
    generator = StructureGenerator('topic_structure.json')
    generator.build()
