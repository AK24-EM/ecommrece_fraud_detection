import os
from ecommerce.logging.loggers import logging

def error_message_details(errors , error_detail):
    _, _, exc_tb = error_detail.exc_info()
    file_name = exc_tb.tb_frame.f_code.co_filename
    line_no = exc_tb.tb_lineno
    error_message = "Error occured in file {0} at line {1} : {2}".format(file_name , line_no , str(errors))
    return error_message

class EcommerceFraudException(Exception):
    def __init__(self , error_message, error_detail):
        super().__init__(error_message)
        self.error_message = error_message_details(error_message , error_detail)
        logging.info("Exception esatblished successfully")
    def __str__(self):
        return self.error_message