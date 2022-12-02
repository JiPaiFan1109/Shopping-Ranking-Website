import os
import logging
import sys


path = 'GoodBuyLogging'
file= 'GoodBuy.log'


def get_logger(name):
    logger = logging.getLogger(name)
    if os.path.exists(path):
        pass
    else:
        os.mkdir(path)
    formatter = logging.Formatter('%(asctime)s %(levelname)-8s: %(message)s')
    file_handler = logging.FileHandler("%s/%s" % (path, file))
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.formatter = formatter
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.setLevel(logging.DEBUG)
    return logger

