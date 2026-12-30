import init, { predict } from './bi_lstm_predict_bg.wasm';

async function runPrediction(inputData) {
    await init();
    const result = predict(inputData);
    return result;
}