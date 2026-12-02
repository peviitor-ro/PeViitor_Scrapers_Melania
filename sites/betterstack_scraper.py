#
#
#
# New scraper for -> BetterStack
# BetterStack page -> https://betterstack.com/careers

from A_OO_get_post_soup_update_dec import DEFAULT_HEADERS, update_peviitor_api
from L_00_logo import update_logo
#
import re
import requests
from bs4 import BeautifulSoup
#


def normalize_title(title: str) -> str:
    if title == '/^Full-?stack Engineer$/i':
        return 'Full-stack Engineer'

    return title


def extract_monthly_salary(salary_text: str) -> dict:
    matches = re.findall(r'\$(\d+)K', salary_text)
    if len(matches) < 2:
        return {}

    yearly_min = int(matches[0]) * 1000
    yearly_max = int(matches[1]) * 1000

    return {
        'salary_min': yearly_min // 12,
        'salary_max': yearly_max // 12,
        'salary_currency': 'USD'
    }


def req_and_collect_data_():
    """
    Collect BetterStack jobs from the current careers page.
    """

    response = requests.get('https://betterstack.com/careers',
                            headers=DEFAULT_HEADERS,
                            timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'lxml')

    job_cards = soup.select('article[data-careers-role]')
    if not job_cards:
        job_cards = soup.find_all('button', attrs={'data-role': True})

    lst_with_data = []
    seen = set()

    for card in job_cards:
        if card.name == 'article':
            title_tag = card.find(['h2', 'h3'])
            raw_title = card.get('data-title') or (title_tag.get_text(strip=True) if title_tag else '')
            role_slug = card.get('id') or card.get('data-role') or ''
            salary_tag = card.select_one('[data-careers-salary="base"]')
        else:
            title_tag = card.find('p', class_='text-white font-medium text-[15px] leading-[121%] w-full text-start')
            raw_title = title_tag.get_text(strip=True) if title_tag else ''
            role_slug = card.get('data-role') or ''
            salary_tag = card.find('span', attrs={'data-careers-roles-target': 'salaryBase'})

        title = normalize_title(raw_title.strip())
        if not title:
            continue

        dedupe_key = role_slug or title
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        job_data = {
            "job_title": title,
            "job_link": f"https://betterstack.com/careers#{role_slug}" if role_slug else 'https://betterstack.com/careers',
            "company": "BetterStack",
            "country": "Romania",
            "remote": ["Remote"]
        }

        if salary_tag:
            job_data.update(extract_monthly_salary(salary_tag.get_text(" ", strip=True)))

        lst_with_data.append(job_data)

    return lst_with_data


# update data on peviitor!
@update_peviitor_api
def scrape_and_update_peviitor(company_name, data_list):
    """
    Update data on peviitor API!
    """

    return data_list


if __name__ == '__main__':
    company_name = 'BetterStack'  # add test comment
    data_list = req_and_collect_data_()
    scrape_and_update_peviitor(company_name, data_list)

    print(update_logo('BetterStack',
                      'https://betterstack.com/assets/v2/better-stack-logo-0dd586683a61184ea953948d207470eeec73c76d81d57cd8af24bf56b36a90db.svg'
                      ))
