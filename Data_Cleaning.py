import mysql.connector
import getpass
import pandas as pd




# Connect to MySQL
password = getpass.getpass("Enter MySQL password: ")
try:
    conn = mysql.connector.connect(
        host="localhost",             # your server IP
        user="root",                  # your MySQL username
        password=password,            # your MySQL password
        database="laptop"             # database name
    )

    cursor = conn.cursor()
    print("Connected successfully!")
except Exception as e:
    print("Database connection failed:", e)

# Load dataset into pandas
df = pd.read_sql_query("SELECT * FROM laptop_dataset", conn)
print("Rows fetched: ", len(df))




# 1. Create a backup table (if it does not already exist)


try:
    cursor.execute("CREATE TABLE IF NOT EXISTS laptop_backup LIKE laptop_dataset")
    conn.commit()
    print("Backup table created successfully")
except Exception as e:
    print("Error creating backup table: ", e)




# Insert data into backup table

try:
    cursor.execute("INSERT INTO laptop_backup SELECT * FROM laptop_dataset")
    conn.commit()
    print("Data inserted into backup table successfully")
except Exception as e:
    print("Error inserting data into backup table: ", e)




# 2. Check number of rows
no_rows = pd.read_sql_query("SELECT COUNT(*) FROM laptop_backup", conn)
print(no_rows)   # Number of rows in backup




# 3. Check memory consumption for reference
schema = pd.read_sql_query("SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE, ENGINE, VERSION, " \
"ROW_FORMAT,AVG_ROW_LENGTH, MAX_DATA_LENGTH, TABLE_ROWS, DATA_LENGTH, INDEX_LENGTH, DATA_FREE, " \
"AUTO_INCREMENT, (DATA_LENGTH + INDEX_LENGTH) AS total_bytes FROM information_schema.TABLES " \
"WHERE TABLE_SCHEMA = 'laptop' AND TABLE_NAME = 'laptop_dataset'", conn)
print(schema)      # Table memory/storage details




# 4. Drop non-important columns
try:
    drop_cols = cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN `Unnamed: 0`")
    conn.commit()
    print("Column dropped successfully")
except Exception as e:
    print("Error dropping column: ", e)



# 5. Drop null values
try:
    drop_null_values = cursor.execute(
        "DELETE FROM laptop_dataset WHERE `index` IN (SELECT `index` FROM laptop_dataset " \
        "WHERE Company IS NULL AND TypeName IS NULL AND Inches IS NULL AND ScreenResolution IS NULL AND" \
        "Ram IS NULL AND Memory IS NULL AND Gpu IS NULL AND OpSys IS NULL AND Weight IS NULL AND" \
        "Price IS NULL)")
    conn.commit()
    print("Null values removed successfully")
except Exception as e:
    print("Error removing null values: ", e)


print("Row count after removing nulls: ", pd.read_sql_query("SELECT COUNT(*) FROM laptop_dataset", conn))




# 6. Drop duplicates
try:
    cursor.execute("""
        DELETE t1 FROM laptop_dataset t1
        INNER JOIN (
            SELECT MIN(id) as id, Company, TypeName, Ram, Memory, Price
            FROM laptop_dataset
            GROUP BY Company, TypeName, Ram, Memory, Price
            HAVING COUNT(*) > 1
        ) t2 ON t1.Company = t2.Company AND t1.TypeName = t2.TypeName
              AND t1.Ram = t2.Ram AND t1.Memory = t2.Memory AND t1.Price = t2.Price
              AND t1.id != t2.id
    """)
    conn.commit()
    print("Duplicate rows droped successfully")
except Exception as e:
    print("Error droping duplicate rows: ", e)


print(pd.read_sql_query("SELECT COUNT(*) FROM laptop_dataset", conn))




# 7. Inches column change datatype
try:
    cursor.execute("ALTER TABLE laptop_dataset MODIFY COLUMN `Inches` DECIMAL(10,1)")
    conn.commit()
    print("Inches column datatype changed successfully")
