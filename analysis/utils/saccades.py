import os
import json
import pathlib
import itertools
import scipy as sp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def find_peaks(data):
    try:
#         peaks_head, properties_head= sp.signal.find_peaks(
#             abs(data['head_av']), 
#             height = [(np.nanmedian(abs(data['head_av'])/0.6745) + np.nanstd(abs(data['head_av'])))],
#             wlen = 15, 
#             width = 5, 
# #             distance = 50, 
#             distance = 100,
#             rel_height = 0.5
#             )
#         prominence_lower = np.quantile(sp.signal.peak_prominences(abs(data['head_av']), peaks_head)[0], 0.01)
#         prominence_higher = np.quantile(sp.signal.peak_prominences(abs(data['head_av']), peaks_head)[0], 0.99)
        
#         peaks_head, properties_head= sp.signal.find_peaks(
#             abs(data['head_av']), 
#             prominence = (prominence_lower, prominence_higher),
#             height = [(np.nanmedian(abs(data['head_av'])/0.6745) + np.nanstd(abs(data['head_av'])))],
#             wlen = 15, 
#             width = 5, 
# #             distance = 50, 
#             distance = 100,

#             rel_height = 0.5
#             )

        peaks_head, properties_head= sp.signal.find_peaks(
                    abs(data['head_av']), 
                    height = [(np.nanmedian(abs(data['head_av']))/0.6745 + np.nanstd(abs(data['head_av']))), 
                             (np.nanmedian(abs(data['head_av']))/0.6745 + np.nanstd(abs(data['head_av']))*10)],
                    wlen = 50, 
                    width = 3, 
        #             distance = 50, 
                    distance = 50,
                    rel_height = 0.5
                    )

        prominence_lower = np.quantile(sp.signal.peak_prominences(abs(data['head_av']), peaks_head)[0], 0.01)
        prominence_higher = np.quantile(sp.signal.peak_prominences(abs(data['head_av']), peaks_head)[0], 0.99)

        peaks_head, properties_head= sp.signal.find_peaks(
                    abs(data['head_av']), 
                prominence = (prominence_lower, prominence_higher),
                    height = [(np.nanmedian(abs(data['head_av']))/0.6745 + np.nanstd(abs(data['head_av']))), 
                             (np.nanmedian(abs(data['head_av']))/0.6745 + np.nanstd(abs(data['head_av']))*10)],
                    wlen = 50, 
                    width = 3, 
        #             distance = 50, 
                    distance = 50,
                    rel_height = 0.5
                    )

#         print('Peaks head found: ' + str(len(peaks_head)))
    except ValueError:
        pass
    try:
        peaks_wing, properties_wing = sp.signal.find_peaks(
            abs(np.diff(data['delta_wing'])),
            height=(0.3, 8),
            distance=50,
            prominence = (0.4, 1.5),
            width = 3, 
            wlen = 50,
            rel_height = 0.75)
#         print('Peaks wing found: ' + str(len(peaks_wing)))
    except ValueError:
        pass
    return peaks_head, properties_head, peaks_wing, properties_wing


# def calculate_integrals(data, peaks_properties, peaks_head):
#     integrals = []
#     print(len(peaks_head))
#     left_ips = peaks_properties['left_ips'].astype(int)
#     right_ips = peaks_properties['right_ips'].astype(int)
#     for peak_idx, peak in enumerate(peaks_head):
#         try:
#             peak_after = peaks_head[peak_idx+1]
#         except IndexError:
#             peak_after = len(data['head'])

#         try:
#             if data['head_av'][peak] < 0:
#                 a = (np.where((data['head'][peak:] > data['head'][peak]) & (np.roll(data['head'][peak:], shift = 1) < data['head'][peak]))[0][0])
#                 integrals.append(np.r_[right_ips[peak_idx]:a+peak])
#             else:
#                 a = (np.where((data['head'][peak:] < data['head'][peak]) & (np.roll(data['head'][peak:], shift = 1) > data['head'][peak]))[0][0])
#                 integrals.append(np.r_[right_ips[peak_idx]:a+peak])

#             if a+peak > peak_after:
#                 sliced_array = data['head_av'][left_ips[peak_idx].astype(int):right_ips[peak_idx].astype(int)+100]
#                 inversion_points = np.where(np.sign(np.pad(sliced_array, (0,1), 'constant') * np.pad(sliced_array, (1,0), 'constant'))[:-1] == -1)[0]
#                 try:
#                     integrals.append(np.r_[right_ips[peak_idx]:inversion_points[1]])
#                 except:
#                     integrals.append(np.r_[right_ips[peak_idx]:peak_after])
                    
# #             else:
# #                 integrals.append(0)
   
#     print(len(integrals))
        
