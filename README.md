# CDR Reconciliation System

A beginner-levelweb-based CDR (Call Detail Record) reconciliation application developed during my first internship at Tunisie Telecom.

The application automates the comparison of call records exchanged between Tunisie Telecom and another telecommunications operator. It processes Excel files, identifies matching records and discrepancies, stores the results in a MySQL database, and generates PDF reconciliation reports with graphical summaries.


### Context

This was my first internship project, where I gained initial hands-on experience with data manipulation, database operations, and building a simple application around a real-world data processing task.

## Overview

Call Detail Records (CDRs) contain information about telephone calls, such as caller and called numbers, call dates, times, and routing information.

When two telecommunications operators exchange call records, reconciliation is necessary to identify inconsistencies between their respective datasets.

This application provides a web interface for uploading two CDR Excel files, selecting a reconciliation period, and automatically comparing the records.

## Features

- **User authentication:** Login and logout functionality.
- **Excel file upload:** Upload two CDR files in `.xls` or `.xlsx` format.
- **Data transformation:** Convert raw CDR data into a standardized structure when required.
- **Date-range filtering:** Perform reconciliation over a selected period.
- **Record matching:** Match calls using caller number, called number, call date, and call time.
- **Field-level comparison:** Identify differences between corresponding CDR attributes.
- **Record categorization:** Classify records into four reconciliation categories.
- **Database storage:** Store processed records and detected discrepancies in MySQL.
- **Graphical visualization:** Display reconciliation statistics using bar and pie charts.
- **PDF reporting:** Generate and download a detailed reconciliation report.

## Reconciliation Categories

The application classifies records into four categories:

| Category              | Description                                                               |
| --------------------- | ------------------------------------------------------------------------- |
| Common records        | Records present in both datasets with identical field values              |
| Different records     | Records present in both datasets but containing one or more discrepancies |
| TT-only records       | Records found only in the Tunisie Telecom dataset                         |
| Operator-only records | Records found only in the other operator's dataset                        |

## Reconciliation Process

The application follows these steps:

1. The user logs into the application.
2. Two Excel files are uploaded:

   - Tunisie Telecom CDR file.
   - Other operator CDR file.
3. The application reads the files using Pandas.
4. If the raw TT-style column format is detected, the data is transformed into the standardized CDR structure.
5. The user selects the start and end dates of the reconciliation period.
6. The processed records are stored in the MySQL database.
7. Records are matched using the following composite key:

   ```python
   (
       caller_number,
       called_number,
       date_answer,
       time_answer
   )
   ```
8. Matching records are compared field by field.
9. The application identifies common records, discrepancies, and records present in only one dataset.
10. Reconciliation statistics are displayed through the web interface.
11. A PDF report is generated and made available for download.

## Data Comparison

Once two records are matched, the application compares their attributes, including:

- Local switch name
- Caller number
- Called number
- Calling number prefix
- Call start date and time
- Call end date and time
- Centrex group number
- Caller context number
- Called context number
- Incoming trunk group
- Outgoing trunk group
- Pulse count
- Connected number

For each detected discrepancy, the application stores the field name and the corresponding values from both operators.

## Data Visualization

The application provides two graphical representations of reconciliation results.

### 1. Differences by Field

A bar chart showing the number of detected discrepancies for each CDR field.

This helps identify which attributes contain the most inconsistencies.

### 2. Reconciliation Distribution

A pie chart showing the percentage distribution of:

- Common calls
- Different calls
- Calls present only in the TT dataset
- Calls present only in the operator dataset

These visualizations provide an overview of the reconciliation results.

## PDF Reporting

After the comparison process, the application generates a downloadable PDF report containing:

- Report generation date and time.
- Reconciliation statistics.
- Details of detected discrepancies.
- Records found only in the TT dataset.
- Records found only in the other operator's dataset.
- The responsible application user.

## Database Structure

The application uses MySQL and Flask-SQLAlchemy to manage four main tables.

| Table            | Description                             |
| ---------------- | --------------------------------------- |
| `cdr_tt`       | Stores Tunisie Telecom CDR records      |
| `cdr_operator` | Stores the other operator's CDR records |
| `cdr_diff`     | Stores detected discrepancies           |
| `users`        | Stores application user accounts        |

## Technologies Used

### Backend

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy

### Data Processing

- Pandas
- OpenPyXL
- xlrd

### Database

- MySQL
- PyMySQL

### PDF Generation

- FPDF2

### Frontend

- HTML
- CSS
- JavaScript
- Chart.js
- Chart.js DataLabels Plugin

## Project Structure

```text
cdr-reconciliation/
│
├── app.py
├── models.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   └── login.html
│
└── static/
    └── images/
        └── logo.png
```

## Getting Started

### Prerequisites

- Python 3.9 or later
- MySQL Server
- pip

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd cdr-reconciliation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the database

Start your MySQL server and create the database:

```sql
CREATE DATABASE cdr_db;
```

Configure the database connection using your local MySQL credentials.

The current application configuration uses:

```text
mysql+pymysql://root:@localhost/cdr_db
```

Do not use production credentials in the source code. Configure secrets through environment variables before deployment.

### 5. Run the application

```bash
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

The application creates the database tables automatically when it starts, provided the database already exists and the connection is successful.

## Usage

1. Log in to the application.
2. Upload the Tunisie Telecom CDR Excel file.
3. Upload the other operator's CDR Excel file.
4. Select the reconciliation start and end dates.
5. Submit the files for processing.
6. Review the comparison statistics and graphical visualizations.
7. Download the generated PDF report.

## Acknowledgements

Developed during an internship at Tunisie Telecom.
