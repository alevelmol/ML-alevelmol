from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
from selenium import webdriver
import time
import pandas as pd

def find_jobs():
    """Encuentra y devuelve una lista de trabajos en la página actual."""
    try:
        job_elements = driver.find_elements(By.CLASS_NAME, 'react-job-listing')
        jobs = []
        for job_elem in job_elements:
            title = job_elem.find_element(By.CLASS_NAME, 'jobTitle').text
            company = job_elem.find_element(By.CLASS_NAME, 'companyName').text
            location = job_elem.find_element(By.CLASS_NAME, 'companyLocation').text
            jobs.append({
                'title': title,
                'company': company,
                'location': location
            })
        return jobs
    except NoSuchElementException as e:
        print(f"Error al encontrar elementos de trabajo: {e}")
        return []