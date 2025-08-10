import scipy.io as sio
import os
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks
from scipy.fft import fft, fftfreq
import matplotlib.pyplot as plt
import mysql.connector
from scipy.signal import butter, filtfilt

mat = sio.loadmat('C://Users//aksha//Desktop//anmt//MRI-Pre//aNMT308_R01_006_pre//CKC_BL_2.mat')
#mat = sio.loadmat('C://Users//aksha//Desktop//anmt//MRI-Post//aNMT396_R01_035_post//CKC_BL_1.mat')
#mat = sio.loadmat('C://Users//aksha//Desktop//anmt//disc//Disc_033//CKC_BL_2.mat')
#aNMT396_R01_035_pre CKC_BL_2.mat LT_KNEE_ANGLE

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
        
    def peak_finder(self):
        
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
        
        peaks, _ = find_peaks(self.x, distance=0.7*dist)  # distance parameter may need tuning
        #print(self.peaks)
        inverted_x = [-self.x[i] for i in range(len(self.x))]
        troughs, _ = find_peaks( inverted_x, distance=0.7*dist)  # find troughs by inverting the data
        
        self.plot_data(troughs,peaks)
        self.post_processing(peaks,troughs,dist)
        
    def post_processing(self,peaks,troughs,dist):

        self.extremes = np.concatenate((peaks,troughs)) # type: ignore
        self.extremes = np.sort(self.extremes)
        self.processed_extreme = [x for x in self.extremes if x>= 3600]
        self.extremes = [x for x in self.processed_extreme]

        for i in range(len(self.extremes)-1):

            if(abs(self.x[self.extremes[i]]-self.x[self.extremes[i+1]]) < 1):
                self.processed_extreme.remove(self.extremes[i+1])
           
        #self.plot_data(self.processed_extreme,[])    
        
        #moving average
        length = 2
        angles = [self.x[i] for i in self.processed_extreme]
        padded_lst = np.pad(angles, (length-1, 0), mode='constant', constant_values=statistics.mean(angles[:length-1]))
        weights = np.repeat(1.0, length) / length
        result = np.convolve(padded_lst, weights, 'valid')
        
        
        #classifying min and max
        self.mx = []
        self.mn = []
        
        for i in range(len(result)):
            if result[i] > angles[i]:
                if self.processed_extreme[i] in troughs:
                    self.mx.append(self.processed_extreme[i])
        
        #self.plot_data(self.mx,self.mn)
        
        for i in range(len(self.mx)-1):
            if self.mx[i+1]-self.mx[i] < 2*dist:
                for item in peaks:
                    if item > self.mx[i] and item < self.mx[i+1]:
                        if self.x[item] > self.x[self.mx[i]] and self.x[item] > self.x[self.mx[i+1]]:
                            self.mn.append(item)
                        break
                
        
        self.plot_data(self.mx,self.mn)
        


    def plot_data(self,x_max,x_min):
        
        plt.plot([self.t[i]/120 for i in range(len(self.x))],self.x,label="saggital plane")
        plt.scatter([self.t[i]/120 for i in x_max], [self.x[i] for i in x_max], marker='x', color='red')
        plt.scatter([self.t[i]/120 for i in x_min], [self.x[i] for i in x_min], marker='x', color='blue')
        plt.xlabel('timestamp')
        plt.ylabel('angle')
        plt.legend()
        plt.show()
        
        
obj = DataPlotter(a1,b1,c1)
obj.peak_finder()