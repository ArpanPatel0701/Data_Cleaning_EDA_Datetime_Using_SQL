import mysql.connector
from mysql.connector import Error
import pandas as pd
import getpass

# Get MySQL password
password = getpass.getpass("Enter MySQL password: ")

# Connect to MySQL
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="flights"
    )
    cursor = conn.cursor()
    if conn.is_connected():
        print("Connected to MySQL database")
except Error as e:
    print("Error while connecting to MySQL", e)
    exit()  # stop script if connection fails







# 1. Month with most number of flights
query1 = """
SELECT MONTHNAME(Date_of_Journey) AS Month, COUNT(*) AS Total
FROM flights
GROUP BY MONTHNAME(Date_of_Journey)
ORDER BY COUNT(*) DESC
LIMIT 1
"""
print(pd.read_sql_query(query1, conn))




# 2. Weekday with most costly flights
query2 = """
SELECT DAYNAME(Date_of_Journey) AS Weekday, AVG(Price) AS AvgPrice
FROM flights
GROUP BY DAYNAME(Date_of_Journey)
ORDER BY AVG(Price) DESC
LIMIT 1
"""
print(pd.read_sql_query(query2, conn))




# 3. Number of Indigo flights every month
query3 = """
SELECT MONTH(Date_of_Journey) AS MonthNum, MONTHNAME(Date_of_Journey) AS MonthName, COUNT(*) AS Total
FROM flights
WHERE Airline = 'IndiGo'
GROUP BY MonthNum, MonthName
ORDER BY MonthNum ASC
"""
print(pd.read_sql_query(query3, conn))




# 4. Find list of all flights that depart between 10AM and 2PM from Banglore to Delhi
query4 = """
SELECT * FROM flights 
WHERE Source = 'Banglore' AND Destination = 'Delhi' 
AND Dep_Time > '10:00:00' AND Dep_Time < '14:00:00'
"""
print(pd.read_sql_query(query4, conn))




# 5. Find the number of flights departing on weekends from Bangalore
query5 = """
SELECT COUNT(*) FROM flights 
WHERE Source = 'Banglore' AND DAYNAME(Date_of_Journey) IN ('saturday','sunday')
"""
print(pd.read_sql_query(query5, conn))




# 6. Calculate the arrival time for all flights by adding the duration to the departure time.
try:
    cursor.execute("ALTER TABLE flights ADD COLUMN `Departure` DATETIME")
    conn.commit()
    print("Column Add successfully")
except Exception as e:
    print("Error Adding column: ", e)




try:
    cursor.execute("UPDATE flights SET Departure = STR_TO_DATE(CONCAT(Date_of_Journey, ' ', Dep_Time), '%Y-%m-%d %H:%i')")
    conn.commit()
    print("Fill value in Departure successfully")
except Exception as e:
    print("Error No fill value in Departure column: ", e)



# Duration time convert minutes
# create new columns : Duration_mins and Arrival
try:
    cursor.execute("ALTER TABLE flights ADD COLUMN `Duration_mins` INTEGER, ADD COLUMN `Arrival` DATETIME")
    conn.commit()
    print("Columns Add successfully")
except Exception as e:
    print("Error Adding columns: ", e)



try:
    cursor.execute("""
    UPDATE flights
    SET Duration_mins =
      CASE
        WHEN Duration LIKE '%h %m%' THEN
          CAST(SUBSTRING_INDEX(Duration,'h',1) AS UNSIGNED) * 60
          + CAST(REPLACE(SUBSTRING_INDEX(Duration, ' ', -1), 'm', '') AS UNSIGNED)
        WHEN Duration LIKE '%h%' THEN
          CAST(SUBSTRING_INDEX(Duration,'h',1) AS UNSIGNED) * 60
        WHEN Duration LIKE '%m%' THEN
          CAST(REPLACE(Duration,'m','') AS UNSIGNED)
        ELSE NULL
      END
    """)
    conn.commit()
    print("Calculated Duration_mins successfully")
except Error as e:
    print("Error calculating Duration_mins:", e)


try:
    cursor.execute("UPDATE flights SET Arrival = DATE_ADD(Departure, INTERVAL Duration_mins MINUTE)")
    conn.commit()
    print("Calculated Arrival datetimes successfully")
except Error as e:
    print("Error calculating Arrival:", e)





# 7. Calculate the arrival date for all the flights
query7 = "SELECT DATE(Arrival) FROM flights"
print(pd.read_sql_query(query7, conn))




# 8. Find the number of flights which travel on multiple dates.
query8 = "SELECT COUNT(*) FROM flights WHERE DATE(Departure) != DATE(Arrival)"
print(pd.read_sql_query(query8, conn))




