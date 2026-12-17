import io
import os
import sys
from datetime import datetime

from secrets_data import API_TOKEN


project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if p not in ("", project_dir)]

import requests
import pandas as pd
import openpyxl
from openpyxl.chart import BarChart, Reference


if project_dir not in sys.path:
    sys.path.insert(0, project_dir)



def pull_data(start_time, end_time):
    url = "https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/query?org=University%20of%20Oulu"
    headers = {
        'Authorization': 'Token ' + API_TOKEN,
        'Accept': 'application/csv',
        'Content-Type': 'application/vnd.flux',
    }
    query = (
        f'from(bucket: "doorbell-data") '
        f'|> range(start: {start_time}, stop: {end_time}) '
        f'|> filter(fn: (r) => r["_measurement"] == "doorbellsystem") '
        f'|> filter(fn: (r) => r["_field"] == "door_bell")'
    )
    r = requests.post(url, data=query, headers=headers, timeout=15)
    if r.status_code != 200:
        print(r.text)
        return ""
    else:
        print("Data found succesfully")
    return r.text

def process(csv_text):
    if not csv_text or not csv_text.strip():
        return pd.DataFrame(), pd.DataFrame()

    df = pd.read_csv(io.StringIO(csv_text), comment="#")
    if df.empty or "_time" not in df.columns or "_value" not in df.columns:
        return pd.DataFrame(), pd.DataFrame()

    df = df.copy()
    df["_time"] = pd.to_datetime(df["_time"], errors="coerce")
    df["_value"] = pd.to_numeric(df["_value"], errors="coerce")
    df = df.dropna(subset=["_time", "_value"])
    df["_value"] = df["_value"].astype(int)
    df = df[(df["_value"] >= 0) & (df["_value"] <= 9)].sort_values("_time")

    raw_df = pd.DataFrame({
        "timestamp": df["_time"].dt.strftime("%Y-%m-%d %H:%M:%S"),
        "apartment": df["_value"],
    })
    summary_df = (
        raw_df.groupby("apartment", as_index=False)
        .size()
        .rename(columns={"size": "calls_count"})
    )
    return raw_df, summary_df

def create_new_excel_sheet(raw_df, summary_df, output_path="doorbell_report.xlsx"):
    if os.path.exists(output_path):
        wb = openpyxl.load_workbook(output_path)
    else:
        wb = openpyxl.Workbook()
        wb.remove(wb.active)

    today = datetime.now().strftime("%Y-%m-%d")
    raw_title = "Raw Data " + today
    analytics_title = "Analytics " + today

    for title in (raw_title, analytics_title):
        if title in wb.sheetnames:
            del wb[title]

    ws_raw = wb.create_sheet(title=raw_title)
    ws_raw.append(["timestamp", "apartment"])
    for row in raw_df.itertuples(index=False):
        ws_raw.append([row.timestamp, int(row.apartment)])

    ws_stats = wb.create_sheet(title=analytics_title)
    ws_stats.append(["apartment", "calls_count"])
    for row in summary_df.itertuples(index=False):
        ws_stats.append([int(row.apartment), int(row.calls_count)])

    if len(summary_df) > 0:
        chart = BarChart()
        chart.title = "Calls per Apartment"
        chart.x_axis.title = "Apartment"
        chart.y_axis.title = "Calls"
        data_ref = Reference(ws_stats, min_col=2, min_row=1, max_row=len(summary_df) + 1)
        cats_ref = Reference(ws_stats, min_col=1, min_row=2, max_row=len(summary_df) + 1)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.legend = None
        ws_stats.add_chart(chart, "D2")

    wb.save(output_path)

    print("Excel report created")
    return output_path






def run():
    csv_data = pull_data("-30d", "now()")
    raw_table, stats_table = process(csv_data)
    create_new_excel_sheet(raw_table, stats_table, "doorbell_report.xlsx")

run()