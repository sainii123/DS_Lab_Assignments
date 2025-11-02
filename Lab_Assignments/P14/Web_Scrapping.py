 
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

base_url = "https://www.coursera.org/search"
params = {
    "query": "python",
    "page": 1
}

headers = {
    'User-Agent': 'Mozilla/5.0'
}

courses = []

# Loop through pages 1 to 15 (~20 courses per page)
for page in range(1, 16):
    print(f"Scraping page {page}...")
    params['page'] = page
    response = requests.get(base_url, params=params, headers=headers)

    if response.status_code != 200:
        print(f"Failed to load page {page}")
        continue

    soup = BeautifulSoup(response.text, 'html.parser')

    # Find all course cards
    course_cards = soup.find_all('a', class_='cds-CommonCard-titleLink')

    for card in course_cards:
        try:
            # Extract link
            relative_url = card.get('href', '')
            course_url = f"https://www.coursera.org{relative_url}"

            # Extract aria-label (contains title, provider, type)
            aria_label = card.get('aria-label', '')
            if not aria_label:
                continue

            title = provider = course_type = "N/A"

            try:
                title_part, rest = aria_label.split(', offered by ')
                provider_part, course_type = rest.split(', ')
                title = title_part.strip()
                provider = provider_part.strip()
                course_type = course_type.strip()
            except:
                continue

            # Add to list
            courses.append({
                'Course Title': title,
                'Provider': provider,
                'Type': course_type,
                'Course URL': course_url
            })
        except Exception as e:
            print("Skipping a course:", e)
            continue

    time.sleep(1) 

# Save to CSV
df = pd.DataFrame(courses)
df.to_csv("coursera_250_courses.csv", index=False)
print("✅ Scraping complete. File saved as coursera_250_courses.csv")


