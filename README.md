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

## System Design and UML Diagrams

The following UML diagrams illustrate the structure and functionality of the application.

### 1. Class Diagram (Diagramme de classes)

Illustrates the main classes and their relationships, including CDR records, detected discrepancies, and application users.

![Class Diagram](diagrammes/diagramme_classe.png)

### 2. Use Case Diagram (Diagramme de cas d'utilisation)

Illustrates the interactions between the user and the application, including authentication, uploading CDR files, launching reconciliation, viewing results, and downloading reports.

![Use Case Diagram](diagrammes/diagramme_cas_utilisation.png)

### 3. Activity Diagram (Diagramme d'activités)

Illustrates the main workflow of the reconciliation process, from file upload and data processing to comparison, result generation, and PDF reporting.

![Activity Diagram](diagrammes/diagramme_activite.png)

## Application Screenshots

### Login Page

The application provides a login interface for authenticated access to the CDR reconciliation system

![1797761681366](image/README/1797761681366.png)

### Home Page – CDR Reconciliation Dashboard

The home page allows users to upload the two operators' CDR Excel files, select a date range, and launch the reconciliation process. It also displays comparison statistics, discrepancies, and graphical visualizations of the results.

![1797761694132](image/README/1797761694132.png)

## Database – PHP MyAdmin example

![1797761762907](image/README/1797761762907.png)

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

![1797761555034](image/README/1797761555034.png)

### 2. Reconciliation Distribution

A pie chart showing the percentage distribution of:

- Common calls
- Different calls
- Calls present only in the TT dataset
- Calls present only in the operator dataset

These visualizations provide an overview of the reconciliation results.

![1797761578989](image/README/1797761578989.png)

### 3.Reconciliation Results

After comparing the two CDR datasets, the application displays a summary of the reconciliation results, followed by examples of detected discrepancies.

**Example results:**

**NB:** Phone numbers have been hidden to protect sensitive information.

![1797762294395](image/README/1797762294395.png)

A PDF report containing the reconciliation results can also be downloaded directly from the application.

## PDF Reporting

After the comparison process, the application generates a downloadable PDF report containing:

- Report generation date and time.
- Reconciliation statistics.
- Details of detected discrepancies.
- Records found only in the TT dataset.
- Records found only in the other operator's dataset.
- The responsible application user.

![1797762512735](image/README/1797762512735.png)

**NB:** Phone numbers have been hidden to protect sensitive information.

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
- XAMPP (including Apache and MySQL)
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/chaimaa-tech/cdr-reconciliation-tool.git
cd cdr-reconciliation-tool
```

### 2. Start the local servers

This application uses MySQL for database management.

If you are using XAMPP:

1. Open the XAMPP Control Panel.
2. Start **Apache**.
3. Start **MySQL**.

Make sure both services are running before launching the application.

### 3. Create a virtual environment

```bash
python -m venv cdr
```

Activate it:

**Windows (PowerShell):**

```powershell
.\cdr\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source cdr/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a local `.env` file from the example provided:

**Windows (PowerShell):**

```powershell
copy .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open the `.env` file and replace the placeholder values with your own configuration, including your MySQL database credentials and application settings.

**Important:** Do not commit your `.env` file to GitHub, as it may contain sensitive information. The `.env.example` file should contain placeholders only.

### 6. Configure the database

Open phpMyAdmin (usually available at `http://localhost/phpmyadmin`) or connect to MySQL using your preferred database tool.

Create the application database:

```sql
CREATE DATABASE cdr_db;
```

Make sure the database name and credentials in your `.env` file match your MySQL configuration.

**Note:** The database must exist before starting the application. The application creates its tables automatically when it starts, provided the database connection is successful.

### 7. Launch the application

**Windows:**

Double-click `run_app.bat` from the project folder.

Alternatively, activate the virtual environment and run:

```bash
python scripts/app.py
```

**Linux / macOS:**

```bash
python scripts/app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

### 8. Log in

Use an existing application account to access the CDR reconciliation interface.

( add the accounts in users table in the database to be able to login)

## Usage

1. Log in to the application.
2. Upload the Tunisie Telecom CDR Excel file.
3. Upload the other operator's CDR Excel file.
4. Select the reconciliation start and end dates.
5. Submit the files for processing.
6. Review the comparison statistics and graphical visualizations.
7. Download the generated PDF report.

### Synthetic Test Data

The repository includes two synthetic Excel files in the `test data/` folder:

- `tt_sample.xlsx` – Synthetic Tunisie Telecom CDR data.
- `op_sample.xlsx` – Synthetic data from the other operator.

These files can be used to test the reconciliation process without requiring real operator CDR data.

**Important:** The sample files contain fictional data and are provided for testing purposes only. The repository does not include real operator CDR records or database credentials.

## Acknowledgements

Developed during an internship at Tunisie Telecom.
