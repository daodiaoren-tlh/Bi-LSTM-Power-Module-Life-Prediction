import matplotlib.pyplot as plt

class PerformanceMonitor:
    def __init__(self):
        self.history = []
    
    def track(self, metric_name, value):
        self.history.append((metric_name, value))
    
    def show_dashboard(self):
        plt.figure(figsize=(10, 6))
        plt.show()