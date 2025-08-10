import marimo

__generated_with = "0.8.9"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def imports():
    import marimo as mo
    import scipy.io as sio
    from scipy.signal import find_peaks, argrelextrema
    from scipy.fft import fft, fftfreq 
    import matplotlib.pyplot as plt
    import numpy as np
    import os.path as osp
    import os
    from itertools import batched
    import plotly.express as px
    import plotly.graph_objects as go
    import pandas as pd
    from anmt_helper import get_abduction_peaks_troughs, get_chunk_indices, get_cycle_indices, agg_data
    return (
        agg_data,
        argrelextrema,
        batched,
        fft,
        fftfreq,
        find_peaks,
        get_abduction_peaks_troughs,
        get_chunk_indices,
        get_cycle_indices,
        go,
        mo,
        np,
        os,
        osp,
        pd,
        plt,
        px,
        sio,
    )


@app.cell(hide_code=True)
def information(mo, os, osp):
    file_names = {}

    main_folders = [r"disc", r"MRI-Post", r"MRI-Pre"]
    for folder in main_folders:
        for person_folder in os.listdir(folder):
            proper_folder_name = osp.join(folder, person_folder)
            if not osp.isdir(proper_folder_name):
                continue
            for _file in os.listdir(proper_folder_name):
                # print(osp.join(proper_folder_name, _file))
                if _file in file_names:
                    file_names[_file].append(proper_folder_name)
                else:
                    file_names[_file] = [proper_folder_name]

    _format_text = map(lambda a: f"\n- {a}: {len(file_names[a])} {f'[{file_names[a][0]}]' if len(file_names[a])<3 else '' } ", file_names)
    _format_text =" ".join(list(_format_text))

    mo.md(f"""
    This cell was used to see all the file names; and there is only 5 i need to care about, of which 1 is a real outlier:\n
    {_format_text}\n
    This means I can identify the kind of file with a very simple string search; Checking is R, or L, or BL is there.\n
    The file marked HeadMove will not be read
    """)
    return (
        file_names,
        folder,
        main_folders,
        person_folder,
        proper_folder_name,
    )


@app.cell
def error_input():
    error_input: None| str ="""
    ERROR disc Disc_034 CKC_BL_1.mat False 0 fix_cycle
    """
    return error_input,


@app.cell(hide_code=True)
def sanitize_input(error_input):
    fix_cycle = False
    fix_chunk = False
    if error_input is not None:
        error_input_split = error_input.split()
        dir = error_input_split[1]
        subject = error_input_split[2]
        file = error_input_split[3]
        is_left = error_input_split[4]=="True"
        if "fix_cycle" in error_input_split:
            chunk_no = int(error_input_split[5])
            fix_cycle = True
            cycle_no = 4
        else:
            if "chunk-error" in error_input_split:
                fix_chunk = True
                chunk_no = 0
                cycle_no = 4
            else:
                chunk_no = int(error_input_split[5])
                if "cycle-error" in error_input_split:
                    pass
                if "within-error" in error_input_split:
                    cycle_no = int(error_input_split[6])
                else:
                    cycle_no = 4



    else:
        dir = "MRI-Pre"
        subject="aNMT346_R01_003_pre"
        file = "CKC_BL_1.mat"
        is_left = True
        chunk_no = 1
    return (
        chunk_no,
        cycle_no,
        dir,
        error_input_split,
        file,
        fix_chunk,
        fix_cycle,
        is_left,
        subject,
    )


