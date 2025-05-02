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
import Paths
from selenium import  webdriver

from concurrent.futures import ThreadPoolExecutor

def missed_xml(document):
    url = document['website']
    file_name = url.replace("://", "_").replace("/", "_")
    list1 = []
    for page in os.listdir('/home/veeranjaneyulu/HTMLPagessource'):
        if file_name in page:
            list1.append(page)
    for site_data in list1:
        with open('/home/veeranjaneyulu/HTMLPagessource/'+site_data,'r') as fp:
            a=fp.read()
            list1 = re.findall(r'(?i)sitemap:\s*(https?://\S+?\.xml)', a)
            Paths.collections.update_one({'name': document['name']}, [{"$set": {
                "sitemap": {"$setUnion": [{"$ifNull": ["$sitemap", []]}, list1]}}}])
    print('---------------------------------------------------------------------------------')
documents = list(Paths.collections.find({'type': 'Careers Page','sitemap':[]}, {'_id': 0, 'type': 1, 'website': 1, 'name': 1}))
for document in documents:
    missed_xml(document)