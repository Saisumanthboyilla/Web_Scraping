 
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import time
import json

start = time.time()
def fetch_jobs(url):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")

    driver = uc.Chrome(options=options)
    driver.get(url)
 
    time.sleep(8)

    html = driver.page_source
    return driver, html    

def parse_jobs(driver, html):
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("div", class_="jobs-section__item-outer")

    jobs_data = []

    for job in job_cards:
        
        title_tag = job.find("a", class_="neu-link")
        title = title_tag.get_text(strip=True) if title_tag else None
        link = title_tag["href"] if title_tag else None

        if link and not link.startswith("http"):
            link = "https://careers.hcahealthcare.com" + link

        description, company, location, details_text = None, None, None, None

        if link:
            driver.get(link)
            time.sleep(3)
            detail_soup = BeautifulSoup(driver.page_source, "html.parser")

            
            desc_tag = detail_soup.find("div", class_="neu-text--body neu-text--slate")
            
            details_text = desc_tag.get_text(" ", strip=True) if desc_tag else ""
            disc = detail_soup.find("div", class_="col-md-7 col-lg-8")
            description = disc.get_text(" ", strip=True) if disc else ""
            # details = desc_tag.get_text(" ", strip=True) if desc_tag else None
            category = None
            job_id = None
            work_type = None
            shift_details = None
            if "location_on" in details_text:
                try:
                    location = details_text.split("location_on")[1].split("schedule")[0].strip()
         
                    location = " ".join(location.split())
                except:
                    pass


 
            if "business_center" in details_text:
                try:
                    category = details_text.split("business_center")[1].split("find_in_page")[0].strip()
                except:
                    pass

 
            if "Job ID:" in details_text:
                try:
                    job_id = details_text.split("Job ID:")[1].strip()
                except:
                    pass

 
            if "schedule" in details_text:
                try:
                    schedule_text = details_text.split("schedule")[1].split("business_center")[0].strip()
                    if "•" in schedule_text:
                        work_type, shift_details = [x.strip() for x in schedule_text.split("•", 1)]
                    else:
                        work_type = schedule_text.strip()
                except:
                    pass

            # print("Category:", category)
            # print("Job ID:", job_id)
            # print("Work Type:", work_type)
            # print("Shift Details:", shift_details)

                            
            
            
            
            
            
            company_tag = job.find("div", class_="neu-text--caption")
            # com = company_tag.find('a',class_='neu-link')
            
            # company = com.get_text(strip=True) if com else None
            company = company_tag.get_text(strip=True) if company_tag else None

            
            # captions = job.find_all("div", class_="neu-text--body neu-text--slate")
            # location = captions[1].get_text(strip=True) if len(captions) > 1 else None
 
            # details_tag = job.find("div", class_="neu-margin--bottom-10")
            # details_text = details_tag.get_text(" ", strip=True) if details_tag else ""

        jobs_data.append({
            "title": title,
            "company": company,
            "location": location,
            "category": category,
            "job_id": job_id,
            # "details": details_text,
            "apply_link": link,
            "description": description,
            "shifts": shift_details,
            'work_type':work_type
        })

    return jobs_data

 

if __name__ == "__main__":
    base = "https://careers.hcahealthcare.com/search/imaging-laboratory-pharmacy-and-pharmacy-technician-therapy-and-rehabilitation/jobs"
    all_jobs = []

    driver = None
    try:
        for page in range(1,163):
            url = f"{base}/in?page={page}#"
            print(f"Fetching page {page}...")

            try:
                driver, html = fetch_jobs(url)   
                jobs = parse_jobs(driver, html) 
                driver.quit()  
                all_jobs.extend(jobs)
                print(f"Page {page}: Found {len(jobs)} jobs")
            except Exception as e:
                print(f"❌ Error on page {page}: {e}")
                continue

    finally:
        if driver:
            driver.quit()

    with open("org6.json", "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, indent=4, ensure_ascii=False)

    print(f"✅ Saved {len(all_jobs)} jobs to original.json")
end_time= time.time()
print(end_time-start)