#     return integrals 
        
        
def calculate_integrals(data, peaks_properties): #TODO: check peaks_properties structure (it is by subject or not? don't remember)
    '''
    It takes the data (e.g. head_av or delta wing) and the properties of the peaks
    It returns a list with the integral of the slow phase of the head movements
    '''
    integrals = []
    for idx_peak in range(len(peaks_properties['widths'])):
            sliced_array = data['head_av'][peaks_properties['right_ips'][idx_peak].astype(int):peaks_properties['right_ips'][idx_peak].astype(int)+100]
            sliced_array_idx = np.r_[peaks_properties['right_ips'][idx_peak].astype(int):peaks_properties['right_ips'][idx_peak].astype(int)+100]
            inversion_points = np.where(np.sign(np.pad(sliced_array, (0,1), 'constant') * np.pad(sliced_array, (1,0), 'constant'))[:-1] == -1)[0]  #it finds the points after the peak where the derivative changes sign
            try:
                try:
                    if inversion_points[0]+50 < peaks_properties['left_ips'][idx_peak+1].astype(int):
                        integrals.append(((sliced_array_idx[np.r_[inversion_points[0]:inversion_points[0]+50]])))
                    else:
                        integrals.append(((sliced_array_idx[np.r_[inversion_points[0]:peaks_properties['left_ips'][idx_peak+1].astype(int)]])))
#                     integrals.append(abs(np.trapz(sliced_array[np.r_[inversion_points[0]:inversion_points[1]]])))   #it calculates the integral of the slow phase considered as between the first and the second inversion point
                except:
                    integrals.append(((sliced_array_idx[np.r_[inversion_points[0]:]])))
#                     integrals.append(abs(np.trapz(sliced_array[np.r_[inversion_points[0]:]]))) #if the second inversion point is not present, it takes all the points of the sliced head_av after the first inversion point
            except:
                integrals.append(np.nan)
    return integrals 


def calculate_amplitude(data, peaks_properties): #TODO: check peaks_properties structure (it is by subject or not? don't remember)
    '''
    It takes the data (e.g. head_av or delta wing) and the properties of the peaks
    It returns a list with the amplitude of the fast phase of the head movements
    '''
    amplitude = []
    for idx_peak in range(len(peaks_properties['widths'])):
            diff = data['head'][peaks_properties['left_ips'][idx_peak].astype(int)] - data['head'][peaks_properties['right_ips'][idx_peak].astype(int)]
#             sliced_array_idx = np.r_[peaks_properties['left_ips'][idx_peak].astype(int):peaks_properties['right_ips'][idx_peak].astype(int)]
            amplitude.append((diff))
#             try:
#                 try:
                    
# #                     integrals.append(abs(np.trapz(sliced_array[np.r_[inversion_points[0]:inversion_points[1]]])))   #it calculates the integral of the slow phase considered as between the first and the second inversion point
#                 except:
#                     integrals.append(((sliced_array_idx[np.r_[inversion_points[0]:]])))
# #                     integrals.append(abs(np.trapz(sliced_array[np.r_[inversion_points[0]:]]))) #if the second inversion point is not present, it takes all the points of the sliced head_av after the first inversion point
#             except:
#                 integrals.append(np.nan)
    return amplitude 


def properties_peaks(data):
    '''
    It takes the dictionary of a subject
    It returns a dictionary with the identified peaks, their width and the integral of the slow phase
    '''
    saccades = {'peak' : None, 'integral' : None, 'width' : None, 'amplitude' : None}
    peaks_head, properties_head, peaks_wing, properties_wing = find_peaks(data)
    saccades.update({'peak' : peaks_head})
    amplitude = calculate_amplitude(data, properties_head)
    saccades.update({'amplitude' : (amplitude)})
    saccades.update({'width' : properties_head['widths']})
#     integrals = calculate_integrals(data, properties_head, peaks_head)
    integrals = calculate_integrals(data, properties_head)

#     saccades.update({'integral' : np.hstack(integrals)})
    saccades.update({'integral' : (integrals)})

    return saccades


def isolate_saccades(data, conditions, saccades):
    '''
    It takes the data, the conditions and the saccades for each subject
    It returns a list of boolean arrays for each combination of conditions and a list of dictionaries with the combination of conditions
    '''
    hc = {idx : key for idx, key in enumerate(conditions.keys())} #generate a dictionary with the conditions keys and the indexes
    for key in conditions.keys():
        uniques = list(np.unique(data[key][saccades['peak']]))
        uniques.remove(0.)
        conditions[key] = uniques   #for each condition, it takes the unique values of the condition and removes the 0
    keys, values = zip(*conditions.items()) #it takes the keys and the values of the conditions
    permutated_conditions_rdm = [dict(zip(keys, v)) for v in itertools.product(*values)] #it generates a list of dictionaries with all the possible combinations of conditions
    n_conditions = len(conditions.keys()) #it counts the number of conditions
    isolated_saccades = []
    for permutated_condition_rdm in permutated_conditions_rdm.copy(): #for each combination of conditions
        try:
            del list_conditions
        except:
            pass
        for n in range(n_conditions):
            try:
                list_conditions =  list_conditions & (data[hc[n]][saccades['peak']] == permutated_condition_rdm[hc[n]]) #it generates a boolean array from the intersection of the conditions.  
            except:                                                                                                     #the boolean array is generated by looking where the values of the key of the condition [hc[n]] 
                list_conditions = (data[hc[n]][saccades['peak']] == permutated_condition_rdm[hc[n]])                    #when a saccade occurs [saccades['peak']] are equal to the value of the permutated condition [permutated_condition_rdm[hc[n]]]
        if list_conditions.sum() == 0:  #if the intersection is not empty
            permutated_conditions_rdm.remove(permutated_condition_rdm) #it removes the combination of conditions from the list of combinations
        else:
            isolated_saccades.append(list_conditions)    
    return isolated_saccades, permutated_conditions_rdm          