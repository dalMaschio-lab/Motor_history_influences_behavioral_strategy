import os
import json
import pathlib
import itertools
import scipy as sp
import numpy as np
import pandas as pd
from .saccades import *
from .general import *
from .behav import *

def extract_subjects(file_path):
    sbjs = []
    saccades_head = []
    counter_saccades = []
    for root, name in search_folders(file_path):
        session_id = str(''.join(list(filter(str.isdigit, name))))
#         print('Subject:' + '\33[4m'+ session_id + '\033[0m')
        with open(os.path.join(root, f"{session_id}_metadata.json")) as f:
            metadata = json.load(f)
        hs = {k:i for i,k in enumerate(metadata['stimulus']['log'][0]['df_param'].keys())}
        stim = np.vstack(list(metadata['stimulus']['log'][0]['df_param'].values())).T
        hbs, behaviors, timestamps = load_behavior(os.path.join(root, f"{session_id}_video_PROC.mat"), int(stim[-1,-1]))
        behaviors[:,hbs['head']] = behaviors[:,hbs['head']]
        delta_wing = behaviors[:,hbs['wingR']] - (180 - behaviors[:,hbs['wingL']])
        interpolated_data = interpolate_data(timestamps, stim)          
        behaviors_av = np.zeros(behaviors.shape)
        for idx, behavior in enumerate(behaviors.T):
            if behavior is not None:
                behavior -= behavior[0]
                behaviors_av[:,idx] = np.diff(behavior.ravel(), prepend=0)
                behaviors[:,idx] = behavior.ravel()
        hs_keys = list(hs.keys())
        hbs_keys = list(hbs.keys())
        hbs_keys_av = [str(i) + '_av' for i in hbs.keys()]
        data_stacked = np.column_stack((interpolated_data, behaviors, delta_wing, behaviors_av))
        t = np.linspace(0, int(stim[-1,-1]), int(stim[-1,-1])*150)
        t_prime = data_stacked[:,-8].copy()
        data_stacked = sp.interpolate.interp1d(t_prime, data_stacked, axis=0, assume_sorted=True, bounds_error=False)(t)
        data = dict(zip(np.hstack((hs_keys, hbs_keys, 'delta_wing', hbs_keys_av)), data_stacked.T))
        
#         immobility, fraction, data1 = check_immobility(data, output = False)
#         if data1 is not None:
#             data = data1
        sbjs.append(data)
        coherence_levels = np.unique(stim[:,hs['coherence']])
        saccade_head  = properties_peaks(data)
        saccades_head.append(saccade_head)
        counter_saccades.append(len(saccade_head['peak']))
        
    print('Successfully extracted {:d} subjects'.format(len(sbjs)))  
    
    return sbjs, saccades_head, {i:k for k,i in enumerate(coherence_levels)}


def load_stim(fn):
    df = pd.read_csv(fn, sep=';', index_col=0)
    df = df.replace(np.nan, 0)
    hs = {col : i for i, col in enumerate(df.columns)}
    stim = df.to_numpy()
    return hs, stim


def load_behavior(name, end):
    features = {'head':None, 'wingL':None, 'wingR':None}
    try:
        data = sp.io.loadmat(pathlib.Path(name))
        fps = (int(len(data['fly']['timestamps'][0][0][0]))/960)
        for feature in features.keys():
            try:
                features[feature] = interpolate_nan(data['fly'][feature][0][0][0][0][0][0])
                features[feature] = butter_lowpass_filter(features[feature].ravel(), 5, fps, 2)
            except ValueError:
                features[feature] = interpolate_nan(np.arange(0,data['fly'][0][0][0][0][0][0][0].shape[0]))
    except IndexError:
        pass
    timestamps = np.linspace(0, end, int(len(data['fly']['timestamps'][0][0][0])))
    return {k:i for i,k in enumerate(features.keys())}, np.vstack(list(features.values())).T, timestamps


def save_data(path, session_id, data, text):
    _ = pathlib.Path(path + '_processed')
    _ = _.joinpath('raw')
    pathlib.Path(_).mkdir(parents=True, exist_ok=True)
    result = _.joinpath(session_id)
    np.save(_.joinpath(session_id + '_results_' + text + '.npy'), data)
    print('Data saved in: ' + '\33[94m' + str(result) + '\033[0m')
    
    
def generate_dict(sbjs, saccades, conditions, empty_dict):
    for (i, data), saccade in zip(enumerate(sbjs), saccades):
        isolated_saccades, permutated = isolate_saccades(data, conditions, saccade)
        for j, isolated_saccade in enumerate(isolated_saccades):
            for k in range(isolated_saccade.sum()):
                for key in permutated[j].keys():
                    empty_dict[key].append(permutated[j][key])
                empty_dict['sbj'].append(i)
                empty_dict['peak'].append(saccade['peak'][isolated_saccade][k])
                empty_dict['peak_value'].append(data['head_av'][saccade['peak'][isolated_saccade][k]])
                empty_dict['integral'].append(saccade['integral'][isolated_saccade][k])
                empty_dict['width'].append(saccade['width'][isolated_saccade][k])
    result_dict = {key: np.stack((np.array(value))) for key, value in empty_dict.items()}
    return result_dict
