import os
import sys

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


from src.logger import logging
from src.utils import save_object
from src.exception import CustomException
from src.entity.config_entity import DataTransformationConfig

class DataTransformation:
    def __init__(self, transformation_config: DataTransformationConfig) -> None:
        self.data_transformation_config = transformation_config

        os.makedirs(self.data_transformation_config.data_transformation_dir_path, exist_ok=True)
        os.makedirs(self.data_transformation_config.pipeline_config.final_models_dir_path,exist_ok=True)

    def get_data_transformer_object(self):
        '''
        This function is responsible for data transformation (feature engineering)
        '''
        try:
            numerical_columns = ['writing_score','reading_score']
            categorical_columns = ['gender', 'race_ethnicity', 'parental_level_of_education','lunch', 'test_preparation_course']
            num_pipeline = Pipeline(
                steps=[
                    ('imputer', SimpleImputer(strategy='median')),
                    ('scaler', StandardScaler())
                ]
            )

            cat_pipeline = Pipeline(
                steps=[
                    ('imputer', SimpleImputer(strategy='most_frequent')),
                    ('one_hot_encoder', OneHotEncoder())
                ]
            )

            logging.info("Numerical and Catorical Column processing pipeline instantiated")
            preprocessor = ColumnTransformer(
                [
                    ('num_pipeline', num_pipeline, numerical_columns),
                    ('cat_pipeline', cat_pipeline, categorical_columns)
                ]
            )

            return preprocessor

        except Exception as e:
            raise CustomException(e, sys)

    def initiate_data_transformation(self, train_path, test_path):
        """
        basically implements feature engineering converts to numpy array
        """
        try:
            train_df = pd.read_csv(train_path)
            test_df = pd.read_csv(test_path)

            logging.info('Read Train and Test Data Completed')
            logging.info('Obtaining preprocessing object')

            preprocessing_obj = self.get_data_transformer_object()
            target_column = 'math_score'

            X_train = train_df.drop(columns=[target_column], axis=1)
            y_train = train_df[target_column]

            X_test = test_df.drop(columns=[target_column], axis = 1)
            y_test = test_df[target_column]

            logging.info(
                f"Applying preprocessing object on training dataframne and testing dataframe"
            )

            X_train_arr = preprocessing_obj.fit_transform(X_train)
            X_test_arr = preprocessing_obj.transform(X_test)

            train_arr = np.c_[X_train_arr, np.array(y_train)]
            test_arr = np.c_[X_test_arr, np.array(y_test)]

            save_object(
                file_path =self.data_transformation_config.preprocessor_obj_file_path,
                obj = preprocessing_obj
            )

            save_object(
                file_path = os.path.join(self.data_transformation_config.pipeline_config.final_models_dir_path,'preprocessor.pkl'),
                obj = preprocessing_obj
            )

            return (
                train_arr,
                test_arr,
                self.data_transformation_config.preprocessor_obj_file_path
            )

        except Exception as e:
            raise CustomException(e, sys)