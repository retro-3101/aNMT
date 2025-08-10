import pandas as pd
import mysql.connector
import xlsxwriter

def cycle_finder(mn):
    cycles  = []
    count = 0
    for i in range(len(mn)):
        if i == len(mn)-1:
            count+=1
            cycles.append(count)
        elif(abs(mn[i+1]-mn[i])>900):
            count+=1
            cycles.append(count)
            count = 0
        else:
            count+=1
    
    
    while(len(cycles) < 4):
        cycles.append(cycles[-1])
    
    #print(cycles)
    
    cycles = cycles[:4]
    
    return cycles

conn = mysql.connector.connect(
    host='localhost',
    database='disc-metrics-30-12-2023',
    user='root',
    password='admin'
)

cursor = conn.cursor()

cursor.execute("SHOW TABLES;")
tables = cursor.fetchall()

tables = [entry[0] for entry in tables]

average_matrix = []

while tables:
    
    id, file_name, side = tables[0].split("-")

    if file_name != 'ckc_r.mat':
        left_name = f"{id}-{file_name}-lt_knee_angle"
        print(left_name)
        tables.remove(left_name)
        query = f"SELECT * FROM `{left_name}`;"
        df = pd.read_sql(query, conn)

        cycle_count = cycle_finder(list(df['mid_time']))

        ext_x_mean , ext_x_std = df['ext_x'].mean(), df['ext_x'].std()
        con_x_mean , con_x_std = df['con_x'].mean(), df['con_x'].std()
        start_mean , start_std = df['start'].mean(), df['start'].std()
        mid_mean , mid_std = df['mid'].mean(), df['mid'].std()
        end_mean , end_std = df['end'].mean(), df['end'].std()
        ext_y_mean , ext_y_std = df['ext_y'].mean(), df['ext_y'].std()
        min_y_mean , min_y_std = df['min_y'].mean(), df['min_y'].std()
        max_y_mean , max_y_std = df['max_y'].mean(), df['max_y'].std()
        
        left_data = [ext_x_mean, ext_x_std, con_x_mean, con_x_std, start_mean, start_std, mid_mean, mid_std, end_mean, end_std, ext_y_mean, ext_y_std, min_y_mean, min_y_std, max_y_mean, max_y_std,*cycle_count]
    
    if file_name != 'ckc_l.mat':
        right_name = f"{id}-{file_name}-rt_knee_angle"
        print(right_name)
        tables.remove(right_name)
        query = f"SELECT * FROM `{right_name}`;"
        df = pd.read_sql(query, conn)

        cycle_count = cycle_finder(list(df['mid_time']))

        ext_x_mean , ext_x_std = df['ext_x'].mean(), df['ext_x'].std()
        con_x_mean , con_x_std = df['con_x'].mean(), df['con_x'].std()
        start_mean , start_std = df['start'].mean(), df['start'].std()
        mid_mean , mid_std = df['mid'].mean(), df['mid'].std()
        end_mean , end_std = df['end'].mean(), df['end'].std()
        ext_y_mean , ext_y_std = df['ext_y'].mean(), df['ext_y'].std()
        min_y_mean , min_y_std = df['min_y'].mean(), df['min_y'].std()
        max_y_mean , max_y_std = df['max_y'].mean(), df['max_y'].std()
        
        right_data = [ext_x_mean, ext_x_std, con_x_mean, con_x_std, start_mean, start_std, mid_mean, mid_std, end_mean, end_std, ext_y_mean, ext_y_std, min_y_mean, min_y_std, max_y_mean, max_y_std,*cycle_count]
         
    if left_data is None:
        left_data = [0 for i in range(20)]
        
    if right_data is None:
        right_data = [0 for i in range(20)]
    
    #print(left_data,right_data)
    
    table_name = f"{id}-{file_name}"
    row = [table_name,*left_data,*right_data]
    
    average_matrix.append(row)

with xlsxwriter.Workbook('disc-30-12-2023.xlsx') as workbook:
    worksheet = workbook.add_worksheet()

    for row_num, data in enumerate(average_matrix):
        worksheet.write_row(row_num, 0, data)
           
        



        
        
        
        
        
        