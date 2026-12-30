import pandas as pd

class Benchmark:
    def __init__(self, historical_data):
        self.df = pd.read_csv(historical_data)
    
    def compare(self, prediction):
        # ... existing code ...
        percentile = stats.percentileofscore(self.df['lifespan'], prediction)
        return f"优于{percentile:.1f}%同类设备"