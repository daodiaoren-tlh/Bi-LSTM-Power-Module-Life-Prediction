import 'package:flutter/material.dart';

void main() => runApp(LifePredictionApp());

class LifePredictionApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        appBar: AppBar(title: Text('功率模块寿命预测')),
        body: PredictionDashboard(),
      ),
    );
  }
}

class PredictionDashboard extends StatefulWidget {
  @override
  _PredictionDashboardState createState() => _PredictionDashboardState();
}