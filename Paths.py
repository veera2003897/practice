from pymongo import MongoClient
import random

client = MongoClient('mongodb://localhost:27017/')

db1 = client['portal_data']
coll1 = db1['portals']

db = client['site_map_pipe']
# print(db.list_collection_names())
collections = db['site_maps_urls']
# print(list(collections.find({"name" : "Telenet"})))))

user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...",
    "Mozilla/5.0 (X11; Linux x86_64)...",
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"
}

# headers = {
#     "User-Agent": random.choice(user_agents),
#     "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
#     "Accept-Language": "en-US,en;q=0.5",
#     "Referer": "https://google.com",
#     "DNT": "1",
#     "Connection": "keep-alive",
#     "Upgrade-Insecure-Requests": "1"
# }


#wqedjlfskhjk;asflbjk
