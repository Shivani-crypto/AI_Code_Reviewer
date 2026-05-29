import numpy as np

A= np.array([[1,2],[2,3]])
b = np.array([1,2])

x = np.linalg.solve(A,b)

print(x)
