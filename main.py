import numpy as np

readings = np.array([24, 26, 27, 25, 27])
#np.set_printoptions(legacy="1.25")

print({
            "Minimum": readings.min(),
            "Maximum": readings.max(),
            "Mean": readings.mean(),
            "Median": np.median(readings),
            "Variance": readings.var(ddof=0),
            "Standard Deviation": readings.std(ddof=0)
            })