import requests
import Paths
import time,random

#https://www.heathrow.com/sitemap.xml

import requests
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
import Paths
import threading

# Create a global event to signal when a valid proxy is found
stop_event = threading.Event()

# Function to check individual proxy
def check_proxy(ip, url):
    if stop_event.is_set():  # If the event is set, skip the proxy check
        return None

    proxies = {
        "http": f"http://{ip}",
        "https": f"http://{ip}"
    }
    try:
        response = requests.get(url, headers=Paths.headers, proxies=proxies, timeout=5)
        time.sleep(2)
        if response.status_code == 200:
            print(f'[✔] Valid IP: {ip} | Status: {response.status_code}')
            stop_event.set()  # Set the event to stop other threads
            print('veeranji')
            return response
        else:
            print(f'[✖] Bad IP: {ip} | Status: {response.status_code}')
            return None
    except Exception as e:
        print(f'[!] Error with IP {ip} → {str(e)}')
        return None

def ip_change_config(url):
    try:
        with open('proxies_list_ip_valid.txt', 'r') as fp:
            ip_list = list(set(filter(None, fp.read().split('\n'))))  # Remove empty lines
            random.shuffle(ip_list)  # Shuffle for randomness
    except FileNotFoundError:
        print("Proxy list file not found.")
        return None

    # Using ThreadPoolExecutor to check all proxies concurrently
    with ThreadPoolExecutor(max_workers=5) as executor:
        # Map the check_proxy function to all proxies in the list
        futures = [executor.submit(check_proxy, ip, url) for ip in ip_list]

        # Wait for all futures to complete and get results
        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                return result  # Return the valid response once found

    print("No working proxy found.")
    return None


