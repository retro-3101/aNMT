import marimo

__generated_with = "0.8.9"
app = marimo.App(width="medium")


@app.cell
def imports():
    import marimo as mo
    import polars as pl
    import sqlite3
    from polars import when, col
    import os.path as osp
    import os
    return col, mo, os, osp, pl, sqlite3, when


@app.cell
def missing_files_from_db(col, db_to_write, mo, os, osp):
    _s = []
    main_folders = [r"disc", r"MRI-Post", r"MRI-Pre"]
    for folder in main_folders:
        for person_folder in os.listdir(folder):
            proper_folder_name = osp.join(folder, person_folder)
            if not osp.isdir(proper_folder_name):
                continue
            for _file in os.listdir(proper_folder_name):
                # print(osp.join(proper_folder_name, _file))
                smol_db = db_to_write.filter(
                    col("project") == folder,
                    col("subject") == person_folder,
                    col("action_name") == _file 
                )
                if smol_db.height == 0:
                    _s.append((folder, person_folder, _file))
                    # print(f"{folder} {person_folder} {_file}")

    _format_text = map(lambda a: f"\n- {" ".join(a)}", _s)
    _format_text =" ".join(list(_format_text))
    # print(_format_text)
    mo.md(f"""
    ## This cell is dynamically generated from the database
    The following files are not included in the database:
    {_format_text}
    """)
    return folder, main_folders, person_folder, proper_folder_name, smol_db


@app.cell
def get_LR_problem(LR_problems, mo):
    _s = []
    for _a in LR_problems.rows(named=True):
        # _a= LR_problems[0]
        _s.append((_a["project"], _a["subject"], _a["action_name"], str(_a["chunk"])))
        print(f"ERROR {_a["project"]} {_a["subject"]} {_a["action_name"]} True {_a["chunk"]} fix_cycle")
    _format_text = map(lambda a: f"\n- {" ".join(a)}", _s)
    _format_text =" ".join(list(_format_text))
    mo.md(f"""
    ## This cell is dynamically generated from the database
    The following files have different number of left and right cycles
    {_format_text}
    """)
    return


@app.cell
def db_connection(sqlite3):
    conn = sqlite3.connect('temp2.db')
    return conn,


@app.cell
def left_right_problems(check, col):
    LR_problems = check.filter(
        col("cycles_in_chunk")!=col("cycles_in_chunk_right")
    )
    # print(LR_problems )
    LR_problems
    return LR_problems,


@app.cell
def read_db_from_sqlite(conn, pl):
    db_csv = pl.read_database("select * from aggragate;", conn)
    unique_without_chunk = ["project", "subject", "action_name", "is_left"]
    unique_with_chunk = ["project", "subject", "action_name", "is_left", "chunk"]
    metrics = ["flexion_peak", "flexion_ROM", "extension_ROM", "abduction_ROM", "adduction_ROM", "abduction_start", "abduction_end", "true_abduction_peak", "true_abduction_trough", "second_adduction_ROM", "second_abduction_ROM"]
    return db_csv, metrics, unique_with_chunk, unique_without_chunk


@app.cell
def print_db(db_csv):
    db_csv
    return


@app.cell
def fix_mistakes_in_LR(col, db_csv):
    #fixing abduction and adduction because leg location:
    fixed_lr = db_csv.with_columns(
        abduction_start = -col("abduction_start"),
        abduction_end = - col("abduction_end"),
        index_abduction_ROM_start = col("index_adduction_ROM_start"),
        index_abduction_ROM_end = col("index_adduction_ROM_end"),
        index_adduction_ROM_start= col("index_abduction_ROM_start"),
        index_adduction_ROM_end = col("index_abduction_ROM_end"),
        abduction_ROM_start = - col("adduction_ROM_start"),
        abduction_ROM_end = - col("adduction_ROM_end"),
        adduction_ROM_start = - col("abduction_ROM_start"),
        adduction_ROM_end = - col("abduction_ROM_end"),
        abduction_ROM = col("adduction_ROM"),
        adduction_ROM = col("abduction_ROM")
    )

    fixed_lr
    return fixed_lr,


