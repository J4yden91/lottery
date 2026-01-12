# 🎲 Lottery Statistics Application

A Streamlit web application for analyzing lottery results with interactive visualizations and statistical insights.

## 📋 Features

- **📊 Number Statistics**: Analyze frequency of numbers appearing in lottery draws
- **📈 Interactive Charts**: Visualize data with bar charts, histograms, and time series plots
- **🔗 Pair Analysis**: Find number pairs that frequently appear together
- **📅 Time-based Analysis**: Track trends and patterns over time
- **📥 Data Export**: Download processed data as CSV

## 🚀 Installation

1. Clone or download this repository

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 💻 Usage

1. Start the Streamlit application:

```bash
streamlit run app.py
```

2. The application will open in your default web browser (usually at `http://localhost:8501`)

3. Upload a CSV file containing lottery results using the file uploader

## 📄 CSV File Format

Your CSV file should have the following structure:

| Ngày | Số1 | Số2 | Số3 | Số4 | Số5 | Số6 |
|------|-----|-----|-----|-----|-----|-----|
| 2024-01-01 | 1 | 5 | 12 | 23 | 45 | 49 |
| 2024-01-02 | 3 | 8 | 15 | 28 | 32 | 47 |

**Notes:**
- The date column can be named "Ngày" or any name containing "ngày"/"date"
- Number columns can be named "Số1", "Số2", etc., or any other names
- The application will automatically detect number columns
- File encoding should be UTF-8

## 📦 Requirements

- Python 3.8 or higher
- streamlit >= 1.28.0
- pandas >= 2.0.0
- numpy >= 1.24.0
- plotly >= 5.17.0

## 🔧 Application Tabs

1. **📋 Data**: View the uploaded lottery data
2. **📊 Number Statistics**: See top numbers by frequency
3. **📈 Charts**: Interactive visualizations of the data
4. **🔗 Number Pairs**: Analyze pairs of numbers that appear together
5. **📅 Time Analysis**: Track trends over time

## 📝 License

This project is open source and available for personal use.
