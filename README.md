# 🖥️ Laptop Dataset Cleaning & Preprocessing with MySQL + Python

### 📌 Project Overview

This project demonstrates how to clean and preprocess raw laptop data using Python (**Pandas + MySQL Connector**) and **MySQL** database operations.  
We automate the following:

- Creating a backup of the dataset  
- Cleaning & transforming columns  
- Handling missing values, duplicates, and inconsistent formatting  
- Normalizing numeric values (RAM, Storage, Weight, Price, Screen Resolution, etc.)  
- Splitting composite columns (GPU, CPU, Memory, Resolution) into structured fields  
- Preparing a clean, analysis-ready dataset  

The dataset (`laptopData.csv`) contains specifications and prices of laptops such as brand, type, display size, RAM, storage, GPU, CPU, operating system, and weight.

---

### ⚙️ Tech Stack

- **Python** (`pandas`, `mysql-connector-python`, `getpass`)  
- **MySQL** (for database storage, queries, and transformations)

---

### 📂 Dataset

The raw dataset (`laptopData.csv`) includes the following key columns:

`Company`, `TypeName`, `Inches`, `ScreenResolution`, `Ram`, `Memory`, `Gpu`, `OpSys`, `Weight`, `Price`

---

### 🛠️ Data Cleaning Steps

### 1. Database Setup
- Connect to **MySQL** database `laptop`
- Create a backup table: `laptop_backup`

### 2. Preprocessing
- Drop unimportant columns: `Unnamed: 0` (unnecessary index)  
- Remove rows with null values in key features  
- Remove duplicates based on: `Company`, `TypeName`, `Ram`, `Memory`, `Price`

---

### 3. Column-wise Cleaning

#### 📏 Inches
- Converted to `DECIMAL(10,1)`

#### 💾 RAM
- Removed `"GB"` suffix  
- Converted to integer

#### ⚖️ Weight
- Removed `"kg"`  
- Replaced invalid values (`''`, `?`) with `NULL`  
- Converted to `DECIMAL(5,2)`

#### 💰 Price
- Rounded to nearest integer  
- Converted to `BIGINT`

#### 💻 Operating System
- Normalized categories:
  - `mac` → `macos`
  - `windows` → `windows`
  - `linux` → `linux`
  - `no os` → `N/A`
  - others → `other`

#### 🎮 GPU
- Split into:
  - `gpu_brand` (e.g., NVIDIA, Intel, AMD)
  - `gpu_name` (specific model)
- Dropped original `Gpu` column

#### ⚡ CPU
- Split into:
  - `cpu_brand`
  - `cpu_name`
  - `cpu_speed` (GHz, numeric)
- Dropped original `Cpu` column

#### 📺 Screen Resolution
- Extracted into:
  - `resolution_width`
  - `resolution_height`
- Added boolean column `touchscreen`
- Dropped original `ScreenResolution` column

#### 💽 Memory
- Split into:
  - `memory_type` (SSD, HDD, Hybrid, Flash Storage)
  - `primary_storage` (in GB)
  - `secondary_storage` (in GB)
- Converted `1TB` → `1024 GB`  
- Dropped original `Memory` column

---

## ✅ Final Cleaned Dataset

The transformed dataset contains:

- **Categorical Columns:**  
  `Company`, `TypeName`, `OpSys`, `gpu_brand`, `gpu_name`, `cpu_brand`, `cpu_name`, `memory_type`

- **Numeric Columns:**  
  `Inches`, `Ram (GB)`, `Weight (kg)`, `Price`, `cpu_speed (GHz)`, `resolution_width`, `resolution_height`, `touchscreen`, `primary_storage (GB)`, `secondary_storage (GB)`

This makes the dataset much easier to use for **data analysis**, **visualization**, or **machine learning** models.



### EDA

1.  head -> tail -> sample
2.  for numerical cols
    - 8 number sumary [count, min, max, mean, std, q1, q2, q3]
    - missing values
    - outliers
    - horizontal histograms
3.  for categorical cols
    - value counts 
    - missing values
4.  numerical - numerical
    - scatterplot
    - correlation

5.  categorical - categorical
    - contigency table 
6.  numerical - categorical
    - compare distribution across categories
7.  missinng value treatment
8.  feature engineering
    - ppi
    - price_bracket
9.  one hot encoding


After copying the output, perform all plot analysis and create the plot using an Excel sheet.



### Date Time 

1. Find the month with most number of flights
2. Which week day has most costly flights
3. Find number of indigo flights every month
4. Find list of all flights that depart between 10AM and 2PM from Banglore to Delhi
5. Find the number of flights departing on weekends from Bangalore
6. Calculate the arrival time for all flights by adding the duration to the departure time.
7. Calculate the arrival date for all the flights
8. Find the number of flights which travel on multiple dates.
9. Calculate the average duration of flights between two city pairs. This answer should in xh ym format.
10. Find all flights which departed before midnight but arrived at their destination after midnight having only 0 stop.
11. Find quarter wise number of flights for each airline
12. Average time duration for flights that have 1 stop vs more than 1 stops 
13. Find all Air India flights in a given date range originating from Delhi
14. Find the longest flight of each airline
15. Find all the pair of cities having average time duration > 3 hours
16. Make a weekday vs time grid showing frequency of flights from Banglore and Delhi
17. Make a weekday vs time arid showing avg flight price from Ranglore and Delhi