@app.cell
def add_chunk_info_1(fixed_lr, unique_with_chunk, unique_without_chunk):
    # adding number of cycles to test
    len_of_chunks_GB = fixed_lr.group_by(unique_with_chunk, maintain_order=True).len().rename({"len":"cycles_in_chunk" })
    db_with_chunk_len = fixed_lr.join(len_of_chunks_GB, on=unique_with_chunk)
    # db_with_len

    # adding number of cycles to test
    len_totally_GB = db_with_chunk_len.group_by(unique_without_chunk, maintain_order=True).len().rename({"len":"cycles_totally"})
    db_with_len = db_with_chunk_len.join(len_totally_GB, on=unique_without_chunk)
    db_with_len
    return db_with_chunk_len, db_with_len, len_of_chunks_GB, len_totally_GB


@app.cell
def add_other_ROM_info(col, db_with_len, pl, when):
    _inc_db_with_max_abd = db_with_len.with_columns(
        true_abduction_peak = pl.max_horizontal(
            pl.col("abduction_ROM_end"), pl.col("adduction_ROM_start")),
        true_abduction_trough = pl.min_horizontal(
            pl.col("adduction_ROM_end"), pl.col("abduction_ROM_start")),
    )
    db_abd_extrema_complete = _inc_db_with_max_abd.with_columns(
        index_true_abduction_peak =
            when(
                col("abduction_ROM_end")==col("true_abduction_peak")
            ).then(col("index_abduction_ROM_end")).otherwise(
                col("index_adduction_ROM_start")
            ),
        index_true_abduction_trough =
            when(
                col("adduction_ROM_end")==col("true_abduction_trough")
            ).then(col("index_adduction_ROM_end")).otherwise(
                col("index_abduction_ROM_start")
            ),
    )
    db_abd_extrema_complete
    return db_abd_extrema_complete,


@app.cell
def add_other_ROM_info_2(col, db_abd_extrema_complete, pl, when):
    db_with_new_ROMs = db_abd_extrema_complete.with_columns(
        second_adduction_ROM = when(
            col("index_true_abduction_peak")<col("index_true_abduction_trough")
        ).then(col("adduction_ROM")).otherwise(
            pl.max_horizontal(
                col("abduction_start")- col("true_abduction_trough"), col("true_abduction_peak")- col("abduction_end")
            )
        ),
        second_abduction_ROM = when(col("index_true_abduction_peak")>col("index_true_abduction_trough")).then(col("abduction_ROM")).otherwise(
            pl.max_horizontal(
                col("true_abduction_peak")- col("abduction_start"), col("abduction_end")- col("true_abduction_trough")
            )
        ),
    )
    db_with_new_ROMs
    # .select(["abduction_start", "index_true_abduction_peak","true_abduction_peak","index_true_abduction_trough","true_abduction_trough", "abduction_end", "adduction_ROM", "add_ROM_2", "abduction_ROM", "abd_ROM_2"])
    return db_with_new_ROMs,


@app.cell
def helper_function_for_knee_troughs(col, db_with_new_ROMs, when):
    # getting average knee flexion
    db_with_flexion_trough_avg_helper = db_with_new_ROMs.with_columns(
        knee_trough_helper = when(
            col("cycle") == 0
        ).then(
            (col("flexion_start")*2+col("flexion_end"))/2
        ).otherwise(
            when(
            col("cycle") == col("cycles_in_chunk")-1
        ).then(
                (col("flexion_start")+col("flexion_end")*2)/2
            ).otherwise(
                (col("flexion_end")+col("flexion_start"))/2
            )
    ))

    db_with_flexion_trough_avg_helper
    return db_with_flexion_trough_avg_helper,


