import edgeiq

class EdgePredictor:
    def __init__(self, model_path):
        self.engine = edgeiq.Engine(model_path)
        
    def predict_on_edge(self, sensor_data):
        """在边缘设备上运行预测"""
        results = self.engine.predict(sensor_data)
        return results