@app.cell(hide_code=True)
def reading_file_and_init(
    dir,
    file,
    fix_chunk,
    fix_cycle,
    is_left,
    mo,
    osp,
    sio,
    subject,
):
    main_file = osp.join(dir, subject, file)
    print(f"Reading: {main_file}, left?: {is_left}")
    mo.stop(not osp.isfile(main_file), "FILE NOT FOUND")
    matdata = sio.loadmat(main_file)

    frame_rate = matdata["FRAME_RATE"][0,0][0,0]
    right_knee = matdata["LT_KNEE_ANGLE" if is_left else "RT_KNEE_ANGLE"][0][0]
    flexion = right_knee[:, 0]
    abduction = right_knee[:, 1]

    get_selected_chunk_boundaries, set_selected_chunk_boundaries = mo.state([])
    selected_chunk_boundaries = get_selected_chunk_boundaries()
    get_selected_cycles, set_selected_cycles = mo.state([])
    selected_cycles = get_selected_cycles()
    if fix_cycle:
        print("to fix the cycle!")
    if fix_chunk:
        print("to fix the number of chunks!")
    return (
        abduction,
        flexion,
        frame_rate,
        get_selected_chunk_boundaries,
        get_selected_cycles,
        main_file,
        matdata,
        right_knee,
        selected_chunk_boundaries,
        selected_cycles,
        set_selected_chunk_boundaries,
        set_selected_cycles,
    )


@app.cell(hide_code=True)
def plot_cycle_1(
    chunk_no,
    cycle_err,
    cycles,
    file,
    is_left,
    mo,
    px,
    short_flexion,
    subject,
):
    if cycle_err is not None:
        print(f"{cycle_err}")
        # chunks = chunks[:4, :]
    # cycles[0][0] = 900
    _tchunks = cycles.flatten()
    print(f"{subject}_{file[:-4]}_{is_left}_{chunk_no}")
    _plot=px.line(x=range(len(short_flexion)), y=short_flexion)
    _plot.add_scatter(x=_tchunks, y=short_flexion[_tchunks], mode="markers", name="extrema")
    _dumb = mo.ui.plotly(_plot)
    _dumb
    # plt.plot(short_flexion)
    # plt.scatter(_tchunks, short_flexion[_tchunks])
    # # plt.scatter(4265, short_flexion[4265])
    # plt.show()
    return


@app.cell(hide_code=True)
def get_plot_cycles(get_selected_cycles, mo, np, px, short_flexion):
    _plot_cycle_stuff=px.scatter(x=range(len(short_flexion)), y=short_flexion)
    if len(get_selected_cycles())>0:
        _tcycles = np.array(get_selected_cycles())
        _plot_cycle_stuff.add_scatter(x=_tcycles, y=short_flexion[_tcycles], mode="markers")
    cycle_select = mo.ui.plotly(_plot_cycle_stuff).form()
    cycle_select
    return cycle_select,


@app.cell
def get_cycle_list(get_selected_cycles):
    get_selected_cycles()
    return


@app.cell
def switch_for_cycle(mo):
    cycle_final_switch = mo.ui.switch()
    cycle_final_switch
    return cycle_final_switch,