@app.cell
def getting_chunk_wise_means(
    col,
    db_with_flexion_trough_avg_helper,
    metrics,
    unique_with_chunk,
):
    _db_mean_GB = db_with_flexion_trough_avg_helper.select(
        col(unique_with_chunk + metrics)
    ).group_by(
        unique_with_chunk, maintain_order=True).mean().rename(
        lambda a: a if a in unique_with_chunk else f"avg_chunk_{a}" 
        )

    db_with_normal_means = db_with_flexion_trough_avg_helper.join(_db_mean_GB, on=unique_with_chunk)

    # db_with_normal_means

    _db_mean_flexion_trough = db_with_normal_means.select(
        col(unique_with_chunk +["knee_trough_helper"])
    ).group_by(
        unique_with_chunk, maintain_order=True).sum().with_columns(sum_knee_trough_flexion_chunk = col("knee_trough_helper"))

    db_with_avg_flexion_trough = db_with_normal_means.join(_db_mean_flexion_trough, on=unique_with_chunk, how="left").with_columns(avg_chunk_knee_trough = col("sum_knee_trough_flexion_chunk")/(col("cycles_in_chunk")+1))
    db_with_avg_flexion_trough
    return db_with_avg_flexion_trough, db_with_normal_means


@app.cell
def getting_chunk_wise_std(col, db_with_avg_flexion_trough, when):
    db_with_helper_flexion_trough_std_chunk = db_with_avg_flexion_trough.with_columns(
        knee_trough_std_chunk_helper = when(
            col("cycle") == 0
        ).then(
            (2*(col("flexion_start")-col("avg_chunk_knee_trough"))**2+(col("flexion_end")-col("avg_chunk_knee_trough"))**2)/2
        ).otherwise(
            when(
            col("cycle") == col("cycles_in_chunk")-1
        ).then(
            (2*(col("flexion_end")-col("avg_chunk_knee_trough"))**2+(col("flexion_start")-col("avg_chunk_knee_trough"))**2)/2
            ).otherwise(
            ((col("flexion_end")-col("avg_chunk_knee_trough"))**2+(col("flexion_start")-col("avg_chunk_knee_trough"))**2)/2
            )
    ))

    db_with_helper_flexion_trough_std_chunk
    return db_with_helper_flexion_trough_std_chunk,


@app.cell
def getting_chunk_wise_std_actually(
    col,
    db_with_helper_flexion_trough_std_chunk,
    metrics,
    unique_with_chunk,
):
    _db_with_normal_std_GB = db_with_helper_flexion_trough_std_chunk.select(
        col(unique_with_chunk +metrics)
    ).group_by(
        unique_with_chunk, maintain_order=True).agg(
        *[col(a).std() for a in metrics]
        ).rename(
        lambda a: a if a in unique_with_chunk else f"std_chunk_{a}" 
        )
    db_with_normal_std_chunk = db_with_helper_flexion_trough_std_chunk.join(_db_with_normal_std_GB, on=unique_with_chunk)
    db_with_normal_std_chunk
    return db_with_normal_std_chunk,


@app.cell
def getting_chunk_wise_std_final(
    col,
    db_with_normal_std_chunk,
    unique_with_chunk,
):
    # db_with_normal_means

    _db_GB = db_with_normal_std_chunk.select(
        col(unique_with_chunk +["knee_trough_std_chunk_helper"])
    ).group_by(
        unique_with_chunk, maintain_order=True).sum().with_columns(sum_knee_flexion = col("knee_trough_std_chunk_helper"))

    db_with_chunk_complete = db_with_normal_std_chunk.join(_db_GB, on=unique_with_chunk, how="left").with_columns(std_chunk_knee_trough = (col("sum_knee_flexion")/(col("cycles_in_chunk")))**0.5)
    db_with_chunk_complete
    return db_with_chunk_complete,


@app.cell
def getting_total_mean_partial(
    col,
    db_with_chunk_complete,
    metrics,
    unique_without_chunk,
):
    _db_GB = db_with_chunk_complete.select(
        col(unique_without_chunk +metrics)
    ).group_by(
        unique_without_chunk, maintain_order=True).mean().rename(
        lambda a: a if a in unique_without_chunk else f"avg_whole_{a}" 
        )

    whole_db_with_almost_all_means = db_with_chunk_complete.join(_db_GB, on=unique_without_chunk)

    # db_with_normal_means
    return whole_db_with_almost_all_means,


