import os
import scipy as sp
import numpy as np


def interpolate_data(data, stim):
    t = data
    t = np.linspace(t[0], t[-1], t.size)
    t_prime = stim[:,-1].copy()
    stim = sp.interpolate.interp1d(t_prime, stim, axis=0, assume_sorted=True, bounds_error=False)(t)
    return stim


def interpolate_nan(data):      #from Petter 29/06/2011 stackoverflow
    non_nan = ~np.isnan(data)
    xp = non_nan.ravel().nonzero()[0]
    fp = data[~np.isnan(data)]
    x  = np.isnan(data).ravel().nonzero()[0]
    data[np.isnan(data)] = np.interp(x, xp, fp)
    return data


def butter_lowpass(cutoff, fs, order):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = sp.signal.butter(order, normal_cutoff, btype='low', analog=False)
    return b, a


def butter_lowpass_filter( data, cutoff, fs, order):
    b, a = butter_lowpass(cutoff, fs, order=order)
    y = sp.signal.lfilter(b, a, data)
    return sp.ndimage.gaussian_filter1d(y, sigma=2)


def search_folders(path):
    return [(root, name) for root, dirs, files in os.walk(path) for name in files if name.endswith((".mat"))]