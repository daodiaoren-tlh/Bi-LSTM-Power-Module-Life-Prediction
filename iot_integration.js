const mqtt = require('mqtt');

class IoTConnector {
    constructor(brokerUrl) {
        this.client = mqtt.connect(brokerUrl);
    }
    
    publishPrediction(prediction) {
        this.client.publish('power_module/life_prediction', 
                          JSON.stringify(prediction));
    }
}