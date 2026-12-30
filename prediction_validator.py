from sklearn.metrics import mean_absolute_error

class PredictionValidator:
    def __init__(self, threshold=0.1):
        self.threshold = threshold
    
    def validate(self, y_true, y_pred):
        mae = mean_absolute_error(y_true, y_pred)
        return mae < self.threshold