import os
import sys

import pandas as pd

from src.logger import logging
from src.exception import CustomException

from src.entity.config_entity import DataIngestionConfig

from sklearn.model_selection import train_test_split


class DataIngestion:
    def __init__(self, ingestion_config: DataIngestionConfig) -> None:
        self.ingestion_config : DataIngestionConfig = ingestion_config
        
        os.makedirs(ingestion_config.ingestion_dir_path, exist_ok= True)

    def initate_data_ingestion(self):
        logging.info('Entered the data ingestion method or component')
        try:
            df = pd.read_csv('notebook\data\stud.csv')
            logging.info('Read the dataset as dataframe')

            logging.info('Train test split initiated')
            train_set, test_set = train_test_split( df , test_size= 0.2, random_state= 42)

            train_set.to_csv(self.ingestion_config.train_data_path, index = False, header = True)

            test_set.to_csv(self.ingestion_config.test_data_path, index = False, header = True)

            logging.info('Ingestion of the data is completed')

            return (
                self.ingestion_config.train_data_path,
                self.ingestion_config.test_data_path
            )
        
        except Exception as e:
            raise CustomException(e, sys)
