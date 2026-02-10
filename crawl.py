import requests
from bs4 import BeautifulSoup
import json
import time


class SolidRunCrawler:
    def __init__(self, structure_file):
        with open(structure_file, 'r') as f:
            self.structure = json.load(f)

        # Consistent headers with get_structure.py to avoid detection
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        self.results = []

    def parse_product(self, product_url):
        """Extracts detailed data from a single product page."""
        try:
            # Random delay to look more human
            time.sleep(1.5)
            response = self.session.get(product_url, timeout=20)

            if response.status_code != 200:
                print(f"      [!] Failed to load page: {response.status_code}")
                return None

            soup = BeautifulSoup(response.content, 'html.parser')

            # Basic Product Info
            title = soup.find('h1')
            product_data = {
                "url": product_url,
                "title": title.get_text(strip=True) if title else "N/A",
                "description": "",
                "specs": {}
            }

            # Extracting Description (Targeting Elementor's text blocks)
            desc_elem = soup.select_one('.elementor-text-editor')
            if desc_elem:
                product_data["description"] = desc_elem.get_text(
                    " ", strip=True)

            # Advanced Spec Table Extraction
            # Solid-Run uses standard <table> tags for technical specs
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    if len(cols) >= 2:
                        # Clean key and value of extra whitespace/newlines
                        key = cols[0].get_text(
                            " ", strip=True).replace(":", "")
                        val = cols[1].get_text(" ", strip=True)
                        if key and val:
                            product_data["specs"][key] = val

            return product_data

        except Exception as e:
            print(f"      [!] Error parsing {product_url}: {e}")
            return None

    def run(self):
        total_families = sum(len(entry['families'])
                             for entry in self.structure)
        count = 0

        print(f"Starting crawl of {total_families} product families...\n")

        for entry in self.structure:
            category = entry['category']
            for family in entry['families']:
                count += 1
                name = family['family_name']
                url = family['url']

                print(f"[{count}/{total_families}] Crawling: {name}")

                product_info = self.parse_product(url)

                if product_info:
                    product_info['category'] = category
                    product_info['family'] = name
                    self.results.append(product_info)
                else:
                    print(f"      [?] No data extracted for {name}")

        # Final save
        with open('products_output.json', 'w') as f:
            json.dump(self.results, f, indent=4)

        print(f"\nSuccessfully crawled {len(self.results)} products.")
        print("Data saved to products_output.json")


if __name__ == "__main__":
    crawler = SolidRunCrawler('full_structure.json')
    crawler.run()
