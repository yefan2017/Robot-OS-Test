import matplotlib.pyplot as plt
import numpy as np

# Read data from cyclictest results
with open('cyclictest_results.txt') as f:
    data = []
    in_hist = False
    for line in f:
        if 'Histogram' in line:
            in_hist = True
            continue
        if in_hist and line.strip():
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                data.append((int(parts[0]), int(parts[1])))
        elif in_hist:
            break

# Extract x and y values
x = [d[0] for d in data]
y = [d[1] for d in data]

# Create plot
plt.figure(figsize=(12, 6))
plt.bar(x, y, width=0.8)
plt.title('Cyclictest Latency Distribution')
plt.xlabel('Latency (μs)')
plt.ylabel('Count')
plt.grid(True)
plt.savefig('latency.png')
print("Generated latency.png")