@app.cell
def getting_cycles_properly(
    cycle_final_switch,
    cycles,
    fix_cycle,
    get_selected_cycles,
    np,
):
    _a=cycles.flatten()[0:-10]
    _a = np.append(_a, cycles[-1][-1])

    cycles_new= np.reshape(_a, (-1, 3))
    # cycles_new = cycles[1:]

    if fix_cycle and cycle_final_switch.value:
        if len(get_selected_cycles())>0:
            _b = np.array(sorted(list(set([int(a) for a in cycles.flatten()]))+ get_selected_cycles()))
            # _b= np.concatenate(([cycles[0][0]], _a, [cycles[-1][-1]]))
            # print(_b)
            _cycles= []
            for _i in range((len(_b)-1)//2):
                _cycles.append([_b[2*_i], _b[2*_i+1], _b[2*_i+2]])
            cycles_new = np.array(_cycles)
        # print(cycles_new)
    return cycles_new,


@app.cell
def plotting_new_cycles(cycles_new, mo, px, short_flexion):
    _tchunks = cycles_new.flatten()
    print(len(cycles_new))
    _plot=px.line(x=range(len(short_flexion)), y=short_flexion)
    if len(cycles_new)>0:
        _plot.add_scatter(x=_tchunks, y=short_flexion[_tchunks], mode="markers")
    _dumb = mo.ui.plotly(_plot)
    _dumb
    return


@app.cell
def cycles_update_switch(mo):
    cycle_input_switch = mo.ui.switch()
    cycle_input_switch
    return cycle_input_switch,


@app.cell
def cycle_update_to_db(
    chunk_no,
    con,
    cur,
    cycle_input_switch,
    dir,
    file,
    for_cycle_error,
    is_left,
    subject,
):
    if cycle_input_switch.value:
        cur.execute(f"delete from aggragate where subject like '{subject}' and action_name like '{file}' and project like '{dir}' and chunk = {chunk_no} and is_left={1 if is_left else 0}")
        _a=for_cycle_error()
        cur.executemany("insert into aggragate values(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [val.get_tuple() for val in _a])
        con.commit()
        print("done")
    return


@app.cell
def print_delete_command_cycles(chunk_no, dir, file, is_left, subject):
    print(f"delete from aggragate where subject like '{subject}' and action_name like '{file}' and project like '{dir}' and chunk = {chunk_no} and is_left={1 if is_left else 0}")
    return


@app.cell(hide_code=True)
def plot_cycle_codes(cycle_select, fix_cycle, np, set_selected_cycles):
    if fix_cycle:
        if cycle_select.value is not None:
            print("not none!")
            print(cycle_select.value)

            if len(cycle_select.value)>0:
                mean_val = np.mean([k["y"] for k in cycle_select.value])
                start_val = cycle_select.value[0]
                if start_val["y"] < mean_val:
                    val_to_add = max(cycle_select.value, key=lambda k: k["y"])["x"]
                else:
                    val_to_add = min(cycle_select.value, key=lambda k: k["y"])["x"]
                set_selected_cycles(lambda a: a + [val_to_add])
                # _getting_indices = [i["x"] for i in cycle_select.value]
                # if len(_getting_indices)>0:
                print(f"{val_to_add}")
    return mean_val, start_val, val_to_add


@app.cell
def chunk_selection_plot(flexion, get_selected_chunk_boundaries, mo, px):
    _plot=px.scatter(x=range(len(flexion)), y=flexion)
    if len(get_selected_chunk_boundaries())>0:
        # _a = pd.DataFrame({"x": , "y":flexion[list(get_selected_chunk_boundaries())]})
        # print(_a["x"])
        # _plot.add_scatter(x=list(get_selected_chunk_boundaries()), y=flexion[list(get_selected_chunk_boundaries())], mode="markers")
        # _plot.add_trace(
        #     go.Scatter(x=list(get_selected_chunk_boundaries()), y=flexion[list(get_selected_chunk_boundaries())], mode="markers", marker=dict(size=10)))
        pass

    chunk_select = mo.ui.plotly(_plot).form()

    chunk_select
    return chunk_select,


@app.cell
def listing_selected_chunk_boundaries(get_selected_chunk_boundaries):
    get_selected_chunk_boundaries()
    return


@app.cell
def print_and_plot_flexion(file, flexion, is_left, mo, px, subject):
    _plot=px.line(x=range(len(flexion)), y=flexion)
    _a= mo.ui.plotly(_plot)
    print(f"{subject}_{file[:-4]}_{is_left}")
    _a
    return


@app.cell
def chunk_selection_plot_bts(chunk_select, set_selected_chunk_boundaries):
    if chunk_select.value is not None:
        _getting_indices = [i["x"] for i in chunk_select.value]
        if len(_getting_indices)>0:
            set_selected_chunk_boundaries(lambda a: 
                a + [
                    (_getting_indices[0]+_getting_indices[-1])
                    //2]
            )
            # selected_chunk_boundaries.add((_getting_indices[0]+_getting_indices[-1])//2)
    # selected_chunk_boundaries
    return


@app.cell
def got_chunks_manually(
    flexion,
    get_chunk_indices,
    get_selected_chunk_boundaries,
    mo,
    np,
    plt,
):
    chunks, chunk_err = get_chunk_indices(flexion)
    _tchunks = chunks.flatten()

    plt.plot(flexion)
    try:
        plt.scatter(_tchunks, flexion[_tchunks])
    except:
        pass
    # plt.scatter(_ttchunks, flexion[_ttchunks])

    plt.show()
    if chunk_err is not None:
    # if chunk_err is None:
        print(f"{chunk_err}")
        mo.stop(len(get_selected_chunk_boundaries())!=8, "CHUNK ERROR")
        _a = np.array(get_selected_chunk_boundaries())
        chunks = _a.reshape(4,2)
        _tchunks = chunks.flatten()

        plt.plot(flexion)
        plt.scatter(_tchunks, flexion[_tchunks])
    # plt.scatter(_ttchunks, flexion[_ttchunks])

        plt.show()

        # chunks = chunks[:4, :]
        # _t = [val["x"] for val in chunk_select]
        # chunks = [];
    return chunk_err, chunks


@app.cell
def from_manual_chunks_auto_get_cycles(
    abduction,
    chunks,
    flexion,
    frame_rate,
    get_cycle_indices,
    is_left,
    plt,
):
    _fig, _ax = plt.subplots(2,2)
    for _i, c in enumerate(chunks):
        _chunk_start, _chunk_end = c    

        _short_flexion = -(flexion[_chunk_start:_chunk_end])
        _short_abduction = abduction[_chunk_start:_chunk_end]* (1 if is_left else -1) 
        _cycles, _, _cycle_err= get_cycle_indices(_short_flexion, frame_rate)
        print(f"{_cycle_err} {len(_cycles)}")
        if _cycle_err is not None:
            print(f"{_cycle_err}")
            # chunks = chunks[:4, :]
        # cycles[0][0] = 900
        _tchunks = _cycles.flatten()

        _ax[_i//2, _i%2].plot(_short_flexion)
        _ax[_i//2, _i%2].scatter(_tchunks, _short_flexion[_tchunks])
        # plt.scatter(4265, short_flexion[4265])
    plt.show()
    return c,


@app.cell
def chunk_db_insert_switch(mo):
    chunk_input_switch = mo.ui.switch()
    chunk_input_switch
    return chunk_input_switch,


@app.cell
def chunks_db_insert(
    chunk_input_switch,
    con,
    cur,
    dir,
    file,
    for_the_chunk_error,
    is_left,
    subject,
):
    # For Chunk errors


    if chunk_input_switch.value:
        cur.execute(f"delete from aggragate where subject like '{subject}' and action_name like '{file}' and project like '{dir}' and is_left={1 if is_left else 0}")
        _a=for_the_chunk_error()
        cur.executemany("insert into aggragate values(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", [val.get_tuple() for val in _a])
        con.commit()
    return


@app.cell
def chunk_delete_from_db_command(dir, file, is_left, subject):
    print(f"delete from aggragate where subject like '{subject}' and action_name like '{file}' and project like '{dir}' and is_left={1 if is_left else 0}")
    return


@app.cell
def plot_one_chunk_normal(
    abduction,
    chunk_no,
    chunks,
    flexion,
    is_left,
    mo,
    px,
):
    print(chunks)
    chunk_index = chunks[chunk_no]
    chunk_start, chunk_end = chunk_index
    chunk_index_start, chunk_index_end = chunk_index


    short_flexion = -(flexion[chunk_start:chunk_end])
    short_abduction = abduction[chunk_start:chunk_end]* (1 if is_left else -1) 

    _plot=px.scatter(x=range(len(short_flexion)), y=short_flexion)
    mo.ui.plotly(_plot)
    return (
        chunk_end,
        chunk_index,
        chunk_index_end,
        chunk_index_start,
        chunk_start,
        short_abduction,
        short_flexion,
    )


@app.cell
def get_cycle_normal(frame_rate, get_cycle_indices, mo, short_flexion):
    cycles, _, cycle_err= get_cycle_indices(short_flexion, frame_rate)
    print(f"{len(cycles)}")
    mo.stop(cycle_err is not None, mo.md(f"There is some cycle error: {cycle_err}"))
    return cycle_err, cycles


@app.cell
def plot_one_cycle_normal(
    cycle_no,
    cycles,
    plt,
    short_abduction,
    short_flexion,
):
    cycle_index = cycles[cycle_no, :]
    # print(cycle_index)
    cycle_start = cycle_index[0]
    cycle_end = cycle_index[-1]

    cycle_flexion = short_flexion[cycle_index[0]: cycle_index[-1]]
    cycle_abduction = short_abduction[cycle_index[0]: cycle_index[-1]]

    plt.plot(cycle_flexion)
    plt.plot(cycle_abduction)
    plt.show()
    return (
        cycle_abduction,
        cycle_end,
        cycle_flexion,
        cycle_index,
        cycle_start,
    )


@app.cell
def plot_one_cycle_abduction_normal(cycle_abduction, plt):
    plt.plot(cycle_abduction)
    plt.show()
    return


@app.cell(hide_code=True)
def get_adduction_peak_trough_rom_exploratory(
    argrelextrema,
    cycle_abduction,
    np,
    plt,
):
    abd_start = cycle_abduction[0]
    abd_end = cycle_abduction[-1]
    abd_last_ind = len(cycle_abduction)-1;

    # abd_peaks = argrelextrema(cycle_abduction, np.greater, order=len(cycle_abduction)//20)[0]
    abd_peaks = argrelextrema(cycle_abduction, np.greater_equal)[0]
    # abd_troughs = argrelextrema(cycle_abduction, np.less, order=len(cycle_abduction)//20)[0]
    abd_troughs = argrelextrema(cycle_abduction, np.less_equal)[0]
    print(f"{abd_peaks}, {abd_troughs}")

    plt.plot(cycle_abduction)
    plt.scatter(abd_peaks, cycle_abduction[abd_peaks])
    plt.scatter(abd_troughs, cycle_abduction[abd_troughs])

    plt.show()

    abd_starts_with_peak = True
    if len(abd_peaks)==0 and len(abd_troughs) ==0:
        # in the rare case that this is _monotonic
        print(f"WARNING: Monotonic abduction angle")
        if abd_start> abd_end:
            abd_peaks =[0]
            abd_troughs = [abd_last_ind]
        else:
            abd_troughs =[0]
            abd_peaks = [abd_last_ind]
            abd_starts_with_peak= False
    else:
        if len(abd_peaks)!=0 and len(abd_troughs) !=0:
            if 0 not in abd_troughs and 0 not in abd_peaks:
                if abd_peaks[0]<abd_troughs[0]:
                    abd_troughs= np.insert(abd_troughs, 0, 0)
                    abd_starts_with_peak= False
                else:
                    abd_peaks= np.insert(abd_peaks, 0, 0)
            else:
                if 0 in abd_troughs:
                    abd_starts_with_peak= False
            if abd_last_ind not in abd_troughs and abd_last_ind not in abd_peaks:
                if abd_peaks[-1] < abd_troughs[-1]:
                    abd_peaks= np.append(abd_peaks, abd_last_ind)
                else:
                    abd_troughs= np.append(abd_troughs,abd_last_ind)
        if len(abd_peaks) == 0:
            # the angle is concave
            abd_peaks = [0, abd_last_ind]
        if len(abd_troughs)==0:
            abd_troughs = [0, abd_last_ind]
            abd_starts_with_peak = False

    #Using competitive programming method to find ROM
    i = 0
    actual_abduction_ROM_start = None #index in trough
    current_abduction_ROM_start = None
    actual_abduction_ROM_end = None #index in peak

    actual_adduction_ROM_start = None #index in peak
    current_adduction_ROM_start = None 
    actual_adduction_ROM_end = None #index in trough

    print(f"{abd_peaks}, {abd_troughs}")
    plt.plot(cycle_abduction)
    plt.scatter(abd_peaks, cycle_abduction[abd_peaks])
    plt.scatter(abd_troughs, cycle_abduction[abd_troughs])

    plt.show()
    while i < (len(abd_peaks)+ len(abd_troughs)):
        print(f"{i}:", end="")
        if (i%2 !=0)^abd_starts_with_peak:
            print(f"peak, {abd_peaks[i//2]}, val: {cycle_abduction[abd_peaks[i//2]]}")
            #refers to peaks
            if i>0 and abd_peaks[i//2] == abd_peaks[i//2-1]+1:
                abd_peaks = np.delete(abd_peaks, i//2)
                continue
            if current_adduction_ROM_start is None or cycle_abduction[abd_peaks[i//2]] > cycle_abduction[abd_peaks[current_adduction_ROM_start]]:
                print("Better start for adduction")
                current_adduction_ROM_start = i//2   
            if current_abduction_ROM_start is not None and (actual_abduction_ROM_end is None or actual_abduction_ROM_start is None or (cycle_abduction[abd_peaks[i//2]] - cycle_abduction[abd_troughs[current_abduction_ROM_start]]) > (cycle_abduction[abd_peaks[actual_abduction_ROM_end]] - cycle_abduction[abd_troughs[actual_abduction_ROM_start]])):
                print("Better end for abduction")
                actual_abduction_ROM_end = i//2
                actual_abduction_ROM_start = current_abduction_ROM_start
        else:
            print(f"trough, {abd_troughs[i//2]} val: {cycle_abduction[abd_troughs[i//2]]}")
            #refers to troughs
            if i>0 and abd_troughs[i//2] == abd_troughs[i//2-1]+1:
                abd_troughs = np.delete(abd_troughs, i//2)
                continue
            if current_adduction_ROM_start is not None and (actual_adduction_ROM_start is None or actual_adduction_ROM_end is None or cycle_abduction[abd_peaks[current_adduction_ROM_start]] - cycle_abduction[abd_troughs[i//2]] > cycle_abduction[abd_peaks[actual_adduction_ROM_start]] - cycle_abduction[abd_troughs[actual_adduction_ROM_end]]):
                print("Better end for adduction")
                actual_adduction_ROM_start = current_adduction_ROM_start
                actual_adduction_ROM_end = i//2
            if current_abduction_ROM_start is None or cycle_abduction[abd_troughs[i//2]] < cycle_abduction[abd_troughs[current_abduction_ROM_start]]:
                print("Better start for abduction")
                current_abduction_ROM_start = i//2
        i=i+1

    print(f"abduction rom: {cycle_abduction[abd_peaks[actual_abduction_ROM_end]]- cycle_abduction[abd_troughs[actual_abduction_ROM_start]]}, start(trough): {actual_abduction_ROM_start} end(peak):{actual_abduction_ROM_end}")

    print(f"adduction rom: {cycle_abduction[abd_peaks[actual_adduction_ROM_start]]- cycle_abduction[abd_troughs[actual_adduction_ROM_end]]}, start(peak): {actual_adduction_ROM_start} end(trough):{actual_adduction_ROM_end}")


    list_of_abd_peak = np.array([(ind, cycle_abduction[ind]) for ind in abd_peaks]);
    list_of_abd_trough = np.array([(ind, cycle_abduction[ind]) for ind in abd_troughs]);


    plt.plot(cycle_abduction)
    plt.scatter(list_of_abd_peak[:, 0], list_of_abd_peak[:, 1])
    plt.scatter(list_of_abd_trough[:, 0], list_of_abd_trough[:, 1])
    plt.show()
    return (
        abd_end,
        abd_last_ind,
        abd_peaks,
        abd_start,
        abd_starts_with_peak,
        abd_troughs,
        actual_abduction_ROM_end,
        actual_abduction_ROM_start,
        actual_adduction_ROM_end,
        actual_adduction_ROM_start,
        current_abduction_ROM_start,
        current_adduction_ROM_start,
        i,
        list_of_abd_peak,
        list_of_abd_trough,
    )


@app.cell
def testing_db_function_get_tuple(ob):
    for el in ob.get_tuple():
        print(f"{el}: {type(el)}")
    return el,


@app.cell
def db_connection_init():
    import sqlite3

    db_name = r"temp2.db"
    # db_name = r"main.db"

    con = sqlite3.connect(db_name)
    cur = con.cursor()
    return con, cur, db_name, sqlite3


@app.cell
def db_object_generate(
    abd_peaks,
    abd_troughs,
    actual_abduction_ROM_end,
    actual_abduction_ROM_start,
    actual_adduction_ROM_end,
    actual_adduction_ROM_start,
    agg_data,
    chunk_index_start,
    chunk_no,
    cycle_abduction,
    cycle_end,
    cycle_flexion,
    cycle_index,
    cycle_no,
    cycle_start,
    file,
    folder,
    is_left,
    short_flexion,
    subject,
):
    ob = agg_data(
                        project=folder,
                        subject=subject,
                        action_name=file,
                        is_left=is_left,
                        chunk=chunk_no,
                        cycle=cycle_no,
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
                        abduction_ROM_start=cycle_abduction[abd_troughs[actual_abduction_ROM_start]],
                        abduction_ROM_end=cycle_abduction[abd_peaks[actual_abduction_ROM_end]],
                        adduction_ROM_start=cycle_abduction[abd_peaks[actual_adduction_ROM_start]],
                        adduction_ROM_end=cycle_abduction[abd_troughs[actual_adduction_ROM_end]]
                    )

    ob.get_tuple()
    return ob,


@app.cell
def chunk_data_finalise(
    abduction,
    agg_data,
    chunks,
    file,
    flexion,
    folder,
    frame_rate,
    get_abduction_peaks_troughs,
    get_cycle_indices,
    is_left,
    subject,
):
    def for_the_chunk_error():
        ret = []
        for chunk_index_index, chunk_index in enumerate(chunks):
            chunk_index_start, chunk_index_end = chunk_index[0], chunk_index[1]
            short_flexion = -(flexion[chunk_index_start:chunk_index_end])
            short_abduction = abduction[chunk_index_start:chunk_index_end]* (1 if is_left else -1) 

            cycles, _ , err= get_cycle_indices(short_flexion, frame_rate)

            if err is not None:
                print(f"ERROR: {folder} {subject} {file} {is_left} {chunk_index_index} cycle-error {err}")
                continue
            for cycle_index_index, cycle_index in enumerate(cycles):
                cycle_start = cycle_index[0]
                cycle_end = cycle_index[-1]
                cycle_flexion = short_flexion[cycle_start: cycle_end]
                cycle_abduction = short_abduction[cycle_start: cycle_end]
                # (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction)

                try:
                    (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction, debug=True)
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
                except IndexError:
                    print(f"cycles: {folder} {subject} {file} {is_left} {chunk_index_index} {cycle_index_index} within-error")
        return ret
    return for_the_chunk_error,


@app.cell
def cycle_data_finalise(
    agg_data,
    chunk_index_start,
    chunk_no,
    cycles_new,
    file,
    folder,
    get_abduction_peaks_troughs,
    is_left,
    short_abduction,
    short_flexion,
    subject,
):
    def for_cycle_error():
        ret = []
        for cycle_index_index, cycle_index in enumerate(cycles_new):
            cycle_start = cycle_index[0]
            cycle_end = cycle_index[-1]
            cycle_flexion = short_flexion[cycle_start: cycle_end]
            cycle_abduction = short_abduction[cycle_start: cycle_end]
            # (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction)

            try:
                (actual_adduction_ROM_start, actual_adduction_ROM_end), (actual_abduction_ROM_start, actual_abduction_ROM_end) = get_abduction_peaks_troughs(cycle_abduction, debug=True)
                ob = agg_data(
                    project=folder,
                    subject=subject,
                    action_name=file,
                    is_left=is_left,
                    chunk=chunk_no,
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
            except IndexError:
                print(f"cycles: {folder} {subject} {file} {is_left} {chunk_no} {cycle_index_index} within-error")
        return ret
    return for_cycle_error,


if __name__ == "__main__":
    app.run()
