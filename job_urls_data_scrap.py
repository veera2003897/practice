import requests
import re
import os
import json
import time
from bs4 import BeautifulSoup
from pymongo import MongoClient
from urllib.parse import urlparse
import pandas
import Paths
import lxml

class JobsData:
    
    def job_urls_visit(self):
        for index,document in enumerate(Paths.collections.find({'Job_urls':{'$ne':[]}})):
            if index==2:
                collections = Paths.db.list_collection_names()
                # print(type(collections))
                if 'JobsData' not in collections:
                    Paths.db.create_collection('JobsData')
                for url in document['Job_urls']:
                    url_check = Paths.db['JobsData'].find_one({'JobUrl':url})
                    if not url_check:
                        self.job_data_extract(url)
                    else:
                        print('Already Exist')
    def job_data_extract(self,url):
        try:
            response = requests.get(url,headers=Paths.headers,timeout=10)
            if response.status_code==200:
                html = BeautifulSoup(response.content,'html.parser')
                data = html.find_all('script',type='application/ld+json')
                if data:
                    for script in data:
                        try:
                            scrape_ld_data = json.loads(script.string)
                            if scrape_ld_data.get('@type') == 'JobPosting':
                                dict = {}
                                dict['JobUrl'] = url
                                for key,value in scrape_ld_data.items():
                                    dict[key] = value
                                if dict:
                                    collections = Paths.db.list_collections()
                                    if 'JobsData' not in collections:
                                        # print(collections)
                                        Paths.db['JobsData'].insert_one(dict)
                                    else:
                                        query = Paths.db['JobsData'].find_one({'JobUrl':url})
                                        if not query:
                                            Paths.db['JobsData'].insert_one(dict)
                                print('------------------------------------')

                        except Exception as e:
                            print(str(e))
        except Exception as e:
            print(f'url not authenticated {str(e)}')
            
            
jobs_data = JobsData()
jobs_data.job_urls_visit()