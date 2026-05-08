
from dotenv import load_dotenv
import requests
import os
import mysql.connector
from datetime import datetime
load_dotenv(dotenv_path=".env")

#SQL database connection
conn = mysql.connector.connect(

    host="localhost",
    user="root",
    password = os.getenv("SQL_PASSWORD"),
    database="job_data"


)

cursor = conn.cursor()



#Loading env variables to connect to database


APP_ID = os.getenv("APP_ID")
APP_KEY = os.getenv("APP_KEY")

url = f"https://api.adzuna.com/v1/api/jobs/ca/search/1"



parameters = {
    "app_id": APP_ID,
    "app_key": APP_KEY,
    "what": "developer",
    "where": "Toronto",
    "results_per_page": 20

}



queries = [
    "software developer",
    "intern",
    "data scientist",
    "IT",
    "devops",
    "cloud engineer",
    "data analyst"


]



jobs = []


for q in queries:
    parameters["what"] = q
    response = requests.get(url, params=parameters)
    
    if response.status_code == 200:

        data = response.json()
        jobs.extend(data["results"])
    else:
        print("Error for query:", q)
        print(response.status_code)


cleaned_jobs = []

def categorize(title):
    title = title.lower()

    if "data" in title:
        return "Data"
    elif "cyber" in title:
        return "Cyber"
    elif "intern" in title:
        return "Internship"
    elif "cloud" in title:
        return "Cloud"
    elif "software" in title:
        return "Software"
    elif "it" in title:
        return 'IT'
    else:
        return "Other"



for job in jobs:
    title = job.get("title", "")
    clean_job = {
        "job_id": job.get("id"),
        "title": job.get("title"),
        "category": categorize(title),
        "company": job.get("company", {}).get("display_name"),
        "location": job.get("location", {}).get("display_name"),
        "salary_min": job.get("salary_min"),
        "salary_max": job.get("salary_max"),
        "created": job.get("created"),

    }
    cleaned_jobs.append(clean_job)

print(cleaned_jobs[:3])



#Inserting cleaned job data into database
insert_query = """
INSERT IGNORE INTO jobs (job_id, title, company, location, category, salary_min, salary_max, created)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

"""

for job in cleaned_jobs:

    created_raw = job["created"]

    if created_raw:

        created_formatted = datetime.strptime(created_raw, "%Y-%m-%dT%H:%M:%SZ")
    else:
        created_formatted = None

    cursor.execute(insert_query, (
        
        job["job_id"],
        job["title"],
        job["company"],
        job["location"],
        job["category"],
        job["salary_min"],
        job["salary_max"],
        created_formatted
      
    ))

conn.commit()
cursor.close()
conn.close()

