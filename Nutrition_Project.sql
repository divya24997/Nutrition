1.Top 5 regions with the highest average obesity levels in the most recent year(2022)

SELECT REGION,AVG(MEAN_ESTIMATE) AS AVG_OBS_LVL 
FROM NUTRITION_PROJECT.OBESITY 
WHERE YEAR = 2022 GROUP BY REGION 
ORDER BY AVG_OBS_LVL DESC
LIMIT 5;

2.Top 5 countries with highest obesity estimates

SELECT COUNTRY,AVG(MEAN_ESTIMATE) AS AVG_OBS_LVL 
FROM NUTRITION_PROJECT.OBESITY 
GROUP BY COUNTRY 
ORDER BY AVG_OBS_LVL DESC
LIMIT 5;

3.Obesity trend in India over the years(Mean_estimate)

SELECT COUNTRY,YEAR,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
FROM NUTRITION_PROJECT.OBESITY
GROUP BY COUNTRY,YEAR
ORDER BY COUNTRY,YEAR;

4.Average obesity by gender

SELECT GENDER,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
FROM NUTRITION_PROJECT.OBESITY
GROUP BY GENDER;

5.Country count by obesity level category and age group

SELECT AGE_GROUP,OBESITY_LEVEL,COUNT(DISTINCT COUNTRY) AS COUNTRY_COUNT
FROM NUTRITION_PROJECT.OBESITY
GROUP BY AGE_GROUP,OBESITY_LEVEL;

6.Top 5 countries least reliable countries(with highest CI_Width) and Top 5 most consistent countries (smallest average CI_Width)

SELECT COUNTRY,AVG(CI_Width) AS AVG_CI_WIDTH 
FROM NUTRITION_PROJECT.OBESITY
GROUP BY COUNTRY
ORDER BY AVG_CI_WIDTH LIMIT 5;

SELECT COUNTRY,AVG(CI_Width) AS AVG_CI_WIDTH 
FROM NUTRITION_PROJECT.OBESITY
GROUP BY COUNTRY
ORDER BY AVG_CI_WIDTH DESC LIMIT 5;

7.Average obesity by age group

SELECT AGE_GROUP,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
FROM NUTRITION_PROJECT.OBESITY
GROUP BY AGE_GROUP;

8.Top 10 Countries with consistent low obesity (low average + low CI)over the years

SELECT
    country,
    AVG(Mean_estimate) AS avg_obesity,
    AVG(CI_WIDTH) AS avg_CI
FROM nutrition_project.OBESITY
GROUP BY country
ORDER BY avg_obesity ASC,avg_CI ASC
LIMIT 10;

9.Countries where female obesity exceeds male by large margin (same year)

SELECT M.COUNTRY,M.YEAR,M.SUM_MALE,F.SUM_FEMALE FROM
(SELECT COUNTRY,YEAR,SUM(MEAN_ESTIMATE) AS SUM_MALE FROM NUTRITION_PROJECT.OBESITY
WHERE GENDER = 'Male' GROUP BY COUNTRY,YEAR ) M JOIN
(SELECT COUNTRY,YEAR,SUM(MEAN_ESTIMATE) AS SUM_FEMALE FROM NUTRITION_PROJECT.OBESITY
WHERE GENDER = 'Female' GROUP BY COUNTRY,YEAR ) F
ON M.YEAR = F.YEAR AND M.COUNTRY = F.COUNTRY AND SUM_FEMALE-SUM_MALE>5;

10.Global average obesity percentage per year

SELECT 
    Year,
    AVG(Mean_Estimate) AS Global_Obesity_Percentage
FROM 
    nutrition_project.obesity
GROUP BY 
    Year
ORDER BY 
    Year;
	
11.Avg. malnutrition by age group

SELECT 
    Age_Group,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Age_Group
ORDER BY 
    Age_Group;

12.Top 5 countries with highest malnutrition(mean_estimate)

SELECT 
    Country,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Country
ORDER BY 
    Avg_Malnutrition DESC
LIMIT 5;

13.Malnutrition trend in African region over the years

SELECT 
    Year,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
WHERE 
    Region = 'Africa'
GROUP BY 
    Year
ORDER BY 
    Year;

14.Gender-based average malnutrition

SELECT 
    Gender,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Gender
ORDER BY 
    Avg_Malnutrition DESC;

15.Malnutrition level-wise (average CI_Width by age group)

SELECT 
    Age_Group,
    Malnutrition_Level,
    AVG(CI_Width) AS Avg_CI_Width
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Age_Group, Malnutrition_Level
ORDER BY 
    Age_Group, Avg_CI_Width DESC;

16.Yearly malnutrition change in specific countries(India, Nigeria, Brazil)

SELECT 
    Country,
    Year,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
WHERE 
    Country IN ('India', 'Nigeria', 'Brazil')
GROUP BY 
    Country, Year
ORDER BY 
    Country, Year;

17.Regions with lowest malnutrition averages

SELECT 
    Region,
    AVG(Mean_Estimate) AS Avg_Malnutrition
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Region
ORDER BY 
    Avg_Malnutrition ASC
