from sklearn.ensemble import IsolationForest

class PredictionAnomalyDetector:
    def __init__(self):
        self.model = IsolationForest()
    
    def detect(self, predictions):
        return self.model.fit_predict(predictions)