from bokeh.plotting import figure, show

class TimelineVisualizer:
    def plot_timeline(self, predictions, actuals):
        p = figure(title="预测与实际寿命对比", x_axis_label='时间', y_axis_label='寿命')
        p.line(x=range(len(predictions)), y=predictions, legend_label="预测值")
        p.line(x=range(len(actuals)), y=actuals, legend_label="实际值", line_color="red")
        show(p)