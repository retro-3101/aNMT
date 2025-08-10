## signal-separate-blocks
This is the primary final code and rest of the codes are draft of various iterations used during the time of project
signal-separate-blocks is written as 3 code files for using it separately with each directory 1.MRI-Pre 2.MRI-Post 3.Disc

The code retrieves data from the .mat files and finds the required peaks and troughs and writes it to an sql database
Manual check has to be done when it is being written to the sql table since there might be some unwanted points or some points missing
these has to be manually updated in the sql table
simultaneously the code also stores the average metrics of each graph and writes them separately to a excel sheet in the end

## aNMT_final
this folder contains the recent processing after all the data from the sql database was extracted into csv files in the folder 'processed'
'y-axis-time-stamped' folder contains the ipynb used to generate new csv files from the old one with the extra time stamps for min_y and max_y
