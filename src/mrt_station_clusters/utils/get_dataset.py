from pathlib import Path

import requests
import json
import os
import zipfile
from dotenv import load_dotenv  # os without dotenv loads actual env vars of the computer. dotenv makes it .env file instead

load_dotenv()
ACCOUNT_KEY = os.getenv("ACCOUNT_KEY")
DATA_DIR = Path(__file__).resolve().parent.parent / "data"  # src/mrt_station_clusters/data

url = "https://datamall2.mytransport.sg/ltaodataservice/PV/Train"
params = {}
headers = {"AccountKey": ACCOUNT_KEY, "accept": "application/json"}

response = requests.get(url, params=params, headers=headers, timeout=10)
response.raise_for_status() # always check for status after .get()

data = response.json()
s3_url = data["value"][0]["Link"]

DATA_DIR.mkdir(parents=True, exist_ok=True)
zip_path = DATA_DIR / "train_data.zip"  # the S3 link serves a ZIP archive, not JSON

# "response" is a zip file pointer, which is a bunch of 1s and 0s
with requests.get(s3_url, stream=True, timeout=30) as response:  # file pointer
    response.raise_for_status()  
    with open(zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):  # iterate the content in chunks, not the entire file at once
            f.write(chunk)  # zip file is now in hard disk / the data file

# extract the CSV(s) inside, e.g. transport_node_train_YYYYMM.csv
with zipfile.ZipFile(zip_path) as z:
    z.extractall(DATA_DIR)
    print("Extracted:", z.namelist())

zip_path.unlink()  # remove the zip once extracted