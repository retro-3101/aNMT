#Importing required libraries
import os
import mysql.connector
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

conn = mysql.connector.connect(
    host='localhost',
    database='anmt',
    user='root',
    password='admin'
)

class DataPlotter:
    def __init__(self, conn):
        self.conn = conn

    def extract_data(self, side, mat_file, table_name):
        cursor = self.conn.cursor()
        
        query = f"SELECT x, y, z, timestamp FROM {table_name} WHERE mat_file = '{mat_file}' AND side = '{side}'"
        cursor.execute(query)
        data = cursor.fetchall()
        cursor.close()

        self.t = [entry[3] for entry in data]
        self.x = [entry[0] for entry in data]
        self.y = [entry[1] for entry in data]
        self.z = [entry[2] for entry in data]

    def peaks(self):
        smoothed_data = np.convolve(self.x, np.ones(5)/5, mode='valid')  # Simple moving average for smoothing

        self.peaks, _ = find_peaks(self.x, distance=120)  # distance parameter may need tuning

        inverted_x = [-self.x[i] for i in range(len(self.x))]
        self.troughs, _ = find_peaks( inverted_x, distance=120)  # find troughs by inverting the data

        self.post_processing(10)

    def post_processing(self,threshold):

        self.extremes = np.concatenate((self.peaks,self.troughs))
        self.extremes = np.sort(self.extremes)
        self.processed_extreme = []

        for i in range(len(self.extremes)-1):

            if(abs(self.x[self.extremes[i]]-self.x[self.extremes[i+1]]) > threshold):
                self.processed_extreme.append(self.extremes[i])
        

    def plot_data(self):
        self.peaks()  # Call the peaks method to populate self.peaks and self.troughs
        plt.plot(self.t,self.x,label="saggital plane")
        #plt.scatter([self.t[i] for i in self.peaks], [self.x[i] for i in self.peaks], marker='x', color='red')
        #plt.scatter([self.t[i] for i in self.troughs], [self.x[i] for i in self.troughs], marker='x', color='red')
        plt.scatter([self.t[i] for i in self.processed_extreme], [self.x[i] for i in self.processed_extreme], marker='x', color='red')
        plt.xlabel('timestamp')
        plt.ylabel('angle')
        plt.legend()
        plt.show()

        print("no of squats : ",int(len(self.processed_extreme)/2))
        


plotter = DataPlotter(conn)
plotter.extract_data(side='LT_KNEE_ANGLE', mat_file='CKC_L.mat', table_name='r01_058')

plotter.plot_data()
