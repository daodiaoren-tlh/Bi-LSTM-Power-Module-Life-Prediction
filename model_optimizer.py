import os
import numpy as np
from tensorflow.keras.models import load_model
import optuna

class ModelOptimizer:
    def __init__(self, model_path='bi_lstm_model.h5'):
        self.model_path = model_path
        
    def load_model(self):
        if os.path.exists(self.model_path):
            return load_model(self.model_path)
        return None
    
    def update_model(self, new_data_path, epochs=10, batch_size=32):
        """使用新数据更新模型"""
        # 加载现有模型或创建新模型
        model = self.load_model()
        
        # 加载新数据
        processor = DataProcessor(new_data_path)
        X_new, y_new = processor.preprocess_data(processor.load_data())
        
        # 更新模型
        if model:
            model.fit(X_new, y_new, epochs=epochs, batch_size=batch_size)
        else:
            predictor = LifePredictor((X_new.shape[1], X_new.shape[2]))
            model = predictor.model
            model.fit(X_new, y_new, epochs=epochs, batch_size=batch_size)
        
        # 保存更新后的模型
        model.save(self.model_path)
        return model


def optimize_hyperparameters(trial):
    params = {
        'units': trial.suggest_int('units', 32, 256),
        'learning_rate': trial.suggest_float('lr', 1e-5, 1e-2, log=True),
        'dropout': trial.suggest_float('dropout', 0.1, 0.5)
    }
    model = build_model(params)
    return train_model(model)

study = optuna.create_study(direction='maximize')
study.optimize(optimize_hyperparameters, n_trials=100)