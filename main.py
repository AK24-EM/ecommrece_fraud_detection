import sys
from dataclasses import dataclass
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging

from ecommerce.components.data_ingestion import DataIngestion
from ecommerce.entity.artifacts_config import DataIngestionArtifacts
from ecommerce.entity.config_entity import TrainingPipelineConfig , DataIngestionConfig


if __name__ == "__main__":
    try:
        training_pipeline_config = TrainingPipelineConfig()
        data_ingestion_config = DataIngestionConfig(training_pipeline_config)
        data_ingestion = DataIngestion(data_ingestion_config)

        data_ingestion_artifacts = data_ingestion.initiate_data_ingestion()
        print(data_ingestion_artifacts)
    except Exception as e:
        raise EcommerceFraudException(e, sys)

