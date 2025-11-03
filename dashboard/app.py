from dash import Dash, dash_table, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd
from collections.abc import Mapping, Sequence
import math
import logging
from etl.config import get_engine, DB_TABLE

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)


try:
    engine = get_engine()
    df = pd.read_sql_table(DB_TABLE, engine)
    logger.info(f"Loaded {len(df)} rows from table '{DB_TABLE}'")
except Exception as e:
    logger.exception(f"Failed to load data from database: {e}")
    df = pd.DataFrame()

if df.empty:
    logger.warning("No data found in the database table.")
    df = pd.DataFrame([{"name_common": "No data available"}])

def safe_to_str(x):
    if isinstance(x, Mapping):
        return ', '.join(map(str, x.values()))

    elif isinstance(x, Sequence) and not isinstance(x, str):
        parts = []
        for item in x:
            if isinstance(item, Mapping):
                name = item.get("name")
                symbol = item.get("symbol")
                if name and symbol:
                    parts.append(f"{name} ({symbol})")
                elif name:
                    parts.append(name)
                elif symbol:
                    parts.append(symbol)
                else:
                    parts.append(str(item))
            else:
                parts.append(str(item))
        return ', '.join(parts)

    elif x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    else:
        return str(x)

for col in ["languages", "currencies"]:
    if col in df.columns:
        df[col] = df[col].apply(safe_to_str)

app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "Countries Overview Dashboard"

app.layout = dbc.Container([
    html.H2("Countries Overview", className="my-3 text-center"),

    html.Div([
        dbc.Input(
            id='search-box',
            type='text',
            placeholder='🔍 Search by country name...',
            className='mb-3',
            style={'width': '50%', 'margin': '0 auto'}
        )
    ], className="text-center"),

    dash_table.DataTable(
        id='countries-table',
        data=df.to_dict('records'),
        columns=[
            {'name': col.replace('_', ' ').title(), 'id': col}
            for col in df.columns if col not in ['flag_png', 'flag_svg', 'etl_load_date']
        ],
        sort_action='native',
        row_selectable='single',
        style_table={'overflowX': 'auto', 'height': '500px', 'overflowY': 'auto'},
        style_cell={'textAlign': 'left', 'padding': '5px', 'fontSize': '14px'},
        style_header={'backgroundColor': '#f2f2f2', 'fontWeight': 'bold'},
        page_size=15,
    ),

    html.Br(),
    html.Div(id='flag-container', className="text-center")
], fluid=True)


@app.callback(
    Output('countries-table', 'data'),
    Input('search-box', 'value')
)
def update_table(search_value):
    if not search_value:
        return df.to_dict('records')

    filtered = df[df['name_common'].str.contains(search_value, case=False, na=False)]
    return filtered.to_dict('records')


@app.callback(
    Output('flag-container', 'children'),
    Input('countries-table', 'selected_rows')
)
def display_flag(selected_rows):
    if not selected_rows or selected_rows[0] >= len(df):
        return html.Div("Select a country to see its flag.", className="text-muted")

    row = df.iloc[selected_rows[0]]

    return html.Div([
        html.H4(row.get('name_common', 'Unknown Country')),
        html.H6(f"{row.get('region', '')} / {row.get('subregion', '')}", className="text-muted"),
        html.Img(
            src=row.get('flag_png', ''),
            height="150px",
            style={
                "border": "1px solid #ccc",
                "borderRadius": "6px",
                "padding": "4px",
                "backgroundColor": "#f9f9f9"
            }
        )
    ])


if __name__ == "__main__":
    logger.info("Starting Dash server on port 8050...")
    app.run_server(host="0.0.0.0", port=8050, debug=False)
