#Importing required libraries
import os
import mysql.connector
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from metrics import DataPlotter

conn = mysql.connector.connect(
    host='localhost',
    database='anmt',
    user='root',
    password='admin'
)

# Initialize the data plotter
data_plotter = DataPlotter(conn)

# Example usage:
table_name = 'r01_092'
side = 'LT_KNEE_ANGLE'
mat_file = 'CKC_L.mat'  # Replace with the actual mat_file name
data_plotter.plot_data(side, mat_file,table_name)