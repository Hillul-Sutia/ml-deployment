import os
import sys 
from dataclasses import dataclass

from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression


from sklearn.ensemble import (
    AdaBoostRegressor,
    GradientBoostingRegressor,
    RandomForestRegressor
)

from catboost import CatBoostRegressor
from xgboost import XGBRegressor

from sklearn.metrics import r2_score

from src.entity.config_entity import ModelTrainerConfig
from src.utils import save_object, evaluate_models
from src.exception import CustomException 
from src.logger import logging

class ModelTrainer:
    def __init__(self,trainer_config : ModelTrainerConfig) -> None:
        self.trainer_config = trainer_config
        os.makedirs(self.trainer_config.pipeline_config.final_models_dir_path, exist_ok=True)

    def initiate_model_trainer(self, train_array, test_array):
        try:
            logging.info('Split training and test input data')
            X_train, y_train, X_test, y_test = (
                train_array[:,:-1], train_array[:,-1],
                test_array[:,:-1],test_array[:, -1]
            )

            models = {
                'Random Forest': RandomForestRegressor(),
                'Decision Tree': DecisionTreeRegressor(),
                'Gradient Boosting': GradientBoostingRegressor(),
                'Linear Regression': LinearRegression(),
                'XGBRegressor': XGBRegressor(),
                'CatBoost Regressor': CatBoostRegressor(verbose=False,allow_writing_files=False),
                'Adaboost Regressor': AdaBoostRegressor()
            }

            params = {
                'Random Forest': {
                    'n_estimators': [8,16,32,64,128,256]
                },
                'Decision Tree':{
                    'criterion':['squared_error','friedman_mse','absolute_error', 'poisson']
                },
                'Gradient Boosting':{
                    'learning_rate':[.1,.01,.05,.001],
                    'subsample':[0.6,0.7,.75,0.85,0.9],
                    'n_estimators' : [8,16,32,64,128,256]
                },
                'Linear Regression':{},
                'XGBRegressor':{
                    'learning_rate':[.1,.01,.05,.001],
                    'n_estimators':[8,16,32,64,128,256]
                },
                'CatBoost Regressor':{
                    'depth': [6,8,10],
                    'learning_rate':[.01,0.05,0.1],
                    'iterations':[30,50, 100]
                },
                'Adaboost Regressor':{
                    'learning_rate': [.1,.01,.05,.001],
                    'n_estimators':[8,16,32,64,128,256]
                }
            }

            model_report : dict = evaluate_models(
                X_train=X_train, y_train=y_train, X_test= X_test, y_test= y_test,
                models=models, params=params
            )

            # Best Model name and r2 score
            best_model_name, best_model_score = max(model_report.items(), key=lambda item: item[1])

            best_model_obj = models[best_model_name]

            if best_model_score < 0.6:
                raise CustomException('No Best Model Found',sys)

            logging.info(f"Best model found on both training and testing dataset : {best_model_name}, r2_score :{best_model_score}")

            save_object(
                file_path= os.path.join(self.trainer_config.model_trainer_dir_path,'model.pkl'),
                obj = best_model_obj
            )

            save_object(
                file_path = os.path.join(self.trainer_config.pipeline_config.final_models_dir_path,'model.pkl'),
                obj = best_model_obj
            )

            predicted = best_model_obj.predict(X_test)
            r2_square = r2_score(y_test, predicted)

            return r2_square
        
        except Exception as e:
            raise CustomException(e, sys)
