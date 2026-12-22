import os
from typing import Any

from datetime import datetime 

from src.constants import (
    artifact_dir_name, ingestion_dir_name, 
    transformation_dir_name, model_trainer_dir_name,
    final_models_dir_name
)

class PipelineConfig:
    def __init__(self, timestamp = datetime.now()) -> None:
        self.timestamp = timestamp.strftime("%m_%d_%Y_%H_%M_%S")
        self.artifact_dir_path = os.path.join( artifact_dir_name, self.timestamp)
        self.final_models_dir_path = final_models_dir_name 

class DataIngestionConfig:
    def __init__(self, pipeline_config: PipelineConfig) -> None:
        self.ingestion_dir_path : str = os.path.join(pipeline_config.artifact_dir_path, ingestion_dir_name)
        self.train_data_path : str = os.path.join(self.ingestion_dir_path, 'train.csv')
        self.test_data_path : str = os.path.join(self.ingestion_dir_path, 'test.csv')
        self.raw_data_path : str = os.path.join(self.ingestion_dir_path, 'data.csv')

class DataTransformationConfig:
    def __init__(self, pipeline_config: PipelineConfig) -> None:
        self.pipeline_config = pipeline_config
        self.data_transformation_dir_path : str = os.path.join( pipeline_config.artifact_dir_path, transformation_dir_name)
        self.preprocessor_obj_file_path: str = os.path.join( self.data_transformation_dir_path, 'preprocessor.pkl')

class ModelTrainerConfig:
    def __init__(self, pipeline_config: PipelineConfig) -> None:
        self.pipeline_config = pipeline_config
        self.model_trainer_dir_path : str = os.path.join(pipeline_config.artifact_dir_path, model_trainer_dir_name)
        # self.trained_model_path : str = os.path.join(self.model_trainer_dir_path,'model' )