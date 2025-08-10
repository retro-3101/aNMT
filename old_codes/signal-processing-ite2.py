import scipy.io as sio
import os
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks
from scipy.fft import fft, fftfreq
import matplotlib.pyplot as plt
import mysql.connector
import statistics
from scipy.signal import butter, filtfilt


mat = sio.loadmat('C://Users//aksha//Desktop//anmt//MRI-Pre//aNMT316_R01_040_pre//CKC_BL_1.mat')
#aNMT308_R01_006_post CKC_BL_1.mat LT_KNEE_ANGLE

a1 = []
b1 = []
c1 = []
for j in range(len(mat['LT_KNEE_ANGLE'][0][0])):
    
    a1.append(mat['LT_KNEE_ANGLE'][0][0][j][0])
    b1.append(mat['LT_KNEE_ANGLE'][0][0][j][1])
    c1.append(mat['LT_KNEE_ANGLE'][0][0][j][2])
    

class DataPlotter:
    def __init__(self, a,b,c):
        self.x = a
        self.y = b
        self.z = c
        self.t = [i+1 for i in range(len(self.x))]

    def peaks(self):

        # Perform FFT on self.x
        fft_values = fft(self.x)
        frequencies = fftfreq(len(self.x), 1 / (self.t[1] - self.t[0]))

        '''
        # Plot the results
        plt.figure(figsize=(12, 6))
        plt.plot(frequencies, np.abs(fft_values))
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Amplitude')
        plt.title('FFT of Time Series Data using scipy.fft module')
        plt.grid(True)
        plt.show()
        '''

        # Find the index of the maximum amplitude above 0.0025
        index = np.argmax(np.abs(fft_values[(frequencies > 0.0025)]))

        # Get the corresponding frequency
        data_frequency = frequencies[(frequencies > 0.0025)][index]
        max_frequency = 2*data_frequency 
           
        #print("Frequency with maximum amplitude above 0.0025: ", max_frequency)   #for checking the frequency being found for the knee flection
        dist = 1/data_frequency
        

        # Define the filter parameters
        order = 4  # Filter order
        fs = 1 / (self.t[1] - self.t[0])  # Sample rate
        nyquist = 0.5 * fs
        cutoff = 0.0025  # Cutoff frequency
        low = max_frequency - cutoff  # Lower cutoff frequency
        high = max_frequency + cutoff  # Upper cutoff frequency
        low /= nyquist
        high /= nyquist
        
        # Apply Butterworth filter
        b, a = butter(order, high)
        filtered_x = filtfilt(b, a, self.x)
        
        
        # Plot the results
        plt.figure(figsize=(12, 6))
        plt.plot(self.t, self.x, label='Original')
        plt.plot(self.t, filtered_x, label='Filtered')
        plt.xlabel('Time')
        plt.ylabel('Amplitude')
        plt.title('Butterworth Filter')
        plt.legend()
        plt.grid(True)
        plt.show()
        
        self.peaks, _ = find_peaks(self.x, distance=0.7*dist)  # distance parameter may need tuning
        #print(self.peaks)
        inverted_x = [-self.x[i] for i in range(len(self.x))]
        self.troughs, _ = find_peaks( inverted_x, distance=0.7*dist)  # find troughs by inverting the data

        self.post_processing(5)

        return filtered_x

    def post_processing(self,threshold):

        self.extremes = np.concatenate((self.peaks,self.troughs)) # type: ignore
        self.extremes = np.sort(self.extremes)
        self.processed_extreme = []

        for i in range(len(self.extremes)-1):

            if(abs(self.x[self.extremes[i]]-self.x[self.extremes[i+1]]) > threshold):
                self.processed_extreme.append(self.extremes[i])
        
        #moving average
        length = 30
        angles = [self.x[i] for i in self.processed_extreme]
        padded_lst = np.pad(angles, (length-1, 0), mode='constant', constant_values=statistics.mean(angles[:length-1]))
        weights = np.repeat(1.0, length) / length
        result = np.convolve(padded_lst, weights, 'valid')
        
        
        #classifying min and max
        self.mx = []
        self.mn = []
        
        for i in range(len(result)):
            if result[i] > angles[i]:
                self.mx.append(self.processed_extreme[i])
            else:
                self.mn.append(self.processed_extreme[i])
        
        angles_to_remove = []

        for i in range(len(self.mx)-1):
            if self.mx[i+1] - self.mx[i] > 800:
                for angle in self.mn:
                    if angle > self.mx[i] and angle < self.mx[i+1]:
                        #print(angle)
                        angles_to_remove.append(angle)

        for angle in angles_to_remove:
            self.mn.remove(angle)
        
        while(self.mn[0]<self.mx[0]):
            self.mn.remove(self.mn[0])
        
        while(self.mn[-1]>self.mx[-1]):
            self.mn.remove(self.mn[-1])

    def plot_data(self):
        filtered_x =self.peaks()  # Call the peaks method to populate self.peaks and self.troughs

        order1_data = np.diff(filtered_x)
        padded_order1 = np.pad(order1_data, (0,1), mode='constant', constant_values=0)
        plt.plot(self.t,self.x,label="saggital plane")
        plt.scatter([self.t[i] for i in self.mx], [self.x[i] for i in self.mx], marker='x', color='red') # type: ignore
        plt.scatter([self.t[i] for i in self.mn], [self.x[i] for i in self.mn], marker='x', color='blue')
        plt.plot(self.t,padded_order1,label="order 1 derivative")
        #plt.plot(self.t,self.y,label="saggital plane")
        #plt.scatter([self.t[i] for i in self.mx], [self.y[i] for i in self.mx], marker='x', color='red') # type: ignore
        #plt.scatter([self.t[i] for i in self.mn], [self.y[i] for i in self.mn], marker='x', color='blue')
        plt.xlabel('timestamp')
        plt.ylabel('angle')
        plt.legend()
        plt.show()
        
    def update_table(self,subject,mat_file,side):
        
        self.conn = mysql.connector.connect(
            host='localhost',
            database='test-check',
            user='root',
            password='admin'
        )
        
        cursor = self.conn.cursor()
        
        cursor.execute(f"SHOW TABLES LIKE '{subject}-{mat_file}-{side}'")
        
        existence = cursor.fetchone()
        
        if(existence == None):
            metric  = metrics(self.x,self.y,self.mx,self.mn,self.processed_extreme,side,mat_file,subject)
            ext_x, con_x, start, mid, end, ext_y, min_y, max_y, cycles = metric.dict_of_data()
            table_name = f"`{subject}-{mat_file}-{side}`"
            
            cursor.execute(f"CREATE TABLE {table_name} (id INT AUTO_INCREMENT PRIMARY KEY, ext_x DECIMAL(10, 4), con_x DECIMAL(10, 4), start DECIMAL(10, 4), mid DECIMAL(10, 4), end DECIMAL(10, 4), ext_y DECIMAL(10, 4), min_y DECIMAL(10, 4), max_y DECIMAL(10,4))")
            
            minimum = min(len(ext_x),len(con_x),len(start),len(mid),len(end),len(ext_y),len(min_y),len(max_y))
            for i in range(minimum):
                cursor.execute(f"INSERT INTO {table_name} (ext_x, con_x, start, mid, end, ext_y, min_y, max_y) VALUES (CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)))", (float(ext_x[i]),float(con_x[i]),float(start[i]),float(mid[i]),float(end[i]),float(ext_y[i]),float(min_y[i]),float(max_y[i])))
            self.conn.commit()
            
        cursor.close()
        #################    code for average values ############
        ext_x_mean = np.mean(ext_x)
        ext_x_std = np.std(ext_x)
        con_x_mean = np.mean(con_x)
        con_x_std = np.std(con_x)
        start_mean = np.mean(start)
        start_std = np.std(start)
        mid_mean = np.mean(mid)
        mid_std = np.std(mid)
        end_mean = np.mean(end)
        end_std = np.std(end)
        ext_y_mean = np.mean(ext_y)
        ext_y_std = np.std(ext_y)
        min_y_mean = np.mean(min_y)
        min_y_std = np.std(min_y)
        max_y_mean = np.mean(max_y)
        max_y_std = np.std(max_y)
        
        print(ext_x_mean,ext_x_std,con_x_mean,con_x_std,start_mean,start_std,mid_mean,mid_std,end_mean,end_std,ext_y_mean,ext_y_std,min_y_mean,min_y_std,max_y_mean,max_y_std)
        return [ext_x_mean,ext_x_std,con_x_mean,con_x_std,start_mean,start_std,mid_mean,mid_std,end_mean,end_std,ext_y_mean,ext_y_std,min_y_mean,min_y_std,max_y_mean,max_y_std,cycles[0],cycles[1],cycles[2],cycles[3]]



obj = DataPlotter(a1,b1,c1)
obj.plot_data()
#lister = obj.update_table('disc_034','ckc_bl_1.mat','rt_knee_angle')

#anmt309_r01_004_pre-ckc_bl_1.mat-lt_knee_angle