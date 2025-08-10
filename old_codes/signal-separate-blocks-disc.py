#30-12-2023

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

# metrics class takes input of processed peaks and finds no of cycles in each block and other important metrics and returns them to update_table
# based on the peaks and troughs other min and max points from y-axis are also found
class metrics:
    
    def __init__(self,x,y,mx,mn,processed_extremes,side,mat_file,subject):
        
        self.x = x
        self.y = y
        self.mx = mx
        self.mn = mn
        self.processed_extreme = processed_extremes
        self.side = side
        self.mat_file = mat_file.split('.')[0]
        self.subject = subject
    
    def dict_of_data(self):
        
        ext_x = []
        con_x = []
        start = []
        start_time = []
        mid = []
        mid_time = []
        end = []
        end_time = []
        min_y = []
        max_y = []
        ext_y = []
        cycles = []
        if(len(self.mx) == 0 or len(self.mn) == 0):
            return
        
        for i in range(len(self.mn)):
            for j in range(len(self.mx)-1):
                if(self.mn[i]>self.mx[j] and self.mn[i]<self.mx[j+1]):
                    #for saggital
                    start.append(-self.x[self.mx[j]])
                    start_time.append(self.mx[j])
                    mid.append(-self.x[self.mn[i]])
                    mid_time.append(self.mn[i])
                    end.append(-self.x[self.mx[j+1]])
                    end_time.append(self.mx[j+1])
                    ext_x.append(abs(start[-1]-mid[-1]))
                    con_x.append(abs(mid[-1]-end[-1]))
                    break
        
        if(self.side == 'RT_KNEE_ANGLE'):
            for i in range(len(self.mx)-1):
                if(abs(self.mx[i]-self.mx[i+1])>800):
                    continue
            
                interval = self.y[self.mx[i]:self.mx[i+1]+1]
                max_y.append(max(interval))
                min_y.append(min(interval))
        
        else:
            for i in range(len(self.mx)-1):
                if(abs(self.mx[i]-self.mx[i+1])>800):
                    continue
                
                interval = self.y[self.mx[i]:self.mx[i+1]+1]
                max_y.append(-min(interval))
                min_y.append(-max(interval))
        
        count = 0
        for i in range(len(self.mn)):
            if i == len(self.mn)-1:
                count+=1
                cycles.append(count)
            elif(abs(self.mn[i+1]-self.mn[i])>900):
                count+=1
                cycles.append(count)
                count = 0
            else:
                count+=1
        
        print(cycles)
        
        ext_y = [max_y[i]-min_y[i] for i in range(len(max_y))]
        
        while(len(cycles) < 4):
            cycles.append(cycles[-1])
        
        return ext_x, con_x, start, start_time, mid, mid_time, end, end_time, ext_y, min_y, max_y 

# DataPlotter class does the main processing of the time series to retrieve relevant data   
class DataPlotter:
    def __init__(self, a,b,c):
        # time series data is loaded into x y and z , t is the time stamps
        self.x = a
        self.y = b
        self.z = c
        self.t = [i+1 for i in range(len(self.x))]
    
    # method to find the peaks in the time series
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
        
        # code below is commented which could be used to plot the peaks before any postprocessing is done
        #self.plot_data(troughs,peaks)
        
        # once peaks are found data is taken to post processing
        self.post_processing(peaks,troughs,dist)
    
    # method to post process the data    
    def post_processing(self,peaks,troughs,dist):
        
        # self.extremes contain both the peaks and troughs
        self.extremes = np.concatenate((peaks,troughs)) # type: ignore
        self.extremes = np.sort(self.extremes)
        # first few time stamps removed as a threshold since it's resting phase
        self.processed_extreme = [x for x in self.extremes if x>= 3600]
        self.extremes = [x for x in self.processed_extreme]

        for i in range(len(self.extremes)-1):
            # removes the noise during rest phase between blocks when the amplitude is less than 1
            if(abs(self.x[self.extremes[i]]-self.x[self.extremes[i+1]]) < 1):
                self.processed_extreme.remove(self.extremes[i+1])
           
        #self.plot_data(self.processed_extreme,[])    
        
        #moving average done to classify peaks and troughs again in the data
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
                temp = []
                temp_time = []
                for item in peaks:
                    if item > self.mx[i] and item < self.mx[i+1]:
                        temp_time.append(item)
                        temp.append(self.x[item])
                if len(temp) > 0:
                    max_index = temp.index(max(temp))
                    if self.x[temp_time[max_index]] > self.x[self.mx[i]] and self.x[temp_time[max_index]] > self.x[self.mx[i+1]]:
                        self.mn.append(temp_time[max_index])
                
        
        self.plot_data(self.mx,self.mn)
        # self.mx and self.mn contain the indices of maxima and minima

    # this plots the data with the indices of maxima and minima
    def plot_data(self,x_max,x_min):
        
        plt.plot([self.t[i]/120 for i in range(len(self.x))],self.x,label="saggital plane")
        plt.scatter([self.t[i]/120 for i in x_max], [self.x[i] for i in x_max], marker='x', color='red')
        plt.scatter([self.t[i]/120 for i in x_min], [self.x[i] for i in x_min], marker='x', color='blue')
        plt.xlabel('timestamp')
        plt.ylabel('angle')
        plt.legend()
        plt.show()
        
    def update_table(self,subject,mat_file,side):
        
        # connection to the database on localhost
        self.conn = mysql.connector.connect(
            host='localhost',
            database='disc-metrics-30-12-2023',
            user='root',
            password='admin'
        )
        
        cursor = self.conn.cursor()
        
        cursor.execute(f"SHOW TABLES LIKE '{subject}-{mat_file}-{side}'")
        
        existence = cursor.fetchone()
        
        if(existence == None):
            metric  = metrics(self.x,self.y,self.mx,self.mn,self.processed_extreme,side,mat_file,subject)
            ext_x, con_x, start, start_time, mid, mid_time, end, end_time, ext_y, min_y, max_y = metric.dict_of_data()
            table_name = f"`{subject}-{mat_file}-{side}`" # example : Disc_033-ckc_bl_1.mat-lt_knee_angle
            
            cursor.execute(f"CREATE TABLE {table_name} (id INT AUTO_INCREMENT PRIMARY KEY, ext_x DECIMAL(10, 4), con_x DECIMAL(10, 4), start DECIMAL(10, 4), start_time DECIMAL(10, 4), mid DECIMAL(10, 4),mid_time DECIMAL(10, 4), end DECIMAL(10, 4), end_time DECIMAL(10, 4), ext_y DECIMAL(10, 4), min_y DECIMAL(10, 4), max_y DECIMAL(10,4))")
            
            minimum = min(len(ext_x),len(con_x),len(start),len(mid),len(end),len(ext_y),len(min_y),len(max_y))
            for i in range(minimum):
                cursor.execute(f"INSERT INTO {table_name} (ext_x, con_x, start, start_time, mid, mid_time, end, end_time, ext_y, min_y, max_y) VALUES (CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)), CAST(%s AS DECIMAL(10, 4)))", (float(ext_x[i]),float(con_x[i]),float(start[i]),float(start_time[i]),float(mid[i]),float(mid_time[i]),float(end[i]),float(end_time[i]),float(ext_y[i]),float(min_y[i]),float(max_y[i])))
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
        return [ext_x_mean,ext_x_std,con_x_mean,con_x_std,start_mean,start_std,mid_mean,mid_std,end_mean,end_std,ext_y_mean,ext_y_std,min_y_mean,min_y_std,max_y_mean,max_y_std]

# load_it extracts time series data from the mat files in the given folder
class load_it:
    
    def __init__(self,folder):
        
        self.folder_info = [] # contains file path of each subject
        self.items = [] # contains the corresponding file name (ex- Disc_033)
        for item in os.listdir(folder):
            item_path = f"{folder}//{item}"
            if os.path.isdir(item_path):
                self.folder_info.append(item_path) 
                self.items.append(item)   

# extractor extracts the required data from the mat files for each subject from self.items         
    def extracter(self):
        
        stop = False
        average_matrix = []
        
        for i in range(len(self.folder_info)):
            
            # accessing the files in each subject's folder
            for files in os.listdir(self.folder_info[i]):
                
                file_path = os.path.join(self.folder_info[i] , files)
                matdata = sio.loadmat(file_path)
                
                if 'LT_KNEE_ANGLE' in matdata and files != 'CKC_R.mat':
                    
                    print(self.items[i],files,'LT_KNEE_ANGLE')
                    # a1 b1 c1 contain the timeseries data of the left knee
                    a1 = []
                    b1 = []
                    c1 = []
                    for j in range(len(matdata['LT_KNEE_ANGLE'][0][0])):
                        
                        a1.append(matdata['LT_KNEE_ANGLE'][0][0][j][0])
                        b1.append(matdata['LT_KNEE_ANGLE'][0][0][j][1])
                        c1.append(matdata['LT_KNEE_ANGLE'][0][0][j][2])

                    obj1 = DataPlotter(a1,b1,c1)
                    obj1.peak_finder()
                    # once peaks are found the update_table routine is run to update the sql database
                    # this part of the code can be changed to update the changes to a csv file for convienence
                    left_data = obj1.update_table(self.items[i],files,'LT_KNEE_ANGLE') # files is 'CKC_L.mat'
                
                        
                if 'RT_KNEE_ANGLE' in matdata and files != 'CKC_L.mat':
                    
                    print(self.items[i],files,'RT_KNEE_ANGLE')
                    # a1 b1 c1 contain the timeseries data of the right knee
                    a2 = []
                    b2 = []
                    c2 = []
                    for j in range(len(matdata['RT_KNEE_ANGLE'][0][0])):
                        
                        a2.append(matdata['RT_KNEE_ANGLE'][0][0][j][0])
                        b2.append(matdata['RT_KNEE_ANGLE'][0][0][j][1])
                        c2.append(matdata['RT_KNEE_ANGLE'][0][0][j][2])
                        
                    obj2 = DataPlotter(a2,b2,c2)
                    obj2.peak_finder()
                    right_data = obj2.update_table(self.items[i],files,'RT_KNEE_ANGLE')
                
                if left_data is None:
                    left_data = [0 for i in range(20)]
                    
                if right_data is None :
                    right_data = [0 for i in range(20)]
                
                print(left_data,right_data)
           

loaded = load_it('C://Users//aksha//Desktop//aNMT//disc')
loaded.extracter()