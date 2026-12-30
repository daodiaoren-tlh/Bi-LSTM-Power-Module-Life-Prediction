import numpy as np

class HealthScorer:
    def __init__(self, model):
        self.model = model
        
    def calculate_score(self, features):
        # ... existing code ...
        prediction = self.model.predict(features)
        score = 100 * (1 - prediction/MAX_LIFESPAN)
        return np.clip(score, 0, 100)