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



