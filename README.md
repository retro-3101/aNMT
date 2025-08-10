# aNMT

## How to run the code

- make conda environment using requirements.txt (Personally, I used mamba)
  - The important module is `marimo` which is what I extensively used to debug the code.
- [`anmt_final`](./anmt_final.py) will add all the information into an sqlite database. Also, it will log the files which threw errors
-  [`anmt_test](./anmt_test.py) is how the codes were written, in an exploratory manner. This allowed the code to pivot to fic the individual files which have thrown an error. Many functions within this file has been moved to the next file
-  [`anmt_helper](./anmt_helper.py) has the main functions to extract the information from the timeseries.
-  [`sql_query](./sql_query.py) to convert the csv generated from the base table into the csv required

### Generating csv from sqlite:
The csv is generated from the `sql_query.py` file

## Problematic files
See [this](./to_pdf.md)

## Deliverables
The following are from the mail
- Number of cycles in all movement blocks.
  - "Additionally, from the previous data, some subjects had different cycles between limbs, but when i ran the analysis manually, nobody had any difference between the limbs. This will be a good indicator to check the quality of the results."
- Include RoM for flexion, extension, abduction, and adduction. 
- Time series data that marks the events; (Max and Min) 

In short:
![Screenshot of mail](./misc/requirements.png)

## Terminology
- Cycle: One rep, a flexion followed by extension
- Flexion
  - Need minimum angle, and maximum angle and ~time~ associated for the knee angle
- Extension:
  - Same as above
- Abduction and Adduction RoM in a cycle

