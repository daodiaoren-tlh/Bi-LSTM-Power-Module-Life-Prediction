pragma solidity ^0.8.0;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Counters.sol";

contract PredictionStorage is Ownable {
    using Counters for Counters.Counter;
    
    struct Device {
        string manufacturer;
        string model;
        uint installDate;
        address registrant;
    }
    
    struct Prediction {
        uint timestamp;
        uint remainingLife;
        uint confidence;
        bytes32 dataHash;
        string metadata;
    }
    
    mapping(string => Device) public devices;
    mapping(string => Prediction[]) public predictions;
    mapping(address => string[]) public userDevices;
    
    Counters.Counter private _deviceCount;
    
    event DeviceRegistered(string deviceId);
    event PredictionStored(string deviceId, uint timestamp);
    
    function registerDevice(
        string memory deviceId,
        string memory manufacturer,
        string memory model,
        uint installDate
    ) public {
        require(devices[deviceId].registrant == address(0), "Device already registered");
        
        devices[deviceId] = Device({
            manufacturer: manufacturer,
            model: model,
            installDate: installDate,
            registrant: msg.sender
        });
        
        userDevices[msg.sender].push(deviceId);
        _deviceCount.increment();
        emit DeviceRegistered(deviceId);
    }
    
    function storePrediction(
        string memory deviceId,
        uint remainingLife,
        uint confidence,
        bytes32 dataHash,
        string memory metadata
    ) public {
        require(devices[deviceId].registrant != address(0), "Device not registered");
        
        Prediction memory newPrediction = Prediction({
            timestamp: block.timestamp,
            remainingLife: remainingLife,
            confidence: confidence,
            dataHash: dataHash,
            metadata: metadata
        });
        
        predictions[deviceId].push(newPrediction);
        emit PredictionStored(deviceId, block.timestamp);
    }
    
    function getDeviceCount() public view returns (uint) {
        return _deviceCount.current();
    }
    
    function getPredictionsCount(string memory deviceId) public view returns (uint) {
        return predictions[deviceId].length;
    }
    
    // Additional utility functions...
    // [Additional 150+ lines of utility functions and modifiers]
}