except Exception as e:
    print("Error changing Inches column datatype: ", e)





# 8. Clean RAM -> change col data type
try:
    cursor.execute("UPDATE laptop_dataset SET Ram = REPLACE(Ram, 'GB', '')")
    conn.commit()
    print("RAM column values cleaned successfully (removed 'GB')")
except Exception as e:
    print("Error cleaning RAM column: ", e)


# Convert RAM to Integer
try:
    cursor.execute("ALTER TABLE laptop_dataset MODIFY COLUMN Ram INT")
    conn.commit()
    print("RAM column datatype changed to INT successfully")
except Exception as e:
    print("Error changing RAM column: ", e)




# 9. Clean weight -> change col type
try:
    cursor.execute("UPDATE laptop_dataset SET Weight = REPLACE(Weight, 'kg', '')")
    conn.commit()
    print("Weight column values cleaned successfully (removed 'kg')")
except Exception as e:
    print("Error cleaning Weight column: ", e)


# Handle invalid weight values (replace with NULL)
try:
    cursor.execute("UPDATE laptop_dataset SET Weight = NULL WHERE TRIM(Weight) = '' OR TRIM(Weight) = '?' OR Weight IS NULL")
    conn.commit()
    print("Invalid weight values cleaned ('' or '?')")
except Exception as e:
    print("Error cleaning invalid weight values: ", e)



# Convert RAM to Integer
try:
    cursor.execute("ALTER TABLE laptop_dataset MODIFY COLUMN Weight DECIMAL(5,2)")
    conn.commit()
    print("Weight column datatype changed to DECIMAL(5,2) successfully")
except Exception as e:
    print("Error changing Weight datatype: ",e)





# 10. ROUND price col and change to integer
try:
    cursor.execute("UPDATE laptop_dataset SET Price = ROUND(Price)")
    conn.commit()
    print("Price column values rounded successfully")
except Exception as e:
    print("Error rounding Price column: ", e)


# Convert Price to Integer
try:
    cursor.execute("ALTER TABLE laptop_dataset MODIFY COLUMN Price BIGINT")
    conn.commit()
    print("Price column datatype changed to BIGINT successfully")
except Exception as e:
    print("Error changing Price datatype: ", e)





# 11. Change the OpSys col
# category : mac, windows, linux, no os, android chrome(other) 
try:
    cursor.execute("UPDATE laptop_dataset SET OpSys = CASE " \
    "WHEN OpSys LIKE '%mac%' THEN 'macos' " \
    "WHEN OpSys LIKE 'windows%' THEN 'windows' " \
    "WHEN OpSys LIKE '%linux%' THEN 'linux' " \
    "WHEN OpSys = 'No os' THEN 'N/A' " \
    "ELSE 'other' " \
    "END")
    conn.commit()
    print("OpSys column values updated successfully")
except Exception as e:
    print("Error updating OpSys column: ", e)





# 12. Gpu Column
try:
    cursor.execute("ALTER TABLE laptop_dataset ADD COLUMN gpu_brand VARCHAR(255) AFTER Gpu," \
    "ADD COLUMN gpu_name VARCHAR(255) AFTER gpu_brand")
    conn.commit()
    print("Added columns: gpu_brand and gpu_name successfully")
except Exception as e:
    print("Error No add new columns", e)


# gpu_brand fill value 
try:
    cursor.execute("UPDATE laptop_dataset SET gpu_brand = SUBSTRING_INDEX(Gpu, ' ', 1 )")
    conn.commit()
    print("gpu_brand column values filled successfully")
except Exception as e:
    print("Error No value fill in gpu_brand column:", e)


# gpu_name fill value
try:
    cursor.execute("UPDATE laptop_dataset SET gpu_name = REPLACE(Gpu, gpu_brand, '')")
    conn.commit()
    print("gpu_name column values filled successfully")
