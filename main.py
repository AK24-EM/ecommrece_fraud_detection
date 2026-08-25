import sys
from dataclasses import dataclass
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging

from ecommerce.components.data_ingestion import DataIngestion
from ecommerce.components.data_validation import DataValidation
from ecommerce.components.data_transformation import DataTransformation

from ecommerce.entity.artifacts_config import  DataValidationArtifacts , DataTransformationArtifact
from ecommerce.entity.config_entity import TrainingPipelineConfig , DataIngestionConfig , DataValidationConfig , DataTransformationConfig


if __name__ == "__main__":
    try:
        training_pipeline_config = TrainingPipelineConfig()
        data_ingestion_config = DataIngestionConfig(training_pipeline_config)
        data_ingestion = DataIngestion(data_ingestion_config)

        data_ingestion_artifacts = data_ingestion.initiate_data_ingestion()
        print(data_ingestion_artifacts)

        data_validation_config = DataValidationConfig(training_pipeline_config)
        data_validation = DataValidation(data_validation_config , data_ingestion_artifacts) 
        data_validation_artifacts = data_validation.initiate_data_validation()
        logging.info("Data Validaton initiate")
        print(data_validation_artifacts)

        data_transformation_config = DataTransformationConfig(training_pipeline_config)
        data_transformation = DataTransformation(data_validation_artifacts , data_transformation_config)
        data_transformation_artifacts = data_transformation.inititate_data_transformation()
        logging.info("Data Transformation initiate")
        print(data_transformation_artifacts)    
    except Exception as e:
        raise EcommerceFraudException(e, sys)