@app.cell
def getting_helper_for_troughs_total(
    col,
    unique_without_chunk,
    whole_db_with_almost_all_means,
):
    whole_db_with_sum_flexion_trough_without_join = whole_db_with_almost_all_means.select(
        col(unique_without_chunk +["knee_trough_helper"])
    ).group_by(
        unique_without_chunk, maintain_order=True).sum().rename({"knee_trough_helper": "whole_sum_knee_flexion"})
    # print(whole_db_with_sum_flexion_trough_without_join.head())
    whole_db_with_means = whole_db_with_almost_all_means.join(
        whole_db_with_sum_flexion_trough_without_join, on=unique_without_chunk, how="left").with_columns(avg_whole_knee_trough = col("whole_sum_knee_flexion")/(col("cycles_totally")+4))
    whole_db_with_means
    return (
        whole_db_with_means,
        whole_db_with_sum_flexion_trough_without_join,
    )


@app.cell
def i_seem_to_forget(col, when, whole_db_with_means):
    db_with_helper_flexion_trough_std = whole_db_with_means.with_columns(
        knee_trough_std_helper = when(
            col("cycle") == 0
        ).then(
            (2*(col("flexion_start")-col("avg_whole_knee_trough"))**2+(col("flexion_end")-col("avg_whole_knee_trough"))**2)/2
        ).otherwise(
            when(
            col("cycle") == col("cycles_in_chunk")-1
        ).then(
            (2*(col("flexion_end")-col("avg_whole_knee_trough"))**2+(col("flexion_start")-col("avg_whole_knee_trough"))**2)/2
            ).otherwise(
            ((col("flexion_end")-col("avg_whole_knee_trough"))**2+(col("flexion_start")-col("avg_whole_knee_trough"))**2)/2
            )
    ))

    db_with_helper_flexion_trough_std
    return db_with_helper_flexion_trough_std,


@app.cell
def get_all_std_partial(
    col,
    db_with_helper_flexion_trough_std,
    metrics,
    unique_without_chunk,
):
    _db_with_normal_std_GB = db_with_helper_flexion_trough_std.select(
        col(unique_without_chunk +metrics)
    ).group_by(
        unique_without_chunk, maintain_order=True).agg(
        *[col(a).std() for a in metrics]
        ).rename(
        lambda a: a if a in unique_without_chunk else f"std_whole_{a}" 
        )
    db_with_normal_std = db_with_helper_flexion_trough_std.join(_db_with_normal_std_GB, on=unique_without_chunk)
    db_with_normal_std
    return db_with_normal_std,


@app.cell
def get_all_std_all(col, db_with_normal_std, unique_without_chunk):
    _db_GB = db_with_normal_std.select(
        col(unique_without_chunk +["knee_trough_std_helper"])
    ).group_by(
        unique_without_chunk, maintain_order=True).sum().with_columns(sum_knee_flexion_whole = col("knee_trough_std_helper"))

    db_complete = db_with_normal_std.join(_db_GB, on=unique_without_chunk, how="left").with_columns(std_whole_knee_trough = (col("sum_knee_flexion_whole")/(col("cycles_in_chunk")+3))**0.5)
    db_complete
    return db_complete,


@app.cell
def print_final_db(db_complete):
    print("\n".join(db_complete.columns))
    return