except Exception as e:
    print("Error No value fill in gpu_name column:", e)


# Drop Gpu column
try:
    cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN Gpu")
    conn.commit()
    print("Gpu column removed successfully")
except Exception as e:
    print("Error No remove Gpu column", e)





# 13. Cpu Column
try:
    cursor.execute("ALTER TABLE laptop_dataset " \
    "ADD COLUMN cpu_brand VARCHAR(255) AFTER Cpu," \
    "ADD COLUMN cpu_name VARCHAR(255) AFTER cpu_brand," \
    "ADD COLUMN cpu_speed DECIMAL(10,1) AFTER cpu_name")
    conn.commit()
    print("Added columns: cpu_brand, cpu_name, cpu_speed successfully")
except Exception as e:
    print("Error adding new CPU columns:", e)


# cpu_brand fill value 
try:
    cursor.execute("UPDATE laptop_dataset SET cpu_brand = SUBSTRING_INDEX(Cpu, ' ', 1 )")
    conn.commit()
    print("cpu_brand column values filled successfully")
except Exception as e:
    print("Error No value fill in cpu_brand column:", e)


# cpu_name fill value 
try:
    cursor.execute("UPDATE laptop_dataset SET cpu_name = TRIM(LEFT(TRIM(REPLACE(Cpu, cpu_brand, ''))," \
    "LENGTH(TRIM(REPLACE(Cpu, cpu_brand, ''))) - LOCATE(' ', REVERSE(TRIM(REPLACE(Cpu, cpu_brand, ''))))))")
    conn.commit()
    print("cpu_name column values filled successfully")
except Exception as e:
    print("Error filling cpu_name column:", e)


# cpu_speed fill value 
try:
    cursor.execute("UPDATE laptop_dataset SET cpu_speed = CAST(REPLACE(SUBSTRING_INDEX(Cpu, ' ', -1), 'GHz', '') AS DECIMAL(10,2))")
    conn.commit()
    print("cpu_speed column values filled successfully")
except Exception as e:
    print("Error filling cpu_speed column:", e)


# Drop Cpu column
try:
    cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN Cpu")
    conn.commit()
    print("Cpu column removed successfully")
except Exception as e:
    print("Error No remove Cpu column", e)




# 14. Screen Resolution
try:
    cursor.execute("ALTER TABLE laptop_dataset " \
    "ADD COLUMN resolution_width INTEGER AFTER ScreenResolution," \
    "ADD COLUMN resolution_height INTEGER AFTER resolution_width")
    conn.commit()
    print("Added columns: resolution_width, resolution_height successfully")
except Exception as e:
    print("Error adding new resolution_width, resolution_height columns:", e)


# resolution_width fill
try:
    cursor.execute("UPDATE laptop_dataset SET resolution_width = CAST(TRIM(" \
    "SUBSTRING_INDEX(SUBSTRING_INDEX(ScreenResolution, 'x', 1), ' ', -1)) " \
    "AS UNSIGNED) WHERE ScreenResolution LIKE '%x%'")
    conn.commit()
    print("resolution_width column values filled successfully")
except Exception as e:
    print("Error filling resolution_width column:", e)

# resolution_height fill
try:
    cursor.execute("UPDATE laptop_dataset SET resolution_height = CAST(SUBSTRING_INDEX(ScreenResolution, 'x', -1)" \
    " AS UNSIGNED) WHERE ScreenResolution LIKE '%x%'")
    conn.commit()
    print("resolution_height column values filled successfully")
except Exception as e:
    print("Error filling resolution_height column:", e)



# touch screen laptop
try:
    cursor.execute("ALTER TABLE laptop_dataset ADD COLUMN touchscreen INTEGER AFTER resolution_height")
    conn.commit()
    print("Added column: touchscreen successfully")
except Exception as e:
    print("Error adding new touchscreen columns:", e)


