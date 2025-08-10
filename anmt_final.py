import scipy.io as sio
import matplotlib.pyplot as plt
import os.path as osp
import os
from anmt_helper import get_chunk_indices, get_cycle_indices, get_abduction_peaks_troughs, agg_data
import sqlite3
from typing import List, Tuple

def handle(folder:str, subject: str, file:str)-> Tuple[List[agg_data], str]:
    """Handle an individual file

    Args:
        folder (str): Folder
        subject (str): subject
        file (str): specific file name

    Returns:
        List[agg_data]: List of rows of database
    """
    logging = ""
    file_name = osp.join(folder, subject, file)
    matdata = sio.loadmat(file_name)
    
    ret = []
    if file.find("BL")!=-1:
        angles = ["RT_KNEE_ANGLE", "LT_KNEE_ANGLE"]
    else:
        if file.find("R")!=-1:
            angles = ["RT_KNEE_ANGLE"]
        else:
            if file.find("L")!=-1:
                angles = ["LT_KNEE_ANGLE"]
            else:
                return ret, logging
                #Not considering the final case
    
    for angle in angles:
        frame_rate = matdata["FRAME_RATE"][0,0][0,0]
        try:
            knee = matdata[angle][0][0]
        except KeyError:
            print(f"WARNING: {file_name} does not have data for {angle}")
            continue
        flexion = knee[:, 0]
        abduction = knee[:, 1]
        is_left = angle == "LT_KNEE_ANGLE"
        # print(f"reading: {file_name} for {angle}")
        chunk_indices, err = get_chunk_indices(flexion)
        # print(f"chunks: {folder} {subject} {file} {is_left} {[a for a in chunk_indices]}")

        if err is not None:
            print(f"ERROR: {folder} {subject} {file} {is_left} chunk-error {err}")
            continue
        # print(f"{chunk_indices}")
        for chunk_index_index, chunk_index in enumerate(chunk_indices):
            chunk_index_start, chunk_index_end = chunk_index[0], chunk_index[1]
            short_flexion = -(flexion[chunk_index_start:chunk_index_end])
            #This might not be right? # Future edit; yeah it was not right. This has been fixed in post-processing, however
            short_abduction = abduction[chunk_index_start:chunk_index_end]* (1 if is_left else -1) 
            try:
                cycles, _ , err= get_cycle_indices(short_flexion, frame_rate)

            except IndexError:
                print(f"cycles: {folder} {subject} {file} {is_left} {chunk_index_index}  cycle-error")
                plt.plot(short_flexion)
                plt.plot(flexion)
                plt.show()
                exit() 
                # This should not happen anymore
            if err is not None:
                # This doesnt happen anymore :D
                print(f"ERROR: {folder} {subject} {file} {is_left} {chunk_index_index} cycle-error {err}")
                continue
            for cycle_index_index, cycle_index in enumerate(cycles):
                cycle_start = cycle_index[0]
                cycle_end = cycle_index[-1]
                cycle_flexion = short_flexion[cycle_start: cycle_end]
                cycle_abduction = short_abduction[cycle_start: cycle_end]
                # (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction)
                
                try:
                    (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction)
                    #Generating a row of the database
                    ob = agg_data(
                        project=folder,
                        subject=subject,
                        action_name=file,
                        is_left=is_left,
                        chunk=chunk_index_index,
                        cycle=cycle_index_index,
                        index_start=cycle_start+chunk_index_start,
                        index_end=chunk_index_start+cycle_end,
                        index_flexion_peak=chunk_index_start+cycle_index[1],
                        index_abduction_ROM_start=chunk_index_start+cycle_start+actual_abduction_ROM_start,
                        index_abduction_ROM_end=chunk_index_start+cycle_start+actual_abduction_ROM_end,
                        index_adduction_ROM_start=chunk_index_start+cycle_start+actual_adduction_ROM_start,
                        index_adduction_ROM_end=chunk_index_start+cycle_start+actual_adduction_ROM_end,
                        flexion_start=cycle_flexion[0],
                        flexion_end=cycle_flexion[-1],
                        flexion_peak=short_flexion[cycle_index[1]],
                        abduction_start=cycle_abduction[0],
                        abduction_end=cycle_abduction[-1],
                        abduction_ROM_start=cycle_abduction[actual_abduction_ROM_start],
                        abduction_ROM_end=cycle_abduction[actual_abduction_ROM_end],
                        adduction_ROM_start=cycle_abduction[actual_adduction_ROM_start],
                        adduction_ROM_end=cycle_abduction[actual_adduction_ROM_end]
                    )
                    ret.append(ob)
                    logging = logging + f"\n{folder}-{subject}-{file}-{is_left} {chunk_index_index} {cycle_index_index}"
                except IndexError:
                    #Does not happen anymore!
                    print(f"cycles: {folder} {subject} {file} {is_left} {chunk_index_index} {cycle_index_index} within-error")
                    # continue
                
    return ret, logging

if __name__=="__main__":
    con = sqlite3.connect("temp2.db")
    # con = sqlite3.connect("main.db")
    cur = con.cursor()
    main_folders = [r"disc", r"MRI-Post", r"MRI-Pre"]
    # main_folders = [r"disc"] # For debugging
    for folder in main_folders:
        for subject in os.listdir(folder):
            proper_folder_name = osp.join(folder, subject)
            if not osp.isdir(proper_folder_name):
                continue
            for file in os.listdir(proper_folder_name):
                db_queries, logging = handle(folder, subject, file)
                if db_queries is None:
                    print(f"ERROR: {folder} {subject} {file} unknown_error")
                    continue
                # print(db_queries)
                with open("what_the_heck.txt", "a") as f:
                    pass
                    # f.write(logging)
                if True: #I do not need to put these into the database all the time
                    cur.executemany("insert into aggragate values(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [val.get_tuple() for val in db_queries])
                    con.commit()




