import pandas as pd
import numpy as np

def extract_first_word(name):
   return name.str.split().str[0].str.rstrip(",")


def find_medication_changes(df, PatientID, OrderDate):
   
    med_per_date = (
       df.groupby([PatientID, OrderDate])['med_name_base']
       .apply(lambda x: frozenset(x))
       .reset_index()
       .rename(columns={'med_name_base': 'med_set'})
       .sort_values([PatientID, OrderDate])
    )
     
    med_per_date['prev_med_set'] = (
       med_per_date.groupby(PatientID)['med_set'].shift(1)
    )
    
    med_per_date['medication_changed'] = med_per_date.apply(
       lambda row: False if pd.isna(row['prev_med_set']) or row['prev_med_set'] is None
                   else row['med_set'] != row['prev_med_set'],
       axis=1
    )
    
    def get_added(row):
       if row['prev_med_set'] is None or (isinstance(row['prev_med_set'], float)):
           return set()
       return set(row['med_set']) - set(row['prev_med_set'])
    def get_removed(row):
       if row['prev_med_set'] is None or (isinstance(row['prev_med_set'], float)):
           return set()
       return set(row['prev_med_set']) - set(row['med_set'])

    
    med_per_date['added_medications']   = med_per_date.apply(get_added, axis=1)
    med_per_date['removed_medications'] = med_per_date.apply(get_removed, axis=1)
    # Clean up display
    med_per_date['med_set']      = med_per_date['med_set'].apply(set)
    med_per_date['prev_med_set'] = med_per_date['prev_med_set'].apply(
       lambda x: set(x) if isinstance(x, frozenset) else None
    )
    return med_per_date[[PatientID, OrderDate, 'med_set', 'prev_med_set',
                         'medication_changed', 'added_medications', 'removed_medications']]
def define_follow_ups (start_month, window_days, step_months):
    followup_windows = {}
    for  start_month in range(start_month,window_days,step_months):  #range(1,60,2)==> # 2, 4, 6, ... 60
        end_month  = start_month + 1
        day_start  = (start_month) * 30 + 1
        day_end    = min((start_month+2) * 30 , 1825)          # cap at 5 years
        key = f"Months {start_month+1}-{start_month+2}"
        followup_windows[key] = (day_start, day_end)
        
    return followup_windows
        

def assign_followup(days, followup_windows):
   """Return the follow-up label for a given number of days from index date."""
   if pd.isna(days):
       return np.nan
   for label, (lo, hi) in followup_windows.items():
       if lo <= days <= hi:
           return label
   return np.nan  # outside all windows

def med_chng_outcome(df,follow_up_time, PatientID, days_from_ID ):
    # days_from_ID is order_date_minus_ID
    df_fu = df[df['followup_bin'] ==follow_up_time]
    df_fu = df_fu.loc[df_fu.groupby(PatientID)[days_from_ID].idxmin()]
    # if a medication is added in the follow up time
    df_fu['med_added']= df_fu['added_medications'].apply(lambda x: 0 if (x is None or str(x)=='set()') else 1) 
    # call it responder if medication is not added
    df_fu['med_change_responder'] = df_fu['med_added'].apply(lambda x: 0 if x>0 else 1) 
    
    return df_fu

def hd_freq_outcome(df, follow_up_time,  PatientID='PATIENT_CLINIC_NUMBER', chng_from_ID = 'delta_hd_freq',
                    days_from_ID ='hd_freq_date_minus_ID', ID_value ='hd_freq_for_ID', hfreq_th =0.3 ):

    # PatientID, days_from_ID, 'hd_freq_for_ID' (hd_freq on ID)
    # days_from_ID is hd_freq_date_minus_ID, hfreq_th threshold
    
    df_hfreq_fu = df[df['followup_bin'] ==follow_up_time] # rows within that follow up period
    
    # the row closest to ID aka the first encouter in that follow up period
    df_hfreq_fu = df_hfreq_fu.loc[df_hfreq_fu.groupby(PatientID)[days_from_ID].idxmin()] 
    # relative decrease in hd_freq compare to ID
    df_hfreq_fu['r_hd_freq_decrease'] = df_hfreq_fu[chng_from_ID]/df_hfreq_fu[ID_value].replace(0, np.nan) 
    
    r    = df_hfreq_fu['r_hd_freq_decrease']
    base = df_hfreq_fu[ID_value]
    resp = pd.Series(np.nan, index=df_hfreq_fu.index)   # start with everyone missing
    resp[r <= -hfreq_th] = 1      # improved enough
    resp[r >  -hfreq_th] = 0      # not improved enough
    resp[base == 0]      = 0      # baseline zero -> not improved
    df_hfreq_fu['hd_freq_responder'] = resp
    
    return df_hfreq_fu

def PI_outcome(df, follow_up_time, PatientID='PATIENT_CLINIC_NUMBER',chng_from_ID = 'delta_PI',
               days_from_ID ='AssessmentDate_minus_ID', ID_value= 'ResultValue_for_ID', PI_th=0.3 ):
    # PatientID, days_from_ID, chng_from_ID , ID_value
    
    df_PI_fu = df[df['followup_bin'] ==follow_up_time]
    df_PI_fu = df_PI_fu.loc[df_PI_fu.groupby(PatientID)[days_from_ID].idxmin()]
    df_PI_fu['r_PI_decrease'] = df_PI_fu[chng_from_ID]/df_PI_fu[ID_value].replace(0, np.nan)

    r    = df_PI_fu['r_PI_decrease']
    base = df_PI_fu[ID_value]
    resp = pd.Series(np.nan, index=df_PI_fu.index)   # start with everyone missing
    resp[r <= -PI_th] = 1      # improved enough
    resp[r >  -PI_th] = 0      # not improved enough
    resp[base == 0]      = 0      # baseline zero -> not improved
    df_PI_fu['PI_responder'] = resp

    return df_PI_fu