# 9. Calculate the average duration of flights between two city pairs. This answer should in xh ym format
query9 = "SELECT Source, Destination, TIME_FORMAT(SEC_TO_TIME(AVG(Duration_mins)*60), '%kh:%im')" \
" AS 'avg_duration' FROM flights GROUP BY Source, Destination"
print(pd.read_sql_query(query9, conn))





# 10. Find all flights which departed before midnight but arrived at their destination after midnight having only 0 stop.
query10 = "SELECT * FROM flights WHERE Total_Stops = 'non-stop' AND DATE(Departure) < DATE(Arrival)"
print(pd.read_sql_query(query10, conn))




# 11. Find quarter wise number of flights for each airline
query11 = "SELECT Airline,QUARTER(Departure), COUNT(*) FROM flights GROUP BY Airline, QUARTER(Departure)"
print(pd.read_sql_query(query11, conn))




# 12. Average time duration for flights that have 1 stop vs more than 1 stops
query12 = """
WITH temp_table AS (
    SELECT *, 
           CASE
               WHEN Total_Stops = 'non_stop' THEN 'non_stop'
               WHEN Total_Stops = '1 stop' THEN '1 stop'
               ELSE 'more than 1 stop'
           END AS temp
    FROM flights
)
SELECT temp, TIME_FORMAT(SEC_TO_TIME(AVG(Duration_mins) * 60), '%kh %im') AS avg_duration, 
AVG(Price) AS 'avg_price' FROM temp_table GROUP BY temp;
"""

print(pd.read_sql_query(query12, conn))





# 13. Find all Air India flights in a given date range originating from Delhi
# 1 March 2019 to 10 March 2019
query13 = "SELECT * FROM flights WHERE Source = 'Delhi' AND " \
"DATE(Departure) BETWEEN '2019-03-01' AND '2019-03-10'"
print(pd.read_sql_query(query13, conn))





# 14. Find the longest flight of each airline
query14 = "SELECT Airline, TIME_FORMAT(SEC_TO_TIME(MAX(Duration_mins) * 60), '%kh %im') AS max_duration" \
" FROM flights GROUP BY Airline ORDER BY MAX(Duration_mins) DESC"
print(pd.read_sql_query(query14, conn))





# 15. Find all the pair of cities having average time duration > 3 hours
query15 = "SELECT Source, Destination, " \
"TIME_FORMAT(SEC_TO_TIME(AVG(Duration_mins) * 60), '%kh %im') AS avg_duration FROM flights " \
"GROUP BY Source, Destination HAVING AVG(Duration_mins) > 180"
print(pd.read_sql_query(query15, conn))





# 16. Make a weekday vs time grid showing frequency of flights from Banglore and Delhi
query16 = """
SELECT DAYNAME(Departure) AS weekday,
       SUM(CASE WHEN HOUR(Departure) BETWEEN 0 AND 5  THEN 1 ELSE 0 END) AS `12AM-6AM`,
       SUM(CASE WHEN HOUR(Departure) BETWEEN 6 AND 11 THEN 1 ELSE 0 END) AS `6AM-12PM`,
       SUM(CASE WHEN HOUR(Departure) BETWEEN 12 AND 17 THEN 1 ELSE 0 END) AS `12PM-6PM`,
       SUM(CASE WHEN HOUR(Departure) BETWEEN 18 AND 23 THEN 1 ELSE 0 END) AS `6PM-12AM`
FROM flights
WHERE Source = 'Banglore' AND Destination = 'Delhi'
GROUP BY weekday
ORDER BY DAYOFWEEK(MIN(Departure));
"""

print(pd.read_sql_query(query16, conn))





# 17. Make a weekday vs time arid showing avg flight price from Ranglore and Delhi
query17 = """
SELECT DAYNAME(Departure) AS weekday,
       AVG(CASE WHEN HOUR(Departure) BETWEEN 0 AND 5  THEN Price ELSE NULL END) AS `12AM-6AM`,
       AVG(CASE WHEN HOUR(Departure) BETWEEN 6 AND 11 THEN Price ELSE NULL END) AS `6AM-12PM`,
       AVG(CASE WHEN HOUR(Departure) BETWEEN 12 AND 17 THEN Price ELSE NULL END) AS `12PM-6PM`,
       AVG(CASE WHEN HOUR(Departure) BETWEEN 18 AND 23 THEN Price ELSE NULL END) AS `6PM-12AM`
FROM flights
WHERE Source = 'Banglore' AND Destination = 'Delhi'
GROUP BY weekday
ORDER BY DAYOFWEEK(MIN(Departure));
"""

print(pd.read_sql_query(query17, conn))

