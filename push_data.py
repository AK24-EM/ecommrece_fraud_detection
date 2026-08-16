import pandas as pd
import os
import sys
import pymongo
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging
from dotenv import load_dotenv
import certifi
import json

load_dotenv()
MONGO_DB_URl = os.getenv("MONGO_DB_URL")
ca = certifi.where()

class DataExtractor:
    def __init__(self):
        try:
            pass
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def csv_to_json(self, file_path):
        try:
            df = pd.read_csv(file_path)
            df.reset_index(drop=True, inplace=True)
            records = list(json.loads(df.T.to_json()).values())
            return records
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def push_to_mongo(self, records, database, collection):
        try:
            self.records = records
            self.database_name = database 
            self.collection_name = collection

            self.mongo_client = pymongo.MongoClient(MONGO_DB_URl, tlsCAFile=ca)
            self.database = self.mongo_client[self.database_name]
            self.collection = self.database[self.collection_name]
            self.collection.insert_many(self.records)

            logging.info("Data pushed to MongoDB successfully")
            return len(self.records)
        except Exception as e:
            raise EcommerceFraudException(e, sys)

if __name__ == "__main__":
    file_path = '/Users/aayushkamble/Desktop/Ecommerce_Fraude_Detection/ecommerce_data/ecommerce.csv'
    DATABASE = "ecommerce_fraud"
    COLLECTION = "ecommerce_fraud"
    data_obj = DataExtractor()
    records = data_obj.csv_to_json(file_path)
    no_of_records = data_obj.push_to_mongo(records, DATABASE, COLLECTION)
    print(no_of_records)
