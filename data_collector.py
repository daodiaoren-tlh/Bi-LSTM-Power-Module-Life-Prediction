import time
import random
import pandas as pd

class DataCollector:
    def __init__(self, output_file='power_module_data.csv'):
        self.output_file = output_file
        self.columns = ['timestamp', 'voltage', 'current', 'temperature', 'acoustic', 'remaining_life']
        
    def simulate_data(self, duration=3600, interval=1):
        """模拟功率模块数据采集"""
        data = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            # 模拟传感器数据
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
            voltage = 400 + random.uniform(-5, 5)
            current = 10 + random.uniform(-0.5, 0.5)
            temperature = 50 + random.uniform(-2, 2)
            acoustic = random.uniform(0, 1)
            
            # 模拟剩余寿命(从100%开始递减)
            elapsed = time.time() - start_time
            remaining_life = max(0, 100 - (elapsed/duration)*100)
            
            data.append([timestamp, voltage, current, temperature, acoustic, remaining_life])
            time.sleep(interval)
        
        # 保存数据
        df = pd.DataFrame(data, columns=self.columns)
        df.to_csv(self.output_file, index=False)
        return df

if __name__ == '__main__':
    collector = DataCollector()
    collector.simulate_data(duration=60, interval=0.5)  # 测试1分钟，每0.5秒采集一次