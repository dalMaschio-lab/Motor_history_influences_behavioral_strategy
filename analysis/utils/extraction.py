import numpy as np
import pandas as pd


def extract(saccades_timeseries_across_sbjs, coherence_levels, data = 'peak_mean'):
    results_coherence_levels_across_sbjs = {k:[] for k in range(len(saccades_timeseries_across_sbjs))}
    if data == 'peak_mean':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmean(extract_peaks_mean(saccades_timeseries[idx]))
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, v]], columns=['sbj', 'Coherence', data])
                                             for s in results_coherence_levels_across_sbjs.keys() 
                                             for k,v in results_coherence_levels_across_sbjs[s].items()])
    if data == 'peak_abs':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmean(extract_peaks_abs(saccades_timeseries[idx]))
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, v]], columns=['sbj', 'Coherence', data])
                                             for s in results_coherence_levels_across_sbjs.keys() 
                                             for k,v in results_coherence_levels_across_sbjs[s].items()])
    elif data == 'prop_correct':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmean(extract_correct(saccades_timeseries[idx],coherence_level))
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, v]], columns=['sbj', 'Coherence', data])
                                             for s in results_coherence_levels_across_sbjs.keys() 
                                             for k,v in results_coherence_levels_across_sbjs[s].items()])
    elif data == 'time':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmean(extract_time(saccades_timeseries[idx]), axis = 0)
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, i, t]], columns=['sbj', 'Coherence', 'Peak value', 'Time'])
                                                 for s in results_coherence_levels_across_sbjs.keys() 
                                                 for k,v in results_coherence_levels_across_sbjs[s].items()
                                                 for t,i in enumerate(v)])
    elif data == 'time_correct':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmean(extract_time_correct(saccades_timeseries[idx]), axis = 0)
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, i, t]], columns=['sbj', 'Coherence', 'Peak value', 'Time'])
                                                 for s in results_coherence_levels_across_sbjs.keys() 
                                                 for k,v in results_coherence_levels_across_sbjs[s].items()
                                                 for t,i in enumerate(v)])
    elif data == 'Intersaccades interval':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmedian(extract_isi(saccades_timeseries[idx]), axis = 0)
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, v]], columns=['sbj', 'Coherence', data])
                                                 for s in results_coherence_levels_across_sbjs.keys() 
                                                 for k,v in results_coherence_levels_across_sbjs[s].items()])
    elif data == 'Number of saccades':
        for sbj_idx, saccades_timeseries in enumerate(saccades_timeseries_across_sbjs):
            results_coherence_levels = {k:[] for k in coherence_levels.keys()}
            for coherence_level, idx in coherence_levels.items():
                results_coherence_levels[coherence_level] = np.nanmedian(extract_abs_number(saccades_timeseries[idx]), axis = 0)
            results_coherence_levels_across_sbjs[sbj_idx] = results_coherence_levels
        df_results_coherence_levels = pd.concat([pd.DataFrame([[s, k, v]], columns=['sbj', 'Coherence', data])
                                                 for s in results_coherence_levels_across_sbjs.keys() 
                                                 for k,v in results_coherence_levels_across_sbjs[s].items()])
    return df_results_coherence_levels

    
def extract_correct(arg1, arg2):
    trials_mean = []
    for trial in arg1:
        if arg2 >= 0:
            try:
                trials_mean.append(len(np.where(trial[3000:6000] < 0)[0])/len(np.where(trial[3000:6000] != 0)[0]))
            except ZeroDivisionError:
                pass
        else:
            try:
                trials_mean.append(len(np.where(trial[3000:6000] > 0)[0])/len(np.where(trial[3000:6000] != 0)[0]))
            except ZeroDivisionError:
                pass
    return trials_mean
   

def extract_peaks_mean(arg1):
    trials_mean = []
    for trial in arg1:
        trial_copy = trial.copy()
        trial_copy[3000:6000][np.where(trial_copy[3000:6000]==0)[0]] = np.nan
        trials_mean.append(np.nanmean(trial_copy[3000:6000]))
    return trials_mean


def extract_peaks_abs(arg1):
    trials_mean = []
    for trial in arg1:
        trial_copy = abs(trial.copy())
        trial_copy[3000:6000][np.where(trial_copy[3000:6000]==0)[0]] = np.nan
        trials_mean.append(np.nanmean(trial_copy[3000:6000]))
    return trials_mean


def extract_time(arg1):
    trials_mean = []
    for trial in arg1:
        minimum = np.cumsum(trial[2250:3000], axis = 0)
#         trials_mean.append(np.cumsum(trial[2000:7000]-trial[2999]))
        trials_mean.append(np.cumsum(trial[2250:6750]) - minimum[-1])

    return trials_mean


# def extract_time_correct(arg1):
#     trials_mean = []
#     arg1 = ((np.sign(arg1)*0.5)+0.5)
#     for trial in arg1:
#         trials_mean.append(trial)
#     return trials_mean


def extract_isi(arg1):
    trials_mean = []
    for trial in arg1:
        values = np.diff(np.where(trial)[0], prepend = 0)
        idxs = np.where(trial)[0]
        trials_mean.append(np.nanmedian(values[(idxs > 3000) & (idxs < 6000)]))
    return trials_mean

def extract_abs_number(arg1):
    trials_mean = []
    for trial in arg1:
        idxs = np.where(trial)[0]
        trials_mean.append(len(np.where((idxs > 3000) & (idxs < 6000))[0]))
    return trials_mean