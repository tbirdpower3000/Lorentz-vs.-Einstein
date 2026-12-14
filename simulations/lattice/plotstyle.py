"""Shared matplotlib style: one neutral palette, thin lines, quiet axes."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00b894', '#6a4ce2'
SERIES = [BLUE, ORANGE, AQUA, VIOLET]
TEXT, TEXT2, GRID = '#191919', '#666666', '#e5e5e5'

plt.rcParams.update({
    'figure.dpi': 110, 'savefig.dpi': 160, 'savefig.bbox': 'tight',
    'font.size': 10, 'axes.titlesize': 11, 'axes.titleweight': 'bold',
    'axes.edgecolor': TEXT2, 'axes.labelcolor': TEXT, 'text.color': TEXT,
    'xtick.color': TEXT2, 'ytick.color': TEXT2,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
    'axes.spines.top': False, 'axes.spines.right': False,
    'lines.linewidth': 2, 'lines.markersize': 6, 'legend.frameon': False,
})
