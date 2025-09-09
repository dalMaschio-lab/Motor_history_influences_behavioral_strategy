import os
import json
import pathlib
import itertools
import scipy as sp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def ttest(grouped_array, condition, values, text):
    t_test = sp.stats.mannwhitneyu(grouped_array[text][grouped_array[str(condition)]==values[0]], grouped_array[text][grouped_array[str(condition)]==values[1]])
    if t_test[1] < 0.05:
        print('For %s and %s, the t-test for related samples results are:' %(condition, text))
        print('------------------------------------------')
        print('t statistic = %.3f and p-value = \x1b[6;30;42m %.3e \x1b[0m' %(t_test[0], t_test[1]))
    # else:
    #     print('t statistic = %.3f and p-value = %.3e' %(t_test[0], t_test[1]))
        print('------------------------------------------')
        print('\n')
       