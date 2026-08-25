import os 
import sys
import numpy as np
import pandas as pd
from dataclasses import dataclass

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer , KNNImputer
from sklearn.preprocessing import StandardScaler , OneHotEncoder
from sklearn.compose import ColumnTransformer
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging
from ecommerce.entity.config_entity import DataTransformationConfig
from ecommerce.constants.training_config import SCHEMA_FILE_PATH , TARGET_COLUMN
from ecommerce.entity.artifacts_config import DataValidationArtifacts , DataTransformationArtifact
from ecommerce.utils.utils import read_yaml_config , save_numpy_arr_data , save_object

@dataclass
class DataTransformation:
    def __init__(self , data_validation_artifacts: DataValidationArtifacts , data_transformation_config: DataTransformationConfig):
        try :
            self.data_transformation_config = data_transformation_config
            self.data_validation_artifacts = data_validation_artifacts
            self.schema_config = read_yaml_config(SCHEMA_FILE_PATH)
        except Exception as e:
            raise EcommerceFraudException(e, sys)
        
    @staticmethod
    def read_data(file_path)->pd.DataFrame:
        try :
            return pd.read_csv(file_path)
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def processing(self)-> ColumnTransformer:
        try :
            drop_cols = [TARGET_COLUMN, "_id", "transaction_id", "customer_id", "transaction_timestamp"]
            numerical_columns = [col for col in self.schema_config['numerical_columns'] if col not in drop_cols]
            categorical_columns = [col for col in self.schema_config['categorical_columns'] if col not in drop_cols]
            
            num_pipleine = Pipeline(
                steps=[
                    ('imputer' , KNNImputer(**self.data_transformation_config.imputer_params)),
                    ('scaler' , StandardScaler())
                ]
            )
            cat_pipline = Pipeline(
                steps=[
                    ('imputer' , SimpleImputer(strategy='most_frequent')),
                    ('onehot' , OneHotEncoder(sparse_output=False))
                ]
            )
            processing: ColumnTransformer = ColumnTransformer(
                [
                    ('numerical_columns' , num_pipleine , numerical_columns),
                    ('categorical_columns' , cat_pipline , categorical_columns)
                ]
            )
            return processing
        except Exception as e:
            raise EcommerceFraudException(e, sys)

    def inititate_data_transformation(self):
        try :
            train_df = DataTransformation.read_data(self.data_validation_artifacts.valid_train_file_path)
            test_df = DataTransformation.read_data(self.data_validation_artifacts.valid_test_file_path)
            logging.info("Data read successfully")

            logging.info("processing pipeline created successfully")
            
            drop_cols = [TARGET_COLUMN ,  "_id","transaction_id","customer_id","transaction_timestamp"]
            inputer_train_feature = train_df.drop(columns=[col for col in drop_cols if col in train_df.columns])
            target_train_feature = train_df[TARGET_COLUMN]

            inputer_test_feature = test_df.drop(columns=[col for col in drop_cols if col in test_df.columns])
            target_test_feature = test_df[TARGET_COLUMN]

            processing = self.processing()

            preprocessing = processing.fit(inputer_train_feature)
            transformed_train_feature = preprocessing.transform(inputer_train_feature)
            transformed_test_feature = preprocessing.transform(inputer_test_feature)

            preprocessor_train = np.c_[transformed_train_feature, np.array(target_train_feature)]
            preprocessor_test = np.c_[transformed_test_feature, np.array(target_test_feature)]

            save_numpy_arr_data(self.data_transformation_config.transformed_train_file_path, array=preprocessor_train)
            save_numpy_arr_data(self.data_transformation_config.transformed_test_file_path, array=preprocessor_test)

            save_object(self.data_transformation_config.transformed_object_file_path, obj=preprocessing)

            data_transformed_artifacts = DataTransformationArtifact(
                transformed_object_file_path=self.data_transformation_config.transformed_object_file_path,
                transformed_train_file_path=self.data_transformation_config.transformed_train_file_path,
                transformed_test_file_path=self.data_transformation_config.transformed_test_file_path
            )
            return data_transformed_artifacts
        except Exception as e:
            raise EcommerceFraudException(e, sys)
            
        
