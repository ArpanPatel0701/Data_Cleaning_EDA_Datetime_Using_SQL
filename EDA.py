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


# index column add
try:
    cursor.execute("ALTER TABLE laptop_dataset ADD `index` INT FIRST")
    cursor.execute("SET @rownum = -1")
    cursor.execute("UPDATE laptop_dataset SET `index` = (@rownum := @rownum + 1)")
    conn.commit()
    print("index column added successfully")
except Exception as e:
    print("Error not add column: ", e)




# 1.  head -> tail -> sample
print(pd.read_sql_query("SELECT * FROM laptop_dataset ORDER BY `index` LIMIT 5", conn))

print(pd.read_sql_query("SELECT * FROM laptop_dataset ORDER BY `index` DESC LIMIT 5", conn))

print(pd.read_sql_query("SELECT * FROM laptop_dataset ORDER BY rand() LIMIT 5", conn))




# 2.  for numerical cols : 8 number sumary [count, min, max, mean, std, q1, q2, q3]
print(pd.read_sql_query("SELECT COUNT(Price) AS count_price,MIN(Price) AS min_price," \
"MAX(Price) AS max_price, AVG(Price) AS avg_price,STD(Price) AS std_price," \
"SUBSTRING_INDEX(GROUP_CONCAT(Price ORDER BY Price), ',', CEIL(0.25 * COUNT(*))) AS Q1," \
"SUBSTRING_INDEX(GROUP_CONCAT(Price ORDER BY Price), ',', CEIL(0.5 * COUNT(*))) AS median," \
"SUBSTRING_INDEX(GROUP_CONCAT(Price ORDER BY Price), ',', CEIL(0.75 * COUNT(*))) AS Q3 " \
"FROM laptop_dataset", conn))




# missing values
print(pd.read_sql_query("SELECT COUNT(Price) FROM laptop_dataset WHERE Price IS NULL ", conn))



# outliers
outlier_query = """
SELECT d.*
FROM laptop_dataset d
CROSS JOIN (
    SELECT 
        CAST(
            SUBSTRING_INDEX(
                SUBSTRING_INDEX(GROUP_CONCAT(Price ORDER BY Price), ',', FLOOR(0.25*COUNT(*)+1)), ',', -1
            ) AS DECIMAL(10,2)
        ) AS Q1,
        CAST(
            SUBSTRING_INDEX(
                SUBSTRING_INDEX(GROUP_CONCAT(Price ORDER BY Price), ',', FLOOR(0.75*COUNT(*)+1)), ',', -1
            ) AS DECIMAL(10,2)
        ) AS Q3
    FROM laptop_dataset
) q
WHERE d.Price < (q.Q1 - (1.5 * (q.Q3 - q.Q1)))
   OR d.Price > (q.Q3 + (1.5 * (q.Q3 - q.Q1)));
"""
print(pd.read_sql_query(outlier_query, conn))





# horizontal histogram
histogram = """
SELECT t.buckets,
       REPEAT('*', COUNT(*)/5) AS histogram
FROM (
    SELECT Price,
           CASE 
               WHEN Price BETWEEN 0 AND 25000 THEN '0-25K'
               WHEN Price BETWEEN 25001 AND 50000 THEN '25K-50K'
               WHEN Price BETWEEN 50001 AND 75000 THEN '50K-75K'
               WHEN Price BETWEEN 75001 AND 100000 THEN '75K-100K'
               ELSE '>100K'
           END AS buckets
    FROM laptop_dataset
) t
GROUP BY t.buckets
ORDER BY MIN(Price);
"""

print(pd.read_sql_query(histogram, conn))






# 3.  for categorical cols  :  value counts
print(pd.read_sql_query("SELECT Company, COUNT(Company) FROM laptop_dataset GROUP BY Company",conn))




# categorical col missing values
print(pd.read_sql_query("SELECT COUNT(memory_type) FROM laptop_dataset WHERE memory_type IS NULL", conn))




