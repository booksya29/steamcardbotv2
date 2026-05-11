import logging
import sys
from modules.base_dir import BASE_DIR

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)


formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')


file_handler = logging.FileHandler(
    BASE_DIR / 'data' / 'logs.log', 
    encoding='utf-8'
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)


console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)
console_handler.setLevel(logging.DEBUG) 


logger.addHandler(file_handler)
logger.addHandler(console_handler)