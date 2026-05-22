import sys
import requests
from bs4 import BeautifulSoup
import csv
import time

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Referer": "https://google.com/",
}


def main():
    if len(sys.argv) > 1:
        keyword = sys.argv[1]
        pages_str = sys.argv[2] if len(sys.argv) > 2 else "1"
    else:
        keyword = input("Enter keyword to search for: ")
        pages_str = input("Enter number of pages to scrape (default is 1): ")
        if not pages_str:
            pages_str = "1"

    try:
        pages_to_scrape = int(pages_str)
        if pages_to_scrape < 1:
            print("Number of pages must be at least 1.")
            return
    except ValueError:
        print("Invalid number of pages. Please enter an integer.")
        return

    all_results = []
    base_url = "https://www.nairaland.com/techmarket"

    for i in range(pages_to_scrape):
        if i == 0:
            url = base_url
        else:
            url = f"{base_url}/{i}"  # Page 1 is /techmarket/1, page 2 is /techmarket/2, etc.

        print(f"Fetching {url} (Page {i+1}/{pages_to_scrape})...")
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching page {url}: {e}")
            # Continue to the next page if there's an error
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        # Nairaland posts are in <td> tags with ids like 'top1234567'
        for td in soup.find_all("td", id=lambda x: x and x.startswith("top")):
            # The title and link are inside a <b> tag
            b_tag = td.find("b")
            if not b_tag:
                continue

            a_tag = b_tag.find("a")
            if not a_tag:
                continue

            title: str = a_tag.get_text().strip()
            link: str = a_tag["href"]

            # Case-insensitive search
            if keyword.lower() in title.lower():
                # Convert relative links to absolute
                full_link: str = (
                    link
                    if link.startswith("http")
                    else f"https://www.nairaland.com{link}"
                )
                all_results.append([title, full_link])

        # Add a small delay between requests to avoid overwhelming the server
        time.sleep(1)

    if all_results:
        output_file = (
            f"Nairaland_search_for_{keyword}_across_{pages_to_scrape}_pages.csv"
        )
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Title", "Link"])
            writer.writerows(all_results)
        print(
            f"Success! Found {len(all_results)} results containing '{keyword}' across {pages_to_scrape} pages."
        )
        print(f"Results saved to {output_file}")
    else:
        print(f"No posts found containing '{keyword}' across {pages_to_scrape} pages.")


if __name__ == "__main__":
    main()
