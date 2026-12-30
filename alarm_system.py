class AlarmSystem:
    def __init__(self, threshold_values):
        self.thresholds = threshold_values
        
    def check_alarm(self, current_values):
        """检查是否触发报警"""
        alarms = []
        if current_values['temperature'] > self.thresholds['temp']:
            alarms.append("温度过高!")
        if current_values['current'] > self.thresholds['current']:
            alarms.append("电流异常!")
        if current_values['voltage'] < self.thresholds['voltage_low'] or \
           current_values['voltage'] > self.thresholds['voltage_high']:
            alarms.append("电压异常!")
        
        return alarms