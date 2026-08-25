import os
import sys
import yaml
import pickle
import numpy as np
from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging

def read_yaml_config(file_path):
    try:
        with open(file_path , 'rb') as file:
            return yaml.safe_load(file)
    except Exception as e:
        raise EcommerceFraudException(e, sys)

def write_yaml_config(file_path :str , content:object , replace:bool):
    try :
        if replace:
            if os.path.exists(file_path):
                os.remove(file_path)
            
        with open(file_path , 'w') as file:
            yaml.dump(content , file)
            
    except Exception as e:
        raise EcommerceFraudException(e, sys)

def save_numpy_arr_data(file_path : str , array: np.ndarray):
    try :
        dir_name = os.path.dirname(file_path)
        if dir_name != "":
            os.makedirs(dir_name , exist_ok=True)
        with open(file_path , 'wb') as file:
            np.save(file , array)
    except Exception as e:
        raise EcommerceFraudException(e, sys)

def load_numpy_arr_data(file_path : str):
    try :
        with open(file_path , 'rb') as file:
            return np.load(file)
    except Exception as e:
        raise EcommerceFraudException(e, sys)
    

def save_object(file_path : str , obj:object):
    try:
        dir_name = os.path.dirname(file_path)
        if dir_name != "":
            os.makedirs(dir_name , exist_ok=True)
        with open(file_path , 'wb') as file:
            pickle.dump(obj , file)
    except Exception as e:
        raise EcommerceFraudException(e, sys)

def load_object(file_path : str):
    try :
        with open(file_path , 'rb') as file:
            return pickle.load(file)
    except Exception as e:
        raise EcommerceFraudException(e, sys)
    
