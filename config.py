# Edit values to match your data before running.
# Column names
IndexDate ='Index_Date'
PatientID ='Patient_ID'
OrderDate = 'Order_Date'
medication_description = 'medication_name'

# Follow-up settings
start_month = 1 # first follow-up month
window_days = 60 # days within a follow-up bin
step_months = 2 # months between follow-ups 

# Path to files and their names

data_dir        = r"Path/to/data_and_files"
grouping_file   = None # OPTIONAL, if file containing medication grouping information replace with f"{data_dir}/medications_class_map.csv" 
medication_data = f"{data_dir}/medication_orders.csv" # data file
out_put_file    = f"{data_dir}/medication_change_patterns.csv" # output file
ID_file         = f"{data_dir}/patients_index_dates.csv" # file containing patients' ID and index dates


