package main

import (
    "github.com/gin-gonic/gin"
)

type PredictionRequest struct {
    Voltage     float64 `json:"voltage"`
    Current     float64 `json:"current"`
    Temperature float64 `json:"temperature"`
}

func main() {
    r := gin.Default()
    r.POST("/predict", handlePrediction)
    r.Run(":8080")
}

func handlePrediction(c *gin.Context) {
    var req PredictionRequest
    if err := c.ShouldBindJSON(&req); err != nil {
        c.JSON(400, gin.H{"error": err.Error()})
        return
    }
    
    // 调用预测逻辑
    result := predict(req)
    c.JSON(200, gin.H{"prediction": result})
}