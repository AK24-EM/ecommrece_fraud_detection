import logging 
import os 
from datetime import datetime
log_file = f"{datetime.now().strftime('%Y-%m-%d')}_{datetime.now().strftime('%H-%M-%S')}.log"
log_file_path = os.path.join(os.getcwd(), "logs")
os.makedirs(log_file_path , exist_ok=True)

LOG_PATH_FILE = os.path.join(log_file_path , log_file)

logging.basicConfig(
    filename=LOG_PATH_FILE,
    format='[%(asctime)s] %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO

)