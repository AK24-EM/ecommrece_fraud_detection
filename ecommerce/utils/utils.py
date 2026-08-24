import os
import sys
import yaml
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


