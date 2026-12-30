class LifePredictor:
    # ... existing code ...
    
    def predict_with_uncertainty(self, X, n_iter=100):
        """带不确定性估计的预测"""
        predictions = []
        for _ in range(n_iter):
            predictions.append(self.model.predict(X, verbose=0))
        
        mean_pred = np.mean(predictions, axis=0)
        std_pred = np.std(predictions, axis=0)
        
        return mean_pred, std_pred