import os
import sys
from dotenv import load_dotenv
import pandas as pd
import numpy as np
import certifi
import pymongo
from sklearn.model_selection import train_test_split
from dataclasses import dataclass
from ecommerce.constants.training_config import TARGET_COLUMN
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging
from ecommerce.entity.config_entity import DataIngestionConfig
from ecommerce.entity.artifacts_config import DataIngestionArtifacts

load_dotenv()
MONGO_DB_URL = os.getenv("MONGO_DB_URL")
ca = certifi.where()

@dataclass
class DataIngestion:
    def __init__(self, data_ingestion_config: DataIngestionConfig):
        try:
            self.data_ingestion_config = data_ingestion_config
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def export_data_as_dataframe(self) -> pd.DataFrame:
        """
        Exports MongoDB collection data as a pandas DataFrame.
        """
        try:
            database_name = self.data_ingestion_config.database_name
            collection_name = self.data_ingestion_config.collection_name
            
            self.mongo_client = pymongo.MongoClient(MONGO_DB_URL, tlsCAFile=ca)
            collection = self.mongo_client[database_name][collection_name]
            
            df = pd.DataFrame(list(collection.find()))
            if "_id" in df.columns:
                df = df.drop("_id", axis=1)

            df.replace('nan', np.nan, inplace=True)
            return df
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def export_data_into_feature_store(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Saves DataFrame into feature store directory.
        """
        try:
            feature_store_path = self.data_ingestion_config.feature_store_file_path
            dir_path = os.path.dirname(feature_store_path)
            os.makedirs(dir_path, exist_ok=True)
            df.to_csv(feature_store_path, index=False, header=True)
            return df
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def split_data_as_train_test(self, df: pd.DataFrame) -> None:
        """
        Splits DataFrame into train and test CSV files.
        """
        try:
            train_set, test_set = train_test_split(
                df,
                test_size=self.data_ingestion_config.train_test_split_ratio,
                stratify=df[TARGET_COLUMN] if TARGET_COLUMN in df.columns else None
            )
            logging.info("Data split into train and test set")

            dir_path = os.path.dirname(self.data_ingestion_config.training_file_path)
            os.makedirs(dir_path, exist_ok=True)
            
            train_set.to_csv(self.data_ingestion_config.training_file_path, index=False, header=True)
            test_set.to_csv(self.data_ingestion_config.testing_file_path, index=False, header=True)
            logging.info("Train and test set saved successfully")
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def initiate_data_ingestion(self) -> DataIngestionArtifacts:
        try:
            df = self.export_data_as_dataframe()
            df = self.export_data_into_feature_store(df)
            self.split_data_as_train_test(df)

            data_ingestion_artifacts = DataIngestionArtifacts(
                trained_file=self.data_ingestion_config.training_file_path,
                test_file=self.data_ingestion_config.testing_file_path
            )
            logging.info("Data ingestion artifacts created")
            logging.info(f"Data ingestion artifacts: {data_ingestion_artifacts}")
            return data_ingestion_artifacts
        except Exception as e:
            raise EcommerceFraudException(e, sys)