@app.cell
def final_adjustments_before_printing(db_complete):
    db_to_write = db_complete.select([
        "project",
        "subject",
        "action_name",
        "is_left",
        "cycles_totally", #rename this
        "avg_whole_flexion_peak",
        "avg_whole_knee_trough",
        "avg_whole_flexion_ROM",
        "avg_whole_extension_ROM",
        "avg_whole_abduction_ROM",
        "avg_whole_adduction_ROM",
        "avg_whole_abduction_start",
        "avg_whole_abduction_end",
        "avg_whole_true_abduction_peak",
        "avg_whole_true_abduction_trough",
        "avg_whole_second_adduction_ROM",
        "avg_whole_second_abduction_ROM",
        "std_whole_flexion_peak",
        "std_whole_knee_trough",
        "std_whole_flexion_ROM",
        "std_whole_extension_ROM",
        "std_whole_abduction_ROM",
        "std_whole_adduction_ROM",
        "std_whole_abduction_start",
        "std_whole_abduction_end",
        "std_whole_true_abduction_peak",
        "std_whole_true_abduction_trough",
        "std_whole_second_adduction_ROM",
        "std_whole_second_abduction_ROM",
        "chunk",
        "cycles_in_chunk",
        "avg_chunk_flexion_peak",
        "avg_chunk_knee_trough", # rename this correctly
        "avg_chunk_flexion_ROM",
        "avg_chunk_extension_ROM",
        "avg_chunk_abduction_start",
        "avg_chunk_abduction_end",
        "avg_chunk_true_abduction_peak",
        "avg_chunk_true_abduction_trough",
        "avg_chunk_abduction_ROM",
        "avg_chunk_adduction_ROM",
        "avg_chunk_second_abduction_ROM",
        "avg_chunk_second_adduction_ROM",
        "std_chunk_flexion_peak",
        "std_chunk_knee_trough", #rename this
        "std_chunk_flexion_ROM",
        "std_chunk_extension_ROM",
        "std_chunk_abduction_ROM",
        "std_chunk_adduction_ROM",
        "std_chunk_abduction_start",
        "std_chunk_abduction_end",
        "std_chunk_true_abduction_peak",
        "std_chunk_true_abduction_trough",
        "std_chunk_second_adduction_ROM",
        "std_chunk_second_abduction_ROM",
        "cycle",
        "index_start",
        "index_end",
        "index_flexion_peak",
        "index_abduction_ROM_start",
        "index_abduction_ROM_end",
        "index_adduction_ROM_start",
        "index_adduction_ROM_end",
        "index_true_abduction_peak",
        "index_true_abduction_trough",
        "flexion_start",
        "flexion_end",
        "flexion_peak",
        "flexion_ROM",
        "extension_ROM",
        "abduction_start",
        "abduction_end",
        "true_abduction_peak",
        "true_abduction_trough",
        "abduction_ROM_start",
        "abduction_ROM_end",
        "adduction_ROM_start",
        "adduction_ROM_end",
        "abduction_ROM",
        "adduction_ROM",
        "second_abduction_ROM",
        "second_adduction_ROM",
    ]).rename(
        {
            "cycles_totally": "cycles_total",
            "avg_whole_knee_trough": "avg_whole_flexion_trough",
            "std_whole_knee_trough": "std_whole_flexion_trough",
            "avg_chunk_knee_trough": "avg_chunk_flexion_trough",
            "std_chunk_knee_trough": "std_chunk_flexion_trough"
        }
    )
    db_to_write
    return db_to_write,


@app.cell
def writing_to_csv():
    # db_to_write.write_csv("./final_csv.csv")
    return


@app.cell
def get_only_cycle_info_for_LR(col, db_to_write, unique_with_chunk):
    only_cycles= db_to_write.group_by(unique_with_chunk+["cycles_in_chunk"], maintain_order=True).all().select(unique_with_chunk+["cycles_in_chunk"])
    left = only_cycles.filter(
        col("is_left")==1
    )
    right = only_cycles.filter(
        col("is_left")==0
    )
    return left, only_cycles, right


@app.cell
def testing_joins(left, right):
    check = left.join(right, how="full", on=["project", "subject", "action_name", "chunk"], coalesce=True)
    check.head()
    return check,


@app.cell
def check_weird_ROM_values(col, db_to_write, unique_with_chunk):
    #Checking values with low second abduction ROM
    db_to_write.filter(
        col("second_abduction_ROM")<0.01
    ).select(unique_with_chunk+["cycle", "second_abduction_ROM"])
    return


if __name__ == "__main__":
    app.run()
