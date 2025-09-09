import os
import json
import pathlib
import itertools
import matplotlib
import scipy as sp
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

matplotlib.rcParams['pdf.fonttype'] = 42
matplotlib.rcParams['ps.fonttype'] = 42
sns.set_theme(style ="white",  font_scale=1.2)
sns.set_style("ticks")



def custom_cmap():
    piyg = mpl.colormaps['PiYG'].resampled(11) #11 is the number of coherence levels
    newcolors = piyg(np.linspace(0, 1, 11))
    grey = np.array([192/256, 192/256, 192/256, 1])
    newcolors[5, :] = grey #idx 5 is coherence 0
    
    return ListedColormap(newcolors)


def plot_dynamic_feature(df, yfeature, ylabel, save = False):
    '''
    Plot the dynamic feature of head movements in a non-pooled condition. If you want to the plot the data pooled across the sbjs please refer to plot_feature
    '''
   
    f, ax = plt.subplots(figsize=(7, 7));
    for i in np.unique(df['coherence_2']):
        df_coherence = df[df['coherence_2']==i]
        values = np.vstack([df_coherence[yfeature]])
        kernel = sp.stats.gaussian_kde(values)(values)
        sns.stripplot(data = df_coherence,
                      x="coherence_2",
                      y=yfeature,
                      hue = kernel,
                      palette = 'viridis_r',
                      alpha = 0.5,
                      legend = False,
                      zorder = 0,
                      jitter = 0.16
                     );  

        sns.pointplot(data = df_coherence,
                      x="coherence_2",
                      y=yfeature,
                      color = 'red',
                      estimator = np.median,
                      errorbar = None,
                      legend = False,
                      join =False,
                      marker="_", 
                      markersize=20,
                      markeredgewidth=3
                     );  

    ax.set_ylabel(ylabel);
    ax.set_xlabel('Coherence');
    if sum(df[yfeature] < 0) > 0:
        ax.set_ylim(-(df[yfeature].max())*1.1, (df[yfeature].max())*1.1)
    else:
        ax.set_ylim(0, (df[yfeature].max())*1.1)
        
    sns.despine(offset=5, trim=True);
    plt.show()
    
    if save == True:
        plt.savefig(f'{ylabel}.png', dpi = 600, bbox_inches='tight')
        plt.savefig(f'{ylabel}.pdf', dpi = 600, bbox_inches='tight')



def plot_feature(df, yfeature, ylabel, save = False):
    
    f, ax = plt.subplots(figsize=(7, 7));
    sns.pointplot(data = df,
                x="coherence",
                y=yfeature,
                hue = 'coherence',
                errorbar = 'se',
                palette = custom_cmap(),
                estimator=np.mean,
                join = False,
                legend = False
                );  

    
    ax.set_ylabel(ylabel);
    ax.set_xlabel('Coherence');
    if sum(df[yfeature] < 0) > 0:
        ax.set_ylim(-(df[yfeature].max())*1.1, (df[yfeature].max())*1.1)
    else:
        ax.set_ylim(0, (df[yfeature].max())*1.1)
        
    sns.despine(offset=5, trim=True);
    plt.show()

    if save == True:
        plt.savefig(f'{ylabel}.png', dpi = 600, bbox_inches='tight')
        plt.savefig(f'{ylabel}.pdf', dpi = 600, bbox_inches='tight')
        
        
        
def plot_timeline_prop_correct(df, xfeature, xlabel, save = False):
    
    f, ax = plt.subplots(figsize = (7,7));
    sns.lineplot(x=xfeature,
                 y="prop_correct",
                 hue="coherence",
                 data=abs(df),
                 legend=False,
                 estimator = np.mean,
                 errorbar = 'se',
                 linewidth=2.5
                 )
    
    ax.set_ylim(0, 1)
    ax.set_xticks(np.linspace(0, df[xfeature].max(), df[xfeature].max()+1), np.linspace(0, df[xfeature].max()+1, df[xfeature].max()+1).astype(int))
    
    ax.set_yticks(np.linspace(0, 1, 6), np.linspace(0, 100, 6).astype(int))
    ax.set_xlabel(xlabel)
    ax.set_ylabel('Probability of correct movement [%]')
    
    sns.despine(offset=5, trim=True);

    
    if save == True:
        plt.savefig(f'Probability of correct movement_{xlabel}.png', dpi = 600, bbox_inches='tight')
        plt.savefig(f'Probability of correct movement_{xlabel}.pdf', dpi = 600, bbox_inches='tight')
        
    plt.show()

















def plot_saccades_timeseries_example(time, data):
    plt.plot(time, data*150); #*150 to transform it in seconds
    plt.xlabel('Time [s]');
    plt.ylabel('Angular velocity [°/s]');
    plt.vlines(20, (data*150).max(), (data*150).min(), color = 'r', linestyle = 'dashed', linewidth = 3)
    
    
 
def plot_points(df_results_coherence_levels, ylim = (0,10), save = False):
    f, ax = plt.subplots(figsize=(7, 6));
    sns.set_theme(style="ticks", palette="pastel")
    sns.stripplot(df_results_coherence_levels,
              x="Coherence",
              y=df_results_coherence_levels.iloc[:,-1],
              color="deeppink");
    sns.pointplot(df_results_coherence_levels,
                x="Coherence",
                y=df_results_coherence_levels.iloc[:,-1],
                palette=["teal"],
                errorbar='se',
                estimator="median");  
    ax.set_ylim(ylim)
    if save == True:
        plt.savefig(f'{df_results_coherence_levels.iloc[:,-1].name}.png', dpi = 600)