# 4.  numerical - numerical : scatterplot
print(pd.read_sql_query("SELECT cpu_speed, Price FROM laptop_dataset", conn))




# correlation
# correlation between cpu_speed and Price
correlation_query = """
SELECT 
    (AVG(cpu_speed * Price) - AVG(cpu_speed) * AVG(Price)) / 
    (STDDEV(cpu_speed) * STDDEV(Price)) AS correlation_cpu_price
FROM laptop_dataset;
"""
print(pd.read_sql_query(correlation_query, conn))



# 5.  categorical - categorical :  contigency table 
print(pd.read_sql_query("SELECT Company, " \
"SUM(CASE WHEN Touchscreen = 1 THEN 1 ELSE 0 END) AS 'Touchscreen_yes', " \
"SUM(CASE WHEN Touchscreen = 0 THEN 1 ELSE 0 END)  AS 'Touchscreen_no' " \
"FROM laptop_dataset GROUP BY Company",conn))


print(pd.read_sql_query("SELECT Company, " \
"SUM(CASE WHEN cpu_brand = 'Intel' THEN 1 ELSE 0 END) AS intel, " \
"SUM(CASE WHEN cpu_brand = 'AMD' THEN 1 ELSE 0 END) AS amd, " \
"SUM(CASE WHEN cpu_brand = 'Samsung' THEN 1 ELSE 0 END) AS samsung " \
"FROM laptop_dataset GROUP BY Company",conn))





# 6.  numerical - categorical :  compare distribution across categories
print(pd.read_sql_query("SELECT Company, MIN(Price), MAX(Price), AVG(Price), STD(Price)" \
" FROM laptop_dataset GROUP BY Company", conn))




# 7.  missinng value treatment

# try:
#     cursor.execute("UPDATE laptop_dataset SET Price = NULL " \
#     "WHERE `index` IN (7,869,1148,827,865,821,1056,1043,692,1114)")
#     conn.commit()
#     print("10 Price values remove successfully")
# except Exception as e:
#     print("Not remove 10 price values: ", e)



print(pd.read_sql_query("SELECT * FROM laptop_dataset WHERE Price IS NULL", conn))


# replace missing values with mean of price

# try:
#     cursor.execute("UPDATE laptop_dataset SET Price = (SELECT AVG(Price) FROM laptop_dataset) WHERE Price IS NULL")
#     conn.commit()
#     print("Fill mean value in price col successfully")
# except Exception as e:
#     print("Not fill values in price col: ", e)



# replace missing values with mean price of corresponding company

# try:
#     cursor.execute("UPDATE laptop_dataset l1 SET Price = "
#     "(SELECT AVG(Price) FROM laptop_dataset l2 WHERE l2.Company = l1.Company) WHERE Price IS NULL")
#     conn.commit()
#     print("Fill mean value in price col successfully")
# except Exception as e:
#     print("Not fill values in price col: ", e)



# corresponsing company + processor
try:
    cursor.execute("""
        UPDATE laptop_dataset l1
        JOIN (
            SELECT Company, cpu_name, AVG(Price) AS avg_price
            FROM laptop_dataset
            WHERE Price IS NOT NULL
            GROUP BY Company, cpu_name
        ) l2
        ON l1.Company = l2.Company AND l1.cpu_name = l2.cpu_name
        SET l1.Price = l2.avg_price
        WHERE l1.Price IS NULL
    """)
    conn.commit()
    print("Fill mean value in price col successfully")
except Exception as e:
    print("Not fill values in price col: ", e)



print(pd.read_sql_query("SELECT * FROM laptop_dataset WHERE Price IS NULL", conn))






#  8.  feature engineering :   ppi
# create new column
try:
    cursor.execute("ALTER TABLE laptop_dataset ADD COLUMN ppi INTEGER")
    conn.commit()
    print("ppi add column successfully")
except Exception as e:
    print("Error adding ppi column: ",e)



try:
    cursor.execute("""
        UPDATE laptop_dataset 
        SET ppi = ROUND(SQRT(POW(resolution_width, 2) + POW(resolution_height, 2)) / Inches, 0)
    """)
    conn.commit()
    print("ppi values filled successfully")
except Exception as e:
    print("Not fill ppi values:", e)




#  screen_size_bracket
# create column screen_size
try:
    cursor.execute("ALTER TABLE laptop_dataset ADD COLUMN screen_size VARCHAR(255) AFTER Inches")
    conn.commit()
    print("screen_size add column successfully")
except Exception as e:
    print("Error adding screen_size column: ",e)





try:
    cursor.execute("""
        UPDATE laptop_dataset 
        SET screen_size = 
                   CASE
                        WHEN Inches < 14.0 THEN 'small'
                        WHEN Inches >= 14.0 AND Inches < 17.0 THEN 'medium'
                        ELSE 'large'
                   END
    """)
    conn.commit()
    print("screen_size values filled successfully")
except Exception as e:
    print("Not fill screen_size values:", e)




#  9.  one hot encoding

print(pd.read_sql_query("SELECT DISTINCT gpu_brand FROM laptop_dataset", conn))


try:
    cursor.execute("ALTER TABLE laptop_dataset ADD COLUMN intel INTEGER AFTER gpu_brand, " \
    "ADD COLUMN amd INTEGER AFTER intel, ADD COLUMN nvidia INTEGER AFTER amd," \
    "ADD COLUMN arm INTEGER AFTER nvidia")
    conn.commit()
    print("intel,amd,nvidia,arm add column successfully")
except Exception as e:
    print("Error adding intel,amd,nvidia,arm column: ",e)




try:
    cursor.execute("""
        UPDATE laptop_dataset 
        SET intel  = CASE WHEN gpu_brand = 'Intel'  THEN 1 ELSE 0 END,
                   amd    = CASE WHEN gpu_brand = 'AMD'    THEN 1 ELSE 0 END,
                   nvidia = CASE WHEN gpu_brand = 'Nvidia' THEN 1 ELSE 0 END,
                   arm = CASE WHEN gpu_brand = 'ARM'    THEN 1 ELSE 0 END;
    """)
    conn.commit()
    print("intel,amd,nvidia,arm values filled successfully")
except Exception as e:
    print("Not fill intel,amd,nvidia,arm values:", e)








# --- screen_size one-hot columns (small, medium, large) -----------------------
try:
    cursor.execute(
        "ALTER TABLE laptop_dataset "
        "ADD COLUMN small INTEGER AFTER screen_size, "
        "ADD COLUMN medium INTEGER AFTER small, "
        "ADD COLUMN large INTEGER AFTER medium"
    )
    conn.commit()
    print("small, medium, large columns added successfully")
except Exception as e:
    print("Error adding small, medium, large columns: ", e)

try:
    update_screen_sql = """
    UPDATE laptop_dataset
    SET small  = CASE WHEN screen_size = 'small'  THEN 1 ELSE 0 END,
        medium = CASE WHEN screen_size = 'medium' THEN 1 ELSE 0 END,
        large  = CASE WHEN screen_size = 'large'  THEN 1 ELSE 0 END
    """
    cursor.execute(update_screen_sql)
    conn.commit()
    print("screen_size one-hot columns updated successfully.")
except Exception as e:
    print("Error updating screen_size one-hot columns:", e)





# --- cpu_brand one-hot columns -----------------------
print(pd.read_sql_query("SELECT DISTINCT cpu_brand FROM laptop_dataset", conn))



try:
    cursor.execute(
        "ALTER TABLE laptop_dataset "
        "ADD COLUMN intel_cpu INTEGER AFTER cpu_brand, "
        "ADD COLUMN amd_cpu INTEGER AFTER intel_cpu, "
        "ADD COLUMN samsung_cpu INTEGER AFTER amd_cpu"
    )
    conn.commit()
    print("intel_cpu,amd_cpu,samsung_cpu columns added successfully")
