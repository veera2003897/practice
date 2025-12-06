import requests
import re
import os
import json
import time
import ip_rotation
from bs4 import BeautifulSoup
from pymongo import MongoClient
from urllib.parse import urlparse
import pandas
import csv
import Paths

from concurrent.futures import ThreadPoolExecutor
from selenium import  webdriver
from selenium.webdriver.chrome.options import Options


class Sitemap:
    def __init__(self):
        self.robot = 'robots.txt'
    def html_page_source(self,url,extra = None):
        option = Options()
        driver = webdriver.Chrome(options=option)
        driver.get(url)
        file_name = url.replace("://", "_").replace("/", "_")
        if extra:
            file_name = file_name + extra
        with open('/home/veeranjaneyulu/HTMLPagessource/'+str(file_name)+'.txt','w') as fp:
            fp.write(str(driver.page_source))
        driver.quit()

    def find_career_doc(self,document):
        document = document
        # print(document)
        if 'website' in document:
            company_web = self.get_base_domain(document['website'])
            document['website'] = company_web
            try:
                path = '/home/veeranjaneyulu/HTMLPagessource/'
                start_time = time.time()
                if company_web.endswith(".gz"):
                    company_web = company_web[:-3]
                if company_web.startswith("hhttps://"):
                    company_web = company_web.replace("hhttps://", "https://", 1)
                if 'https://'  not in company_web and company_web[-1]!='/':
                    company_web = 'https://' + company_web +'/' + self.robot
                    get_url = requests.get(company_web,headers=Paths.headers,timeout=10)
                    # get_url = ip_rotation.ip_change_config(company_web)
                    time.sleep(1)
                    print('cond 1')
                    if get_url and  get_url.status_code == 200:
                        self.collect_sitemap_xml(get_url,document)
                    else:
                        file_name = company_web.replace("://", "_").replace("/", "_")
                        if os.path.exists(path+file_name+'.txt') is False and get_url == 403:
                            self.html_page_source(company_web,extra=None)
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})
                        company_web = 'https://' + document['website'] +'/'+'sitemap.xml'
                        # get_url = ip_rotation.ip_change_config(company_web)
                        get_url = requests.get(company_web,timeout=10)
                        time.sleep(1)
                        if get_url and get_url.status_code == 200:
                            Paths.collections.update_one({'name': document['name']},[{"$set": {"sitemap": {"$setUnion": [{"$ifNull":["$sitemap",[]]}, [company_web]]}}}])
                            self.collect_sitemap_inside_xml([company_web],document)
                        file_name = company_web.replace("://", "_").replace("/", "_")
                        if os.path.exists(path+file_name+'1' + '.txt') is False and get_url.status_code== 403:
                            self.html_page_source(company_web, extra=str(1))
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})

                elif 'https://' in company_web and 'robots.txt' not in company_web and company_web[-1]!='/':
                    company_web = company_web + '/' + self.robot
                    # print(company_web)
                    print('cond 2')
                    get_url = requests.get(company_web,headers=Paths.headers,timeout=10)
                    print(get_url.status_code)
                    # get_url = ip_rotation.ip_change_config(company_web)
                    time.sleep(1)

                    if get_url and get_url.status_code == 200:
                        self.collect_sitemap_xml(get_url,document)
                    else:
                        file_name = company_web.replace("://", "_").replace("/", "_")
                        if os.path.exists(path+ file_name + '.txt') is False and get_url.status_code == 403:
                            self.html_page_source(company_web,extra=None)
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})
                        company_web = document['website'] + '/' + 'sitemap.xml'
                        # get_url = ip_rotation.ip_change_config(company_web)
                        get_url = requests.get(company_web,timeout=10)
                        time.sleep(2)
                        print(company_web)
                        if get_url.status_code == 200:
                            Paths.collections.update_one({'name': document['name']}, [{"$set": {"sitemap": {"$setUnion": [{"$ifNull": ["$sitemap", []]}, [company_web]]}}}])
                            self.collect_sitemap_inside_xml([company_web], document)
                        else:
                            file_name = company_web.replace("://", "_").replace("/", "_")
                            if os.path.exists(path+file_name + '1' + '.txt') is False and get_url.status_code== 403:
                                self.html_page_source(company_web, extra=str(1))
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})

                elif 'https://' in company_web and company_web[-1]=='/':
                    company_web = company_web + self.robot
                    print('cond 3')
                    get_url = requests.get(company_web,Paths.headers,timeout=10)
                    # get_url = ip_rotation.ip_change_config(company_web)
                    time.sleep(1)
                    if get_url and get_url.status_code == 200:
                       self.collect_sitemap_xml(get_url,document)
                    else:
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})
                        company_web = 'https://' + document['website'] + 'sitemap.xml'
                        # get_url = ip_rotation.ip_change_config(company_web)
                        get_url = requests.get(company_web,timeout=10)
                        if get_url and get_url.status_code == 200:
                            Paths.collections.update_one({'name': document['name']}, [{"$set": {"sitemap": {"$setUnion": [{"$ifNull": ["$sitemap", []]}, [company_web]]}}}])
                            self.collect_sitemap_inside_xml([company_web], document)
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(get_url.status_code)})
                endtime = time.time()
                print(f'collect_sitemap_xml method time takes is {endtime-start_time}')
            except Exception as e:
                print(str(e))
                with open('invalid_robots.csv', mode='a', newline='') as csvfile:
                    writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                    writer.writerow({'URL': str(company_web), 'Status': str(e)})


    def get_base_domain(self,url):
        parsed_url = urlparse(url)
        if 'https' in url:
            base_domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
        else:
            base_domain = 'https://' + f"f{parsed_url.netloc}"
        return base_domain

    def collect_sitemap_xml(self,url,document):
        text = url.text
        try:
            c = 0
            # print(text)
            # site_map = re.findall('((?:s|S)itemap:\s*http(?:s)?://(?:\S+\.(xml|html)))|((?:s|S)itemap:\s*http(?:s)?:(?://\S+\b))', text)
            site_map = re.findall(r'(?i)sitemap:\s*(http[s]?://\S+)', text)
            print(site_map)

            sitemaps_list = Paths.collections.find_one({'name':document['name']},{'_id':0,'sitemap':1})
            sitemaps_list = sitemaps_list.get('sitemap',[])
            print(document)
            if site_map:
                Paths.collections.update_one({'name': document['name']},[{"$set": {"sitemap": {"$setUnion": [{"$ifNull":["$sitemap",[]]}, site_map]}}}])
                print('------------------------------')
            else:
                print(document)
                with open('invalid_robots.csv', mode='a', newline='') as csvfile:
                    writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                    writer.writerow({'URL': str(document['website']), 'Status': str("emptyxmls")})
                xml_link =''
                if document['website'].endswith('/'):
                    xml_link = document['website']+'sitemap.xml'
                elif document['website'][-1] != '/':
                    xml_link = document['website'] + '/sitemap.xml'
                if xml_link:
                    try:
                        request = requests.get(xml_link,timeout=10)
                        if request.status_code == 200:
                            Paths.collections.update_one({'name': document['name']}, [{"$set": {"sitemap": {"$setUnion": [{"$ifNull": ["$sitemap", []]}, [xml_link]]}}}])
                            site_map = [xml_link]
                        else:
                            with open('invalid_robots.csv', mode='a', newline='') as csvfile:
                                writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                                writer.writerow({'URL': str(xml_link), 'Status': str(request.status_code)})
                    except Exception as e:
                        with open('invalid_robots.csv', mode='a',newline='') as csvfile:
                            writer = csv.DictWriter(csvfile, ['URL', 'Status'])
                            writer.writerow({'URL': str(company_web), 'Status': str(request.status_code)})


            start_time = time.time()
            for site_url in site_map:
                if site_url not in sitemaps_list:
                    if site_url[-3:] != 'xml' and site_url[-4:] != 'html':
                        c += 1
                        self.collect_sitemap_inside_xml(re.findall(r'https.*', site_url), document)
                    elif 'html' in site_url:
                        self.collect_sitemap_inside_xml(re.findall(r'https.*\.html',site_url), document)
                        c += 1
                    elif 'xml' in site_url:
                        self.collect_sitemap_inside_xml(re.findall(r'http[s]?.*\.xml', site_url), document)
                        c += 1
            endtime = time.time()
            print(f'collect_sitemap_inside_xml method time takes is {endtime-start_time}')
        except Exception as e:
            print(str(e))

    def collect_sitemap_inside_xml(self,collect_site_xml,document):
        # if collect_site_xml:
        #     Paths.collections.update_one({'name':document['name']},[{"$set": {"sitemap": { "$setUnion": ["$sitemap", collect_site_xml] }}}])
        start_time = time.time()
        for collect_site in collect_site_xml:
            try:
                # xml_data = requests.get(collect_site, headers=Paths.headers)
                xml_data =ip_rotation.ip_change_config(collect_site)
                time.sleep(1)
            except Exception as e:
                print(str(e))
            xml_parser = BeautifulSoup(xml_data.content, 'xml')
            if xml_parser:
                list1 = [url.text for url in BeautifulSoup.select(xml_parser, 'loc') if ('.xml' in url.text) and ('career' in url.text or 'job' in url.text or 'employment' in url.text or 'work' in url.text)]
                print(list1)
            if list1:
                list1 = [link for link in list1 if (('career' in link.lower() or 'job' in link.lower() or 'work' in link.lower() or 'employment' in link.lower()) and link.endswith('.xml'))]
                if list1:
                    Paths.collections.update_one({'name': document['name']}, [{"$set": {"sitemap": {"$setUnion": [{"$ifNull":["$sitemap",[]]}, list1]}}}])
                    self.collect_all_job_urls(list1, document)
                    # self.collect_jobs_posting_url(list1,document)
                    # print(list1)
                    # print('-------------------------------------------------------------------------')
        endtime = time.time()
        print(f'collect_all_job_urls method takes time is {endtime-start_time}')

    def collect_all_job_urls(self,list_loc_links, document):
        # print('-----------------------')
        for link in set(list_loc_links):
            present_link = Paths.collections.find_one({'sitemap':{'$in':[link]}})
            if not present_link:
                if 'xml' in link:
                    if link.endswith(".gz"):
                        link = link[:-3]
                    try:
                        # response = requests.get(link, headers=Paths.headers)
                        response = ip_rotation.ip_change_config(link)
                        time.sleep(1)
                        if response.status_code != 200:
                            # self.http_not_support(document, link, response.status_code)
                            continue
                    except Exception as e:
                        print(str(e))
                    # print(response.status_code)
                    xml_parser_links = BeautifulSoup(response.content, 'xml')
                    if xml_parser_links:
                        count = 0
                        if [url.text for url in xml_parser_links.find_all('loc') if
                            '.xml' in url.text ]:
                            link_links = set([url.text for url in xml_parser_links.find_all('loc') if('.xml' in url.text) and ('career' in url.text.lower() or 'job' in url.text.lower() or 'employment' in url.text.lower() or 'work' in url.text.lower())])
                            # print(link_links)
                        else:
                            link_links = set([url.get('href') for url in xml_parser_links.find_all('td>a') if ('.xml' in url.text) and ('career' in url.text.lower() or 'job' in url.text.lower() or 'employment' in url.text.lower() or 'work' in url.text.lower())])
                            if not link_links:
                                link_links = set([url.get('href') for url in xml_parser_links.find_all('h2>a') if ('.xml' in url.text) and ('career' in url.text.lower() or 'job' in url.text.lower() or 'employment' in url.text.lower() or 'work' in url.text.lower()) ])
                            # print(link_links)
                        # print(link_links)
                        for each_link in link_links:
                            print('-------------', str(each_link))
                            # print(link_links)
                            if each_link.endswith(".gz"):
                                each_link = link[:-3]
                            if 'https:/' not in each_link and '/' == each_link[0]:
                                each_link = 'https:/' + each_link
                            if 'https://' not in each_link and '/' != each_link[0]:
                                each_link = 'http://' + each_link
                            print('-----------------')
                            print(each_link)
                            print('----------')
                            if each_link.endswith('.xml'):
                                check_link = Paths.collections.find_one({'name':document['name']},{'_id':0,'sitemap':1})
                                check_links = check_link.get('sitemap',[])
                                if each_link not in check_links:
                                    print('function call')
                                    Paths.collections.update_one({'name':document['name']},[{"$set": {"sitemap": { "$setUnion": [{"$isNull":["$sitemap",[]]}, [each_link]] }}}])
                                    self.collect_all_job_urls([each_link] , document)

"veeranjaneyulu"
sitemap = Sitemap()
start1 = time.time()
# sitemap.find_career_doc()
documents = list(Paths.collections.find({'type': 'Careers Page','sitemap':[]}, {'_id': 0, 'type': 1, 'website': 1, 'name': 1}).sort({'_id':-1}))
pool = ThreadPoolExecutor(max_workers=3)
v=pool.map(sitemap.find_career_doc,documents)
endtime = time.time()
print(f'entire find_career_doc method total how much time take {endtime-start1}')