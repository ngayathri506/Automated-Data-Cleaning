"""Repeatable sales data cleaning and reporting pipeline.
Usage: python src/automate.py --input data/raw_sales.csv --output output
Synthetic sample data is supplied; replace --input to process a compatible CSV.
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

COLUMNS=['order_id','order_date','category','product','quantity','unit_price','region']
def run(input_path, output_dir):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(input_path,dtype='string')
    missing_cols=set(COLUMNS)-set(df.columns)
    if missing_cols: raise ValueError('Missing columns: '+', '.join(sorted(missing_cols)))
    df=df[COLUMNS].copy()
    initial=len(df); missing_before=df.isna().sum().to_dict()
    for c in COLUMNS: df[c]=df[c].str.strip()
    df=df.replace('',pd.NA)
    duplicates=int(df.duplicated().sum()); df=df.drop_duplicates().copy()
    for c in ['category','product','region']:
        df[c]=df[c].str.title()
    for c in ['category','product','region']:
        df[c]=df[c].fillna('Unknown')
    df['order_date']=pd.to_datetime(df['order_date'],errors='coerce',format='mixed')
    for c in ['quantity','unit_price']:
        df[c]=pd.to_numeric(df[c],errors='coerce')
    invalid_dates=int(df['order_date'].isna().sum())
    invalid_numbers=int((df['quantity'].isna() | df['unit_price'].isna() | (df['quantity']<=0) | (df['unit_price']<0)).sum())
    # Preserve integrity: drop records with invalid dates, amounts, or missing IDs.
    df=df.dropna(subset=['order_id','order_date','quantity','unit_price'])
    df=df[(df['quantity']>0)&(df['unit_price']>=0)].copy()
    df['quantity']=df['quantity'].astype(int)
    df['total_sales']=(df['quantity']*df['unit_price']).round(2)
    df=df.sort_values(['order_date','order_id']).reset_index(drop=True)
    df['order_date']=df['order_date'].dt.strftime('%Y-%m-%d')
    df.to_csv(output_dir/'cleaned_sales.csv',index=False)
    by_category=df.groupby('category',dropna=False)['total_sales'].sum().sort_values(ascending=False)
    by_region=df.groupby('region',dropna=False)['total_sales'].sum().sort_values(ascending=False)
    monthly=df.assign(month=df['order_date'].str[:7]).groupby('month')['total_sales'].sum()
    summary=pd.DataFrame({'metric':['Input rows','Exact duplicates removed','Rows excluded after deduplication (invalid key fields)','Output rows','Total sales','Average order value','Missing order dates after parsing','Rows with invalid quantity or price after parsing'], 'value':[initial,duplicates,initial-duplicates-len(df),len(df),round(df.total_sales.sum(),2),round(df.total_sales.mean(),2),invalid_dates,invalid_numbers]})
    summary.to_csv(output_dir/'quality_summary.csv',index=False)
    pd.DataFrame(list(missing_before.items()),columns=['column','missing_cells_before_cleaning']).to_csv(output_dir/'missing_values_audit.csv',index=False)
    by_category.rename('total_sales').to_csv(output_dir/'sales_by_category.csv')
    by_region.rename('total_sales').to_csv(output_dir/'sales_by_region.csv')
    monthly.rename('total_sales').to_csv(output_dir/'monthly_sales.csv')
    def chart(series,title,xlabel,filename,kind='bar'):
        fig,ax=plt.subplots(figsize=(8,4))
        if kind=='line': ax.plot(series.index,series.values,marker='o'); ax.tick_params(axis='x',rotation=45)
        else: ax.bar(series.index,series.values); ax.tick_params(axis='x',rotation=20)
        ax.set_title(title); ax.set_ylabel('Sales (INR)'); ax.set_xlabel(xlabel); fig.tight_layout()
        fig.savefig(output_dir/filename,dpi=160); plt.close(fig)
    chart(by_category,'Sales by Category','Category','category_sales.png')
    chart(by_region,'Sales by Region','Region','region_sales.png')
    chart(monthly,'Monthly Sales Trend','Month','monthly_sales.png','line')
    styles=getSampleStyleSheet(); story=[Paragraph('Automated Sales Data Cleaning & Reporting',styles['Title']),Spacer(1,12),Paragraph('Dataset: synthetic demonstration data. Values are illustrative, not real business results.',styles['Normal']),Spacer(1,12)]
    for label,value in [('Raw records',initial),('Exact duplicates removed',duplicates),('Invalid records excluded',initial-duplicates-len(df)),('Clean records',len(df)),('Total sales (INR)',f'{df.total_sales.sum():,.2f}'),('Average order value (INR)',f'{df.total_sales.mean():,.2f}')]:
        story.append(Paragraph(f'<b>{label}:</b> {value}',styles['Normal'])); story.append(Spacer(1,5))
    story.extend([Spacer(1,12),Paragraph('Cleaning approach',styles['Heading2']),Paragraph('Trimmed whitespace; standardized category, product and region case; filled missing category labels with Unknown; parsed dates and numeric fields; removed exact duplicates; excluded invalid essential fields. No sales amounts were invented.',styles['BodyText']),Spacer(1,12)])
    for filename,heading in [('category_sales.png','Category performance'),('region_sales.png','Regional performance'),('monthly_sales.png','Monthly trend')]:
        story.append(Paragraph(heading,styles['Heading2'])); story.append(Image(str(output_dir/filename),width=6.6*inch,height=3.3*inch)); story.append(Spacer(1,12))
    story.extend([Paragraph('Interpretation',styles['Heading2']),Paragraph(f'The highest-sales category is {by_category.index[0]} and the highest-sales region is {by_region.index[0]}. Review CSV summaries for exact values. This workflow can be rerun on compatible new files.',styles['BodyText']),Spacer(1,12),Paragraph('Visual in this file was generated with Microsoft Copilot.',styles['Italic'])])
    SimpleDocTemplate(str(output_dir/'automated_report.pdf'),pagesize=(612,792),rightMargin=50,leftMargin=50,topMargin=45,bottomMargin=45).build(story)
    print(f'Processed {initial} raw rows into {len(df)} clean rows. Reports saved to {output_dir}')
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--input',default='data/raw_sales.csv'); parser.add_argument('--output',default='output'); args=parser.parse_args(); run(args.input,args.output)
