from src.components.data_ingestion import DataIngestion
from src.components.data_transformation import DataTransformation
from src.components.model_trainer import ModelTrainer

from src.entity.config_entity import (
    PipelineConfig, DataIngestionConfig, DataTransformationConfig, ModelTrainerConfig
)

if __name__ == "__main__":

    
    pipeline_config_obj = PipelineConfig()

    ingestion_config = DataIngestionConfig(pipeline_config=pipeline_config_obj)
    data_ingestion = DataIngestion(ingestion_config=ingestion_config)

    train_data_path, test_data_path = data_ingestion.initate_data_ingestion()

    transformation_config = DataTransformationConfig(pipeline_config=pipeline_config_obj)
    data_transformation = DataTransformation(transformation_config=transformation_config)
    train_arr, test_arr, preprocessor_obj_file_path = data_transformation.initiate_data_transformation(
        train_path=train_data_path, test_path= test_data_path
    )

    trainer_config = ModelTrainerConfig(pipeline_config=pipeline_config_obj)
    model_trainer = ModelTrainer(trainer_config=trainer_config)
    model_r2_score = model_trainer.initiate_model_trainer(
        train_array=train_arr, test_array=test_arr
    )
    print(model_r2_score)
