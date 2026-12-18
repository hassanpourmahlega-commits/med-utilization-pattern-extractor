# This code identifies changes in medication orders over time for each patient, including medications added and removed.

import pandas as pd
from src.outcome_extractor import  define_follow_ups, assign_followup , med_chng_outcome, extract_first_word, find_medication_changes
from config import IndexDate , PatientID , OrderDate , medication_description 
from config import start_month , window_days , step_months
from config import data_dir , grouping_file, medication_data, out_put_file, ID_file



#======================================================================
# load files
#======================================================================
if grouping_file:
    df_group_mapping = pd.read_csv(grouping_file)
    df_group_mapping = df_group_mapping.drop_duplicates()

df_medOrders =  pd.read_csv(medication_data)
df_medOrders = df_medOrders.drop_duplicates()

df_ID =  pd.read_csv(ID_file)
df_ID = df_ID.drop_duplicates()

#======================================================================
# Medication data preprocessing
#======================================================================
df_medOrders[OrderDate] = pd.to_datetime(df_medOrders[OrderDate], format='mixed')
df_medOrders ['OrderDate'] = df_medOrders[OrderDate].dt.normalize()
df_medOrders['Year'] = df_medOrders[OrderDate].dt.year

# Extract the medication's main name
df_medOrders['med_name_base'] = extract_first_word(df_medOrders[medication_description])

# Merge with grouping 
if grouping_file:
    df_group_mapping['med_name_base'] = extract_first_word(df_group_mapping[medication_description])
    df_medOrders = df_medOrders.merge(df_group_mapping[['med_name_base',
                                                        'Group', 'Acute or Preventive']], how='left', on ='med_name_base')

#======================================================================
# Extract Medication Utulization Pattern
#======================================================================
result = find_medication_changes(df_medOrders, PatientID, OrderDate)
result['Num_Med_Added']= result['added_medications'].apply(lambda x: len(x))

#======================================================================
# Merge with Index date 
#======================================================================
df_ID[IndexDate] = pd.to_datetime(df_ID[IndexDate], format='mixed')
result_merged_with_ID = result.merge(df_ID , on =PatientID , how='left')
result_merged_with_ID['OrderDate_minus_ID']= (result_merged_with_ID[OrderDate] - result_merged_with_ID[IndexDate]).dt.days

#======================================================================
# Bin follow-up
#======================================================================
followup_windows =  define_follow_ups (start_month, window_days, step_months)


result_merged_with_ID['followup_bin'] = result_merged_with_ID['OrderDate_minus_ID'].apply(
    lambda x: assign_followup (x,followup_windows))
# save patterns
result_merged_with_ID.to_csv(out_put_file, index=False)



#======================================================================
# Binary outcome 
#======================================================================
df_outcome = pd.DataFrame()
fu_widows = list(followup_windows.keys())
fu_widows
for follow_up_time in fu_widows:
    df_outcome_fu = med_chng_outcome(result_merged_with_ID,follow_up_time, PatientID, days_from_ID='OrderDate_minus_ID' )
    df_outcome_fu['followup_bin'] =follow_up_time
    df_outcome= pd.concat([df_outcome, df_outcome_fu])
    

# save binary outcome
df_outcome.to_csv(f"{out_put_file.split('.csv')[0]}_binary_outcome.csv", index = False)