LIMIT 5;  

18.Countries with increasing malnutrition (💡 Hint: Use MIN() and MAX()   on Mean_Estimate per country to compare early vs. recent malnutrition levels, and filter where the difference is positive using HAVING.)

SELECT 
    Country,
    MIN(Mean_Estimate) AS Earliest_Malnutrition,
    MAX(Mean_Estimate) AS Latest_Malnutrition,
    (MAX(Mean_Estimate) - MIN(Mean_Estimate)) AS Difference
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Country
HAVING 
    (MAX(Mean_Estimate) - MIN(Mean_Estimate)) > 0
ORDER BY 
    Difference DESC;

19.Min/Max malnutrition levels year-wise comparison

SELECT 
    Year,
    MIN(Mean_Estimate) AS Min_Malnutrition,
    MAX(Mean_Estimate) AS Max_Malnutrition
FROM 
    nutrition_project.malnutrition
GROUP BY 
    Year
ORDER BY 
    Year;

20.High CI_Width flags for monitoring(CI_width > 5)

SELECT 
    Country,
    Year,
    Age_Group,
    Gender,
    Mean_Estimate,
    CI_Width,
    Malnutrition_Level
FROM 
    nutrition_project.malnutrition
WHERE 
    CI_Width > 5
ORDER BY 
    CI_Width DESC;

21.Obesity vs malnutrition comparison by country(any 5 countries)

SELECT 
    o.Country,
    o.Avg_Obesity,
    m.Avg_Malnutrition
FROM 
    (SELECT Country, AVG(Mean_Estimate) AS Avg_Obesity
     FROM nutrition_project.obesity
     WHERE Country IN ('India', 'Nigeria', 'Brazil', 'Norway', 'China')
     GROUP BY Country) AS o
JOIN 
    (SELECT Country, AVG(Mean_Estimate) AS Avg_Malnutrition
     FROM nutrition_project.malnutrition
     WHERE Country IN ('India', 'Nigeria', 'Brazil', 'Norway', 'China')
     GROUP BY Country) AS m
ON o.Country = m.Country
ORDER BY o.Country;

22.Gender-based disparity in both obesity and malnutrition


SELECT
    o.Gender AS Gender,
    o.Avg_Obesity,
    m.Avg_Malnutrition
FROM
    (SELECT Gender, AVG(Mean_Estimate) AS Avg_Obesity
     FROM nutrition_project.obesity
     GROUP BY Gender) o
JOIN
    (SELECT Gender, AVG(Mean_Estimate) AS Avg_Malnutrition
     FROM nutrition_project.malnutrition
     GROUP BY Gender) m
ON o.Gender = m.Gender;

23.Region-wise avg estimates side-by-side(Africa and America)

SELECT 
    o.Region,
    o.Avg_Obesity,
    m.Avg_Malnutrition
FROM
    (SELECT Region, AVG(Mean_Estimate) AS Avg_Obesity
     FROM nutrition_project.obesity
     WHERE Region IN ('Africa','Americas')
     GROUP BY Region) AS o
JOIN
    (SELECT Region, AVG(Mean_Estimate) AS Avg_Malnutrition
     FROM nutrition_project.malnutrition
     WHERE Region IN ('Africa','Americas')
     GROUP BY Region) AS m
ON o.Region = m.Region;

24.Countries with obesity up & malnutrition down

WITH Obesity_Change AS (
    SELECT 
        Country,
        MIN(Mean_Estimate) AS Obesity_Earliest,
        MAX(Mean_Estimate) AS Obesity_Latest
    FROM nutrition_project.obesity
    GROUP BY Country
),
Malnutrition_Change AS (
    SELECT 
        Country,
        MIN(Mean_Estimate) AS Malnutrition_Earliest,
        MAX(Mean_Estimate) AS Malnutrition_Latest
    FROM nutrition_project.malnutrition
    GROUP BY Country
)
SELECT 
    o.Country,
    o.Obesity_Earliest,
    o.Obesity_Latest,
    m.Malnutrition_Earliest,
    m.Malnutrition_Latest
FROM Obesity_Change o
JOIN Malnutrition_Change m
ON o.Country = m.Country
WHERE (o.Obesity_Latest - o.Obesity_Earliest) > 0     
  AND (m.Malnutrition_Latest - m.Malnutrition_Earliest) < 0  
ORDER BY (o.Obesity_Latest - o.Obesity_Earliest) DESC;

25.Age-wise trend analysis

SELECT 
    o.Age_Group,
    o.Year,
    o.Avg_Obesity,
    m.Avg_Malnutrition
FROM
    (SELECT Age_Group, Year, AVG(Mean_Estimate) AS Avg_Obesity
     FROM nutrition_project.obesity
     GROUP BY Age_Group, Year) AS o
JOIN
    (SELECT Age_Group, Year, AVG(Mean_Estimate) AS Avg_Malnutrition
     FROM nutrition_project.malnutrition
     GROUP BY Age_Group, Year) AS m
ON o.Age_Group = m.Age_Group AND o.Year = m.Year
ORDER BY o.Age_Group, o.Year;