except Exception as e:
    print("Error adding intel_cpu,amd_cpu,samsung_cpu columns: ", e)

try:
    update_cpu_brand_sql = """
    UPDATE laptop_dataset
    SET intel_cpu  = CASE WHEN cpu_brand = 'Intel'  THEN 1 ELSE 0 END,
        amd_cpu = CASE WHEN cpu_brand = 'AMD' THEN 1 ELSE 0 END,
        samsung_cpu  = CASE WHEN cpu_brand = 'Samsung'  THEN 1 ELSE 0 END
    """
    cursor.execute(update_cpu_brand_sql)
    conn.commit()
    print("cpu_brand one-hot columns updated successfully.")
except Exception as e:
    print("Error updating cpu_brand one-hot columns:", e)







# --- memory_type one-hot columns -----------------------
print(pd.read_sql_query("SELECT DISTINCT memory_type FROM laptop_dataset", conn))


try:
    cursor.execute(
        "ALTER TABLE laptop_dataset "
        "ADD COLUMN ssd INTEGER AFTER memory_type, "
        "ADD COLUMN flash_storage INTEGER AFTER ssd, "
        "ADD COLUMN hdd INTEGER AFTER flash_storage, "
        "ADD COLUMN hybrid INTEGER AFTER hdd, "
        "ADD COLUMN none INTEGER AFTER hybrid"
    )
    conn.commit()
    print("ssd, flash_storage, hdd, hybrid, none columns added successfully")
except Exception as e:
    print("Error adding ssd, flash_storage, hdd, hybrid, none columns: ", e)


try:
    update_memory_sql = """
    UPDATE laptop_dataset
    SET ssd           = CASE WHEN memory_type = 'SSD'           THEN 1 ELSE 0 END,
        flash_storage = CASE WHEN memory_type = 'Flash Storage' THEN 1 ELSE 0 END,
        hdd           = CASE WHEN memory_type = 'HDD'           THEN 1 ELSE 0 END,
        hybrid        = CASE WHEN memory_type = 'Hybrid'        THEN 1 ELSE 0 END,
        none          = CASE WHEN memory_type = 'None'          THEN 1 ELSE 0 END
    """
    cursor.execute(update_memory_sql)
    conn.commit()
    print("memory_type one-hot columns updated successfully.")
except Exception as e:
    print("Error updating memory_type one-hot columns:", e)





# # --- OpSys one-hot columns -----------------------
print(pd.read_sql_query("SELECT DISTINCT OpSys FROM laptop_dataset", conn))


try:
    cursor.execute(
        "ALTER TABLE laptop_dataset "
        "ADD COLUMN macos INTEGER AFTER OpSys, "
        "ADD COLUMN other INTEGER AFTER macos, "
        "ADD COLUMN windows INTEGER AFTER other, "
        "ADD COLUMN linux INTEGER AFTER windows"
    )
    conn.commit()
    print("macos, other, windows, linux columns added successfully")
except Exception as e:
    print("Error adding macos, other, windows, linux columns: ", e)


try:
    update_opsys_sql = """
    UPDATE laptop_dataset
    SET macos   = CASE WHEN OpSys = 'MacOS'   THEN 1 ELSE 0 END,
        other   = CASE WHEN OpSys = 'Other'   THEN 1 ELSE 0 END,
        windows = CASE WHEN OpSys = 'Windows' THEN 1 ELSE 0 END,
        linux   = CASE WHEN OpSys = 'Linux'   THEN 1 ELSE 0 END
    """
    cursor.execute(update_opsys_sql)
    conn.commit()
    print("OpSys one-hot columns updated successfully.")
except Exception as e:
    print("Error updating OpSys one-hot columns:", e)



