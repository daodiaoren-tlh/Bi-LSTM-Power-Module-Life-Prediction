from lime import lime_tabular

class PredictionExplainer:
    def __init__(self, train_data):
        self.explainer = lime_tabular.LimeTabularExplainer(
            train_data, mode="regression")
        
    def explain(self, model, sample):
        # ... existing code ...
        return self.explainer.explain_instance(sample, model.predict)