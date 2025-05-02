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
import ip_rotation
from concurrent.futures import ThreadPoolExecutor


class Jobs:
    def __init__(self):
        self.stoping = 0
        self.url_status = False
        self.valid_check = False
    def site_map_urls(self,document):
        print(document)
        for sitemap in document['sitemap']:
            start = time.time()
            self.collect_all_jobs_urls(sitemap,document)
            endtime = time.time()
            print(f'each site map urls visit purpose takes time is {endtime-start}')
    def collect_all_jobs_urls(self,sitemap,document):
        self.valid_check = False
        xml_present = Paths.collections.find_one({'name':document['name']},{'_id':0,'invalid_xml':1})
        if sitemap not in xml_present.get('invalid_xml',[]):
            try:
                if '.xml' in sitemap:
                    print(sitemap)
                    if sitemap.endswith('.gz'):
                        sitemap = sitemap[:-3]
                    response = requests.get(sitemap,headers=Paths.headers)
                    # response = ip_rotation.ip_change_config(sitemap)
                    print(response)
                    time.sleep(1)
                    if response.status_code == 200:
                        xml_parser_links = BeautifulSoup(response.content,'xml')
                        if xml_parser_links:
                            count = 0
                            if [url.text for url in xml_parser_links.find_all('loc') if 'career' in url.text or 'job' in url.text or 'employment' in url.text or '.xml' in url.text or 'work' in url.text]:
                                link_links = set([url.text for url in xml_parser_links.find_all('loc') if'career' in url.text or 'job' in url.text or 'employment' in url.text or '.xml' in url.text or 'work' in url.text])
                            else:
                                link_links = set([url.get('href') for url in xml_parser_links.find_all('td>a') if 'career' in url.text or 'job' in url.text or 'employment' in url.text or '.xml' in url.text or 'work' in url.text])
                                if not link_links:
                                    link_links = set([url.get('href') for url in xml_parser_links.find_all('h2>a') if'career' in url.text or 'job' in url.text or 'employment' in url.text or '.xml' in url.text or 'work' in url.text])
                            self.stoping = 0
                            if not link_links:
                                Paths.collections.update_one({'name':document['name']},[{'$set':{'invalid_xml':{'$setUnion':[{'$ifNull':['$invalid_xml',[]]},[sitemap]]}}}])
                            print(len(link_links))
                            for each_link in link_links:
                                self.url_status = False
                                check_links = Paths.collections.find_one({'name':document['name']},{'_id':0,'Job_urls':1})
                                if each_link not in check_links.get('Job_urls',[]):
                                    print('-------------', str(each_link))
                                    if each_link.endswith(".gz"):
                                        each_link = each_link[:-3]
                                    if 'https:/' not in each_link and '/' == each_link[0]:
                                        each_link = 'https:/' + each_link
                                    if 'https://' not in each_link and '/' != each_link[0]:
                                        each_link = 'http://' + each_link
                                    print('-----------------')
                                    print(each_link)
                                    print('----------')
                                    result = Paths.collections.find_one({'name':document['name']},{'_id':0,'sitemap':1})
                                    if ('job' in each_link.lower() or 'career' in each_link.lower() or 'employment' in each_link.lower()) and each_link.endswith('.xml') and each_link not in result.get('sitemap',[]) :
                                        print('function call')
                                        present_link = Paths.find_one({'name':document['name'],'sitemap':{'$in':[each_link]}})
                                        if not present_link:
                                            Paths.collections.update_one({'name':document['name']},[{'$set':{'sitemap':{'$setUnion':[{'$ifNull':['$sitemap',[]]},[each_link]]}}}])
                                            self.collect_all_jobs_urls( each_link, document)
                                    elif not each_link.endswith('.xml'):
                                        try:
                                            if not each_link.endswith('.xml'):
                                                response = requests.get(each_link, headers=Paths.headers)
                                                # response = ip_rotation.ip_change_config(each_link)
                                                time.sleep(1)
                                                if response.status_code != 200:
                                                   # http_not_support(document, each_link, response.status_code)
                                                    print('Not Authenticated')
                                        except Exception as e:
                                            print(str(e))
                                        soup = BeautifulSoup(response.content, 'html.parser')
                                        # print(soup.prettify())

                                        # print(soup)
                                        # match = re.match(r"https?:\/\/(?:www\.)?([^\/]+)\.([a-z]+)", each_link)
                                        # print(match)
                                        #
                                        # if match:
                                        #     company_name = match.group(1).split('.')[0]
                                        #     if company_name in client['scrap_url'].list_collections():
                                        #         if len(client['scrap_url'][company_name].find({}))>100:
                                        #             break
                                        # print(company_name)
                                        print('link  came  to this if part')
                                        print(each_link)
                                        if soup:
                                            # print('veera')
                                            json_ld_script = soup.find_all('script', type='application/ld+json')
                                            # print(json_ld_script,each_link)
                                            # print(json_ld_script)
                                            # if not json_ld_script:
                                            #     driver = webdriver.Chrome()
                                            #     driver.get(each_link)
                                            #     time.sleep(2)
                                            #     html_page = driver.page_source
                                            #     soup = BeautifulSoup(html_page, 'html.parser')
                                            #     json_ld_script = soup.find('script', type='application/ld+json')
                                            # print(json_ld_script.text)
                                            def extract_job_postings(scripts):
                                                job_postings = []
                                                def recursive_search(obj):
                                                    if isinstance(obj, dict):
                                                        if obj.get('@type') == 'JobPosting':
                                                            job_postings.append(obj)
                                                            return True
                                                        for value in obj.values():
                                                            if recursive_search(value):
                                                                self.valid_check = True
                                                                return True

                                                    elif isinstance(obj, list):
                                                        for item in obj:
                                                            if recursive_search(item):
                                                                self.url_status = True
                                                                return True
                                                    return False

                                                found = False
                                                for script in scripts:
                                                    try:
                                                        if script.string:
                                                            json_data = json.loads(script.string)
                                                            # print('📜 JSON-LD Parsed Successfully')
                                                            if recursive_search(json_data):
                                                                found = True
                                                                if self.stoping>0:
                                                                    self.stoping -= 1
                                                                break
                                                    except Exception as e:
                                                        print(f"Error parsing JSON: {e}")
                                                if found and job_postings:
                                                    Paths.collections.update_one({'name': document['name']}, [{"$set": {"Job_urls": {"$setUnion": [{"$ifNull": ["$Job_urls", []]}, [each_link]]}}}])
                                                    Paths.collections.update_one({'name': document['name']}, [{"$set": {"valid_sitemaps": {"$setUnion": [{"$ifNull": ["$valid_sitemaps", []]}, [sitemap]]}}}])
                                                    if self.stoping>0:
                                                        self.stoping -=1
                                                else:
                                                    self.stoping +=1
                                                    # print(self.stoping)
                                            if json_ld_script:
                                                for json_ld_script in json_ld_script:
                                                    if json_ld_script:
                                                        extract_job_postings(json_ld_script)
                                            else:
                                                self.stoping += 1
                                                with open('not_job_urls.txt','a') as fp:
                                                    fp.write(each_link+ '\n')
                                        print(self.stoping)
                                        if self.stoping>10:
                                            break


                            if not self.valid_check:
                                Paths.collections.update_one({'name': document['name']}, [{'$set': {'invalid_xml': {'$setUnion': [{'$ifNull': ['$invalid_xml', []]}, [sitemap]]}}}])


                    else:
                        print(f'This site map Url not authenticated{response.status_code}')
                        with open('invalid_sitemap.txt','a') as fp:
                            fp.write(sitemap+str(response.status_code)+'\n')
                else:
                    try:
                        response = requests.get(sitemap, headers=Paths.headers)
                        # response = ip_rotation.ip_change_config(sitemap)
                        time.sleep(1)
                        if response.status_code != 200:
                            print(f'This site map url not authenticated is {response.status_code} Error')
                            # http_not_support(document, each_link, response.status_code)
                    except Exception as e:
                        print(str(e))
                    soup = BeautifulSoup(response.content, 'html.parser')
                    print('link  came  to this else part')
                    print(sitemap)
                    if soup:
                        json_ld_script = soup.find_all('script', type='application/ld+json')
                        def extract_job_postings(scripts):
                            job_postings = []

                            def recursive_search(obj):
                                if isinstance(obj, dict):
                                    if obj.get('@type') == 'JobPosting':
                                        job_postings.append(obj)
                                        return True
                                    for value in obj.values():
                                        if recursive_search(value):
                                            return True

                                elif isinstance(obj, list):
                                    for item in obj:
                                        if recursive_search(item):
                                            return True
                                return False

                            found = False
                            for script in scripts:
                                try:
                                    if script.string:
                                        json_data = json.loads(script.string)
                                        # print('JSON-LD Parsed Successfully')
                                        if recursive_search(json_data):
                                            found = True
                                            break
                                except Exception as e:
                                    print(f"Error parsing JSON: {e}")
                            if found and job_postings:
                                Paths.collections.update_one({'name': document['name']}, [{"$set": {"Job_urls": {"$setUnion": [{"$ifNull": ["$Job_urls", []]}, [each_link]]}}}])
                                Paths.collections.update_one({'name': document['name']}, [{"$set": {"valid_sitemaps": {"$setUnion": [{"$ifNull": ["$valid_sitemaps", []]}, [sitemap]]}}}])


                        for json_ld_script in json_ld_script:
                            extract_job_postings(json_ld_script)
            except Exception as e:
                print(f'This not loaded or supported {str(e)}')


jobs_urls = Jobs()
start = time.time()
# jobs_urls.site_map_urls()
documents = list(Paths.collections.find({'sitemap':{'$ne':[]},'name':'STenet Health','Job_urls':[]}))
pool = ThreadPoolExecutor(max_workers=2)
v= pool.map(jobs_urls.site_map_urls,documents)
endtime = time.time()
print(f'all site urls visiting takes to time is {endtime-start} ')

