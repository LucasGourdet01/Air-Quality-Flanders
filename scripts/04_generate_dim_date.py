import pandas as pd
import sqlite3

def generate_dim_date(start='2020-01-01', end='2026-01-01'):
    df = pd.DataFrame({'date_id': pd.date_range(start=start, end=end, freq='D')})
    df['year'] = df['date_id'].dt.year
    df['month'] = df['date_id'].dt.month
    df['day'] = df['date_id'].dt.day
    df['weekday'] = df['date_id'].dt.weekday + 1
    df['day_name'] = df['date_id'].dt.day_name()
    df['is_weekend'] = df['weekday'].isin([6, 7])
    df['week_of_year'] = df['date_id'].dt.isocalendar().week

    conn = sqlite3.connect('air_quality.db')
    df.to_sql('dim_date', conn, if_exists='replace', index=False)
    conn.close()

if __name__ == "__main__":
    generate_dim_date()