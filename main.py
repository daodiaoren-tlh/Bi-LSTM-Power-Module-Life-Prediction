import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Bidirectional, Dropout
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt

# 数据采集和预处理类
class DataProcessor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.scaler = MinMaxScaler(feature_range=(0, 1))
    
    def load_data(self):
        # 加载功率模块数据
        data = pd.read_csv(self.data_path)
        return data
    
    def preprocess_data(self, data):
        # 选择特征列
        features = data[['voltage', 'current', 'temperature', 'acoustic']]
        target = data['remaining_life'].values
        
        # 归一化
        scaled_features = self.scaler.fit_transform(features)
        
        # 创建时间序列数据
        X, y = self.create_sequences(scaled_features, target)
        
        return X, y
    
    def create_sequences(self, features, target, time_steps=30):
        X, y = [], []
        for i in range(len(features)-time_steps):
            X.append(features[i:(i+time_steps), :])
            y.append(target[i+time_steps])
        return np.array(X), np.array(y)

# Bi-LSTM模型类
class LifePredictor:
    def __init__(self, input_shape):
        self.model = self.build_model(input_shape)
    
    def build_model(self, input_shape):
        model = Sequential([
            Bidirectional(LSTM(64, return_sequences=True), input_shape=input_shape),
            Dropout(0.2),
            Bidirectional(LSTM(32)),
            Dropout(0.2),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse')
        return model
    
    def train(self, X_train, y_train, epochs=50, batch_size=32):
        history = self.model.fit(X_train, y_train, 
                               epochs=epochs, 
                               batch_size=batch_size,
                               validation_split=0.2)
        return history
    
    def predict(self, X):
        return self.model.predict(X)

# 可视化类
class Visualizer:
    @staticmethod
    def plot_history(history):
        plt.plot(history.history['loss'], label='Training Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.legend()
        plt.show()
    
    @staticmethod
    def plot_predictions(y_true, y_pred):
        plt.plot(y_true, label='Actual RUL')
        plt.plot(y_pred, label='Predicted RUL')
        plt.legend()
        plt.show()

# 主函数
def main():
    # 1. 数据采集和预处理
    processor = DataProcessor('power_module_data.csv')
    data = processor.load_data()
    X, y = processor.preprocess_data(data)
    
    # 2. 训练测试分割
    train_size = int(len(X) * 0.8)
    X_train, X_test = X[:train_size], X[train_size:]
    y_train, y_test = y[:train_size], y[train_size:]
    
    # 3. 构建和训练模型
    predictor = LifePredictor((X_train.shape[1], X_train.shape[2]))
    history = predictor.train(X_train, y_train)
    
    # 4. 预测和评估
    y_pred = predictor.predict(X_test)
    
    # 5. 可视化结果
    Visualizer.plot_history(history)
    Visualizer.plot_predictions(y_test, y_pred)

if __name__ == '__main__':
    main()