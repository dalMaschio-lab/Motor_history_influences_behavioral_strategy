import os
import json
import pathlib
import itertools
import scipy as sp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def check_immobility(data, output = False):
    immobility = []
    above_threshold = np.where(data['delta_wing'] > 180)[0]
    if above_threshold.size != 0:
        for i in range(len(above_threshold)):    
            try:
                if (above_threshold[i+1] - above_threshold[i]) < 150:
                        immobility.extend(np.r_[above_threshold[i]:above_threshold[i+1]])
            except IndexError:
                pass
        fraction = len(np.stack(immobility))/ len(data['delta_wing'])
        if fraction < 0.1:
            saccade_head  = properties_peaks(data)
            saccades_head.append(saccade_head)
            coherence_levels = np.unique(stim[:,hs['coherence']])
            
            data['head_av'][immobility] = 0.

        if output == True:
            print('Fraction of time spent immobile %.3f' %(fraction))
            #print('\n')
            plt.plot(data['delta_wing']);
            plt.plot(immobility, data['delta_wing'][immobility], 'o');
            
        return np.stack(immobility), fraction, data


def extract_trials(sbjs, coherence_levels):
    trials_across_sbjs = []
    still_across_sbjs = []
    for sbj in sbjs:
        splitted_trials = []
        for coherence, idx in coherence_levels.items():
            condition = np.where((sbj['coherence'] == coherence) & (sbj['frozen'] == 0.0))
            splitted_trials.append(np.split(condition[0], np.where(np.diff(condition) > 1)[1]+1))
        trials_across_sbjs.append(splitted_trials)
        
        condition = np.where((sbj['coherence'] == 0.0) & (sbjs[0]['frozen'] == 1.0))
        still_stimuli = np.split(condition[0], np.where(np.diff(condition[0]) > 1)[0]+1)
        still_across_sbjs.append(still_stimuli)
        
    return trials_across_sbjs, still_across_sbjs 
     
    
def find_contiguous(trials_across_sbjs, still_across_sbjs):
    contiguous_across_sbjs = []
    for splitted_trials, still_stimuli in zip(trials_across_sbjs, still_across_sbjs):
        contiguous_stimuli = []
        for trials in splitted_trials:
            list_trials = []
            for trial in trials:
                for still_trial in still_stimuli:
                    if (trial[0]-5 in still_trial):
                        start = still_trial[0]
                    if (trial[-1]+5 in still_trial):
                        end = still_trial[-1]
                list_trials.append(np.linspace(start, end, int(end-start)+1, dtype = int))
            contiguous_stimuli.append(list_trials)
        contiguous_across_sbjs.append(contiguous_stimuli)
        
    return contiguous_across_sbjs


def saccades_timeseries(sbjs, contiguous_across_sbjs, saccades_head, coh):
    saccades_timeseries_across_sbjs = []
    for idx, contiguous_stimuli in enumerate(contiguous_across_sbjs):
        saccades_timeseries = []
        for coh_level, list_trials in enumerate(contiguous_stimuli):
            to_mean = np.zeros((2, 9000))
            for n, trial in enumerate(list_trials):
                lista=[]
                for i in range(len(trial)):
                    if trial[i] in saccades_head[idx]['peak']:
                        lista.append(trial[i])
                idxs = lista-trial[0]
                to_mean[n,idxs] = (sbjs[idx]['head_av'][trial][idxs])*140.625
            saccades_timeseries.append(to_mean)
        saccades_timeseries_across_sbjs.append(saccades_timeseries)
    return saccades_timeseries_across_sbjs

def slow_phase():
    saccade.index(trial)


