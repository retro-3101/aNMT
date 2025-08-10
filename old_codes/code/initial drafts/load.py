import os
import mysql.connector
import scipy.io as sio

conn = mysql.connector.connect(
    host='localhost',
    database='anmt',
    user='root',
    password='admin'
)

class Loader:
    def __init__(self, directory):
        self.folder_info = []
        self.items = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isdir(item_path):
                self.folder_info.append(item_path)
                self.items.append(item)
    
    def user_table(self):
        cursor = conn.cursor()
        for item in self.items:
            parts = item.split('_')
            tbname = '_'.join([parts[1], parts[2]])
            
            insert_query = f"INSERT INTO users (user_id, {parts[1]}) VALUES (%s, %s)"
            values = (parts[0], parts[2])
            
            create_table_query = f"""CREATE TABLE IF NOT EXISTS {tbname} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                mat_file VARCHAR(50),
                side VARCHAR(255),
                x FLOAT,
                y FLOAT,
                z FLOAT,
                timestamp INT
            )"""
            
            cursor.execute(create_table_query)
            cursor.execute(insert_query, values)
        
        conn.commit()
        cursor.close()
    
    def insert_data(self):
        cursor = conn.cursor()

        for i in range(len(self.folder_info)):
            parts = self.items[i].split('_')  # Move parts assignment inside the loop
            
            for files in os.listdir(self.folder_info[i]):
                file_path = os.path.join(self.folder_info[i], files)
                matdata = sio.loadmat(file_path)

                for side_name in ['LT_KNEE_ANGLE', 'RT_KNEE_ANGLE']:
                    insert_values = []  # Reset insert_values for each side

                    print(side_name,files,self.folder_info[i]) # for error checking
                    
                    for j in range(len(matdata[side_name][0][0])):
                        
                        values = (files, side_name, matdata[side_name][0][0][j][0], matdata[side_name][0][0][j][1], matdata[side_name][0][0][j][2], j+1)
                        insert_values.append(values)
                    
                    # Generate the insert query inside this loop
                    insert_query = f"INSERT INTO {'_'.join([parts[1], parts[2]])} (mat_file, side, x, y, z, timestamp) VALUES (%s, %s, %s, %s, %s, %s)"
                    cursor.executemany(insert_query, insert_values)
        
        conn.commit()
        cursor.close()

# Initialize the loader
data_loader = Loader('C:\\Users\\aksha\\Desktop\\aNMT\\MRI-Pre')

# Create user tables
data_loader.user_table()

# Insert data into tables
data_loader.insert_data()

# Close the database connection
conn.close()