# fill touchscreen value
try:
    cursor.execute("UPDATE laptop_dataset SET touchscreen = ScreenResolution LIKE '%Touch%'")
    conn.commit()
    print("touchscreen column values filled successfully")
except Exception as e:
    print("Error filling touchscreen column:", e)


# Drop ScreenResolution column
try:
    cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN ScreenResolution")
    conn.commit()
    print("ScreenResolution column removed successfully")
except Exception as e:
    print("Error No remove ScreenResolution column", e)




# 15. Memory 
try:
    cursor.execute("ALTER TABLE laptop_dataset " \
    "ADD COLUMN memory_type VARCHAR(255) AFTER Memory, " \
    "ADD COLUMN primary_storage INTEGER AFTER memory_type, " \
    "ADD COLUMN secondary_storage INTEGER AFTER primary_storage")
    conn.commit()
    print("Added columns: memory_type, primary_storage, secondary_storage successfully")
except Exception as e:
    print("Error adding new Memory columns:", e)


# fill memory type value
try:
    cursor.execute("UPDATE laptop_dataset SET memory_type = CASE " \
    "WHEN Memory LIKE '%SSD%' AND Memory LIKE '%HDD%' THEN 'Hybrid'" \
    "WHEN Memory LIKE '%SSD%' THEN 'SSD' " \
    "WHEN Memory LIKE '%HDD%' THEN 'HDD' " \
    "WHEN Memory LIKE '%Flash Storage%' THEN 'Flash Storage' " \
    "WHEN Memory LIKE '%Hybrid%' THEN 'Hybrid' " \
    "WHEN Memory LIKE '%Flash Storage%' AND Memory LIKE '%HDD%' THEN 'Flash Storage' " \
    "ELSE NULL " \
    "END")
    conn.commit()
    print("memory_type column values updated successfully")
except Exception as e:
    print("Error changing memory_type column:", e)


# fill primary_storage value
try:
    cursor.execute("UPDATE laptop_dataset SET primary_storage = " \
    "REGEXP_SUBSTR(SUBSTRING_INDEX(Memory, '+',1), '[0-9]+')")
    conn.commit()
    print("primary_storage column values filled successfully")
except Exception as e:
    print("Error fill primary_storage column", e)


# fill secondary_storage value
try:
    cursor.execute("UPDATE laptop_dataset SET secondary_storage = CASE WHEN Memory LIKE '%+%'" \
    " THEN REGEXP_SUBSTR(SUBSTRING_INDEX(Memory,'+',-1),'[0-9]+') ELSE 0 END")
    conn.commit()
    print("secondary_storage column values filled successfully")
except Exception as e:
    print("Error fill secondary_storage column", e)


# 1TB to 1024 GB
try:
    cursor.execute("UPDATE laptop_dataset SET primary_storage = CASE " \
    "WHEN primary_storage <= 2 THEN primary_storage * 1024 " \
    "ELSE primary_storage " \
    "END")
    
    cursor.execute("UPDATE laptop_dataset SET secondary_storage = CASE" \
    " WHEN secondary_storage <= 2 AND secondary_storage > 0 THEN secondary_storage * 1024" \
    " ELSE secondary_storage" \
    " END")
    
    conn.commit()
    print("Converted TB values to GB in primary_storage & secondary_storage successfully")
except Exception as e:
    print("Error changing primary_storage, secondary_storage column:", e)



# Drop Memory column
try:
    cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN Memory")
    conn.commit()
    print("Memory column removed successfully")
except Exception as e:
    print("Error No remove Memory column", e)




# Drop Gpu Name column
try:
    cursor.execute("ALTER TABLE laptop_dataset DROP COLUMN gpu_name")
    conn.commit()
    print("Gpu Name column removed successfully")
except Exception as e:
    print("Error No remove Gpu Name column", e)


cursor.close()
conn.close()



