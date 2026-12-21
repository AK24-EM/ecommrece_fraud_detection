import os 
import sys
import numpy as np
import pandas as pd
from dataclasses import dataclass

from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging
from ecommerce.constants.training_config import SCHEMA_FILE_PATH
from ecommerce.entity.artifacts_config import DataIngestionArtifacts , DataValidationArtifacts
from ecommerce.entity.config_entity import DataValidationConfig
from ecommerce.utils.utils import read_yaml_config , write_yaml_config
from scipy.stats import ks_2samp , chi2_contingency

@dataclass
class DataValidation:
    def __init__(self, data_validation_config = DataValidationConfig , data_ingestion_artifacts = DataIngestionArtifacts):
        try:
            self.data_validation_config = data_validation_config
            self.data_ingestion_artifacts = data_ingestion_artifacts
            self.schema_config = read_yaml_config(SCHEMA_FILE_PATH)
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    @staticmethod
    def read_data(file_path)-> pd.DataFrame:
        try:
            return pd.read_csv(file_path)
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def no_of_volumn(self, df=pd.DataFrame):
        try:
            data = len(self.schema_config['columns'])
            logging.info(f"the no. of data in the schema : {data}")
            logging.info(f"the  no. of data in the dataframe : {df.columns.tolist()}")
            if len(df.columns) == data:
                logging.info("the dataframe contain columns are as expected")
                return True
            else:
                logging.info("the dataframe contain columns are not as expected")
                return False
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def drift_data(self , base_df = pd.DataFrame , current_df= pd.DataFrame , threshold=0.05) -> bool:
        try :
            status = True
            report = {}
            numerical_columns = self.schema_config['numerical_columns']
            categorical_columns = self.schema_config['categorical_columns']

            for cols in numerical_columns:
                if cols in base_df.columns and cols in current_df.columns:
                    d1 = base_df[cols]
                    d2 = current_df[cols]
                    is_sample = ks_2samp(d1 , d2)
                    if threshold < is_sample.pvalue:
                        is_found = False
                    else:
                        is_found = True
                        status = False

                    report[cols] = {
                        'pvalue': float(is_sample.pvalue),
                        'statistical_distance': float(is_sample.statistic),
                        'is_found': is_found,
                        'threshold': threshold
                    }

            for cols in categorical_columns:
                if cols in base_df.columns and cols in current_df.columns:
                    d1 = base_df[cols].value_counts()
                    d2 = current_df[cols].value_counts()
                    categories = sorted(set(d1.index) | set(d2.index))
                    contingency_table = pd.DataFrame({
                        'base' : [d1.get(c, 0) for c in categories],
                        'current' : [d2.get(c, 0) for c in categories]
                    })

                    if contingency_table.shape[0] < 2:
                        continue
                    chi2_statistic , p_value , dof , expected = chi2_contingency(contingency_table)
                    if threshold < p_value:
                        is_found = False
                    else:
                        is_found = True
                        status = False

                    report[cols] = {
                       'chi2_statistic': float(chi2_statistic),
                        'p_value': float(p_value),
                        'dof': int(dof),
                        'is_found': is_found,
                        'threshold': threshold
                    }

            drift_report = self.data_validation_config.drift_report_file_path
            data_path = os.path.dirname(drift_report)
            os.makedirs(data_path , exist_ok=True)
            write_yaml_config(file_path = drift_report , content = report , replace = True)
            logging.info(f"Drift report generated in file {drift_report}")
            return status
        except Exception as e:
            raise EcommerceFraudException(e, sys)


    def initiate_data_validation(self) -> DataValidationArtifacts:
        try:
            error_message= ""
            train_file = self.data_ingestion_artifacts.trained_file
            test_file = self.data_ingestion_artifacts.test_file

            train_df = DataValidation.read_data(train_file)
            test_df = DataValidation.read_data(test_file)

            status = self.no_of_volumn(train_df)
            if not status:
                error_message += " Train dataframe does not contain the expected number of columns."
            status = self.no_of_volumn(test_df)
            if not status:
                error_message += " Test dataframe does not contain the expected number of columns."

            status = self.drift_data(base_df = train_df , current_df=test_df , threshold=0.05)
            data_path = os.path.dirname(self.data_validation_config.valid_train_file_path)
            os.makedirs(data_path , exist_ok=True)
            train_df.to_csv(self.data_validation_config.valid_train_file_path, index=False, header=True)
            test_df.to_csv(self.data_validation_config.valid_test_file_path, index=False, header=True)

            data_validation_config = DataValidationArtifacts(
                validation_status=status,
                valid_train_file_path=self.data_validation_config.valid_train_file_path,
                valid_test_file_path=self.data_validation_config.valid_test_file_path,
                invalid_train_file_path=self.data_validation_config.invalid_train_file_path,
                invalid_test_file_path=self.data_validation_config.invalid_test_file_path,
                drift_report_file_path=self.data_validation_config.drift_report_file_path
            )
            return data_validation_config
        except Exception as e:
            raise EcommerceFraudException(e, sys)
