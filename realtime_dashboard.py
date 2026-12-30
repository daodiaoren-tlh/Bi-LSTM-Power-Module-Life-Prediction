import dash
import dash_core_components as dcc
import dash_html_components as html

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Graph(id='live-graph'),
    dcc.Interval(id='interval', interval=1000)
])

@app.callback(Output('live-graph', 'figure'),
              [Input('interval', 'n_intervals')])
def update_graph(n):
    # ... 获取实时数据并更新图表 ...
    return figure