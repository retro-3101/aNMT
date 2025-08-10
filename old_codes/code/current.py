import scipy.io as sio
import os
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

class DataPlotter:
    def __init__(self, a,b,c):
        self.x = a
        self.y = b
        self.z = c
        self.t = [i+1 for i in range(len(self.x))]

    def peaks(self):
        smoothed_data = np.convolve(self.x, np.ones(5)/5, mode='valid')  # Simple moving average for smoothing

        self.peaks, _ = find_peaks(self.x, distance=120)  # distance parameter may need tuning

        inverted_x = [-self.x[i] for i in range(len(self.x))]
        self.troughs, _ = find_peaks( inverted_x, distance=120)  # find troughs by inverting the data

        self.post_processing(5)

    def post_processing(self,threshold):

        self.extremes = np.concatenate((self.peaks,self.troughs)) # type: ignore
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
        plt.scatter([self.t[i] for i in self.processed_extreme], [self.x[i] for i in self.processed_extreme], marker='x', color='red') # type: ignore
        plt.xlabel('timestamp')
        plt.ylabel('angle')
        plt.legend()
        plt.show()

        print("no of squats : ",int(len(self.processed_extreme)/2))
        
        
        
class load_it:
    
    def __init__(self,folder):
        
        self.folder_info = []
        self.items = []
        for item in os.listdir(folder):
            item_path = f"{folder}//{item}"
            if os.path.isdir(item_path):
                self.folder_info.append(item_path)
                self.items.append(item)   
                
    def extracter(self):
        
        stop = False
        
        for i in range(len(self.folder_info)):
            
            for files in os.listdir(self.folder_info[i]):
                
                file_path = os.path.join(self.folder_info[i] , files)
                matdata = sio.loadmat(file_path)
                
                if 'LT_KNEE_ANGLE' in matdata:
                    
                    print(self.items[i],files,'LT_KNEE_ANGLE')
                    a1 = []
                    b1 = []
                    c1 = []
                    for j in range(len(matdata['LT_KNEE_ANGLE'][0][0])):
                        
                        a1.append(matdata['LT_KNEE_ANGLE'][0][0][j][0])
                        b1.append(matdata['LT_KNEE_ANGLE'][0][0][j][1])
                        c1.append(matdata['LT_KNEE_ANGLE'][0][0][j][2])
                    
                    print(len(a1),len(b1),len(c1))

                    obj1 = DataPlotter(a1,b1,c1)
                    obj1.plot_data()
                
                        
                if 'RT_KNEE_ANGLE' in matdata:
                    
                    print(self.items[i],files,'RT_KNEE_ANGLE')
                    a2 = []
                    b2 = []
                    c2 = []
                    for j in range(len(matdata['RT_KNEE_ANGLE'][0][0])):
                        
                        a2.append(matdata['RT_KNEE_ANGLE'][0][0][j][0])
                        b2.append(matdata['RT_KNEE_ANGLE'][0][0][j][1])
                        c2.append(matdata['RT_KNEE_ANGLE'][0][0][j][2])
                        
                    obj2 = DataPlotter(a2,b2,c2)
                    obj2.plot_data()

                user_input = input("Do you want to continue? (yes/no): ")
                if user_input.lower() == 'no':
                    stop = True
                    break
            
            if stop:
                break
            
            
            
loaded = load_it('C://Users//aksha//Desktop//aNMT//MRI-Pre')
loaded.extracter()