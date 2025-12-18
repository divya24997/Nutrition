import streamlit as st
import pymysql
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# ---------------------------
# PAGE CONFIG (MUST BE FIRST)
# ---------------------------
st.set_page_config(layout="wide")

# ---------------------------
# DATABASE CONNECTION
# ---------------------------
@st.cache_resource
def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="Temp4now",
        database="nutrition_project"
    )


# ---------------------------
# PASTEL THEME
# ---------------------------
st.markdown("""
<style>
.stApp {
    /* Dual-shade green gradient */
    background: linear-gradient(to bottom, #2e8b57, #a8e6cf);
    color: #1f5f3b;
}

h1, h2, h3 {
    color: #1f5f3b !important;
}

.sidebar .sidebar-content {
    background-color: #b2dfdb !important;
}
</style>
""", unsafe_allow_html=True)



# ---------------------------
# PREDEFINED QUERIES
# ---------------------------
queries = {
    "Top 5 regions with the highest average obesity levels in the most recent year(2022)":"""
        SELECT REGION,AVG(MEAN_ESTIMATE) AS AVG_OBS_LVL 
        FROM NUTRITION_PROJECT.OBESITY 
        WHERE YEAR = 2022 GROUP BY REGION 
        ORDER BY AVG_OBS_LVL DESC
        LIMIT 5;""",

    "Top 5 countries with highest obesity estimates":"""
        SELECT COUNTRY,AVG(MEAN_ESTIMATE) AS AVG_OBS_LVL 
        FROM NUTRITION_PROJECT.OBESITY 
        GROUP BY COUNTRY 
        ORDER BY AVG_OBS_LVL DESC
        LIMIT 5;""",

    "Obesity trend in India over the years(Mean_estimate)":"""
        SELECT COUNTRY,YEAR,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY COUNTRY,YEAR
        ORDER BY COUNTRY,YEAR;""",

    "Average obesity by gender":"""
        SELECT GENDER,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY GENDER;""",

    "Country count by obesity level category and age group":"""
        SELECT AGE_GROUP,OBESITY_LEVEL,COUNT(DISTINCT COUNTRY) AS COUNTRY_COUNT
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY AGE_GROUP,OBESITY_LEVEL;""",

    "Top 5 countries least reliable countries":"""
        SELECT COUNTRY,AVG(CI_Width) AS AVG_CI_WIDTH 
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY COUNTRY
        ORDER BY AVG_CI_WIDTH LIMIT 5;""",

    "Top 5 most consistent countries":"""
        SELECT COUNTRY,AVG(CI_Width) AS AVG_CI_WIDTH 
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY COUNTRY
        ORDER BY AVG_CI_WIDTH DESC LIMIT 5;""",

    "Average obesity by age group":"""
        SELECT AGE_GROUP,AVG(MEAN_ESTIMATE) AS AVG_OBESITY
        FROM NUTRITION_PROJECT.OBESITY
        GROUP BY AGE_GROUP;""",

    "Top 10 Countries with consistent low obesity (low average + low CI)over the years":"""
        SELECT country,AVG(Mean_estimate) AS avg_obesity,AVG(CI_WIDTH) AS avg_CI
        FROM nutrition_project.OBESITY
        GROUP BY country
        ORDER BY avg_obesity ASC,avg_CI ASC
        LIMIT 10;""",

    "Countries where female obesity exceeds male by large margin ":"""
        SELECT M.COUNTRY,M.YEAR,M.SUM_MALE,F.SUM_FEMALE FROM
        (SELECT COUNTRY,YEAR,SUM(MEAN_ESTIMATE) AS SUM_MALE FROM NUTRITION_PROJECT.OBESITY
            WHERE GENDER = 'Male' GROUP BY COUNTRY,YEAR ) M JOIN
        (SELECT COUNTRY,YEAR,SUM(MEAN_ESTIMATE) AS SUM_FEMALE FROM NUTRITION_PROJECT.OBESITY
            WHERE GENDER = 'Female' GROUP BY COUNTRY,YEAR ) F
        ON M.YEAR = F.YEAR AND M.COUNTRY = F.COUNTRY AND SUM_FEMALE-SUM_MALE>5""",

    "Global average obesity percentage per year":"""
        SELECT Year,AVG(Mean_Estimate) AS Global_Obesity_Percentage
        FROM nutrition_project.obesity
        GROUP BY Year
        ORDER BY Year;""",

    "Avg. malnutrition by age group":"""
        SELECT Age_Group,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
        GROUP BY Age_Group
        ORDER BY Age_Group;""",

    "Top 5 countries with highest malnutrition":"""
        SELECT Country,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
        GROUP BY Country
        ORDER BY Avg_Malnutrition DESC
        LIMIT 5;""",

    "Malnutrition trend in African region over the years":"""
        SELECT Year,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
        WHERE Region = 'Africa'
        GROUP BY Year
        ORDER BY Year;""",

    "Gender-based average malnutrition":"""
        SELECT Gender,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition 
        GROUP BY Gender
        ORDER BY Avg_Malnutrition DESC;""",

    "Malnutrition level-wise (average CI_Width by age group)":"""
        SELECT Age_Group,Malnutrition_Level,AVG(CI_Width) AS Avg_CI_Width
        FROM nutrition_project.malnutrition
        GROUP BY Age_Group, Malnutrition_Level
        ORDER BY Age_Group, Avg_CI_Width DESC;""",

    "Yearly malnutrition change in specific countries(India, Nigeria, Brazil)":"""
        SELECT Country,Year,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
        WHERE Country IN ('India', 'Nigeria', 'Brazil')
        GROUP BY Country, Year
        ORDER BY Country, Year;""",
    
    "Regions with lowest malnutrition averages":"""
        SELECT Region,AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
        GROUP BY Region
        ORDER BY Avg_Malnutrition ASC
        LIMIT 5;""",

    "Countries with increasing malnutrition":"""
        SELECT Country,MIN(Mean_Estimate) AS Earliest_Malnutrition,MAX(Mean_Estimate) AS Latest_Malnutrition,(MAX(Mean_Estimate) - MIN(Mean_Estimate)) AS Difference
        FROM nutrition_project.malnutrition
        GROUP BY Country
        HAVING (MAX(Mean_Estimate) - MIN(Mean_Estimate)) > 0
        ORDER BY Difference DESC;""",

    "Min/Max malnutrition levels year-wise comparison":"""
        SELECT Year,MIN(Mean_Estimate) AS Min_Malnutrition,MAX(Mean_Estimate) AS Max_Malnutrition
        FROM nutrition_project.malnutrition
        GROUP BY Year
        ORDER BY Year;""",

    "High CI_Width flags for monitoring(CI_width > 5)":"""
        SELECT Country,Year,Age_Group,Gender,Mean_Estimate,CI_Width,Malnutrition_Level
        FROM nutrition_project.malnutrition
        WHERE CI_Width > 5
        ORDER BY CI_Width DESC;""",

    "Obesity vs malnutrition comparison by country":"""
        SELECT o.Country,o.Avg_Obesity,m.Avg_Malnutrition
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
        ORDER BY o.Country;""",

    "Gender-based disparity in both obesity and malnutrition":"""
        SELECT o.Gender AS Gender,o.Avg_Obesity,m.Avg_Malnutrition
        FROM
        (SELECT Gender, AVG(Mean_Estimate) AS Avg_Obesity
         FROM nutrition_project.obesity
         GROUP BY Gender) o
        JOIN
        (SELECT Gender, AVG(Mean_Estimate) AS Avg_Malnutrition
        FROM nutrition_project.malnutrition
         GROUP BY Gender) m
        ON o.Gender = m.Gender;""",

    "Region-wise avg estimates side-by-side(Africa and America)":"""
        SELECT o.Region,o.Avg_Obesity,m.Avg_Malnutrition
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
        ON o.Region = m.Region;""",

    "Countries with obesity up & malnutrition down":"""
        WITH Obesity_Change AS (
        SELECT Country,MIN(Mean_Estimate) AS Obesity_Earliest,MAX(Mean_Estimate) AS Obesity_Latest
        FROM nutrition_project.obesity
        GROUP BY Country
        ),
        Malnutrition_Change AS (
        SELECT Country,MIN(Mean_Estimate) AS Malnutrition_Earliest,MAX(Mean_Estimate) AS Malnutrition_Latest
        FROM nutrition_project.malnutrition
        GROUP BY Country
        )
        SELECT o.Country,o.Obesity_Earliest,o.Obesity_Latest,m.Malnutrition_Earliest,m.Malnutrition_Latest
        FROM Obesity_Change o
        JOIN Malnutrition_Change m
        ON o.Country = m.Country
        WHERE (o.Obesity_Latest - o.Obesity_Earliest) > 0 AND (m.Malnutrition_Latest - m.Malnutrition_Earliest) < 0  
        ORDER BY (o.Obesity_Latest - o.Obesity_Earliest) DESC;""",

    "Age-wise trend analysis":"""
        SELECT o.Age_Group,o.Year,o.Avg_Obesity,m.Avg_Malnutrition
        FROM
        (SELECT Age_Group, Year, AVG(Mean_Estimate) AS Avg_Obesity
         FROM nutrition_project.obesity
         GROUP BY Age_Group, Year) AS o
        JOIN
        (SELECT Age_Group, Year, AVG(Mean_Estimate) AS Avg_Malnutrition
         FROM nutrition_project.malnutrition
         GROUP BY Age_Group, Year) AS m
        ON o.Age_Group = m.Age_Group AND o.Year = m.Year
        ORDER BY o.Age_Group, o.Year;"""
}
# --------------------------------------
# LOAD DATA ONCE
# --------------------------------------
conn = get_connection()

df_obesity = pd.read_sql(
    """SELECT Region, Gender, Year,LowerBound,UpperBound, Mean_Estimate, Country, age_group,
              CI_Width, obesity_Level
       FROM obesity;""",
    conn
)

df_malnutrition = pd.read_sql(
    """SELECT Region, Gender, Year,LowerBound,UpperBound, Mean_Estimate, Country, age_group,
              CI_Width, malnutrition_Level
       FROM malnutrition;""",
    conn
)

# --------------------------------------
# MULTI-SCREEN NAVIGATION
# --------------------------------------
screen = st.selectbox(
    "Select Screen",
    ["Home", "Query Console", "Obesity Console", "Malnutrition Console"]
)

# --------------------------------------
# HOME SCREEN
# --------------------------------------
if screen == "Home":
    st.markdown("""
    <div style="text-align: center;">
        <h1>Nutrition Project</h1>
        <h3>Welcome!</h3>
        <p>Use the dropdown above to navigate</p>
        <p>📌 Query Console</p>
        <p>📊 Obesity Dashboard</p>
        <p>📉 Malnutrition Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------
# QUERY CONSOLE
# --------------------------------------
elif screen == "Query Console":

    st.title("💻 SQL Query Console")

    query_name = st.selectbox("Select a Query", list(queries.keys()))
    st.code(queries[query_name], language="sql")

    df_query = pd.read_sql(queries[query_name], conn)
    st.dataframe(df_query)

# --------------------------------------
# VISUALISATION 1 CONSOLE (OBESITY)
# --------------------------------------
elif screen == "Obesity Console":

    st.title("📊 Global Obesity Dashboard")

    # -------- DATA PREP --------
    obesity_year = (
        df_obesity
        .groupby("Year")["Mean_Estimate"]
        .mean()
        .reset_index()
    )

    top_obesity = (
        df_obesity
        .groupby("Country")["Mean_Estimate"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
    )

    bottom_obesity = (
        df_obesity
        .groupby("Country")["Mean_Estimate"]
        .mean()
        .sort_values()
        .head(10)
    )

    region_obesity = (
        df_obesity
        .groupby("Region")["Mean_Estimate"]
        .mean()
        .sort_values(ascending=False)
    )

    obesity_heatmap = (
        df_obesity
        .pivot_table(
            values="Mean_Estimate",
            index="Region",
            columns="Year",
            aggfunc="mean"
        )
    )

    # -------- ROW 1: Global Trend --------
    fig1, ax1 = plt.subplots(figsize=(12, 3))
    sns.lineplot(data=obesity_year, x="Year", y="Mean_Estimate", marker="o", color="#ff9999", ax=ax1)
    ax1.set_title("Global Obesity Trend Over Time", color="#1f3a3d")
    st.pyplot(fig1)

    # -------- ROW 2: Top & Bottom Countries --------
    col1, col2 = st.columns(2)
    with col1:
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        top_obesity.plot(kind="bar", color="#ffb3b3", ax=ax2)
        ax2.set_title("Top 10 Countries (High Obesity)", color="#1f3a3d")
        ax2.tick_params(axis="x", rotation=45)
        st.pyplot(fig2)
    with col2:
        fig3, ax3 = plt.subplots(figsize=(6, 3))
        bottom_obesity.plot(kind="bar", color="#cce6ff", ax=ax3)
        ax3.set_title("Bottom 10 Countries (Low Obesity)", color="#1f3a3d")
        ax3.tick_params(axis="x", rotation=45)
        st.pyplot(fig3)

    # -------- ROW 3: Region Bar & Heatmap --------
    col3, col4 = st.columns(2)
    with col3:
        fig4, ax4 = plt.subplots(figsize=(6, 3))
        sns.barplot(x=region_obesity.values, y=region_obesity.index, palette="pastel", ax=ax4)
        ax4.set_title("Average Obesity by Region", color="#1f3a3d")
        st.pyplot(fig4)
    with col4:
        fig5, ax5 = plt.subplots(figsize=(6, 3))
        sns.heatmap(obesity_heatmap, cmap="Blues", linewidths=0.3, ax=ax5)
        ax5.set_title("Obesity Heatmap (Region vs Year)", color="#1f3a3d")
        st.pyplot(fig5)

    # -------- ROW 4: Correlation & Age Group Violin Side by Side --------
    col5, col6 = st.columns(2)
    with col5:
        fig6, ax6 = plt.subplots(figsize=(6, 4))
        cols_for_corr = [c for c in ['Mean_Estimate','LowerBound','UpperBound','CI_Width'] if c in df_obesity.columns]
        corr = df_obesity[cols_for_corr].corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax6)
        ax6.set_title('Correlation Matrix of Obesity Indicators', color="#1f3a3d")
        st.pyplot(fig6)
    with col6:
        fig7, ax7 = plt.subplots(figsize=(6, 4))
        sns.violinplot(data=df_obesity, x='age_group', y='Mean_Estimate', palette='pastel', ax=ax7)
        ax7.set_title('Obesity Distribution by Age Group', color="#1f3a3d")
        st.pyplot(fig7)

# --------------------------------------
# VISUALISATION 2 CONSOLE (MALNUTRITION)
# --------------------------------------
elif screen == "Malnutrition Console":

    st.title("📉 Global Malnutrition Dashboard")

    # -------- DATA PREP --------
    malnutrition_year = (
        df_malnutrition
        .groupby("Year")["Mean_Estimate"]
        .mean()
        .reset_index()
    )

    malnutrition_region = (
        df_malnutrition
        .groupby("Region")["Mean_Estimate"]
        .mean()
        .sort_values(ascending=False)
    )

    malnutrition_heatmap = (
        df_malnutrition
        .pivot_table(
            values="Mean_Estimate",
            index="Region",
            columns="Year",
            aggfunc="mean"
        )
    )

    # -------- ROW 1: Global Trend & Region Distribution --------
    col1, col2 = st.columns(2)
    with col1:
        fig1, ax1 = plt.subplots(figsize=(6, 3))
        sns.lineplot(data=malnutrition_year, x="Year", y="Mean_Estimate", marker="o", color="#ffd966", ax=ax1)  # soft yellow
        ax1.set_title("Global Malnutrition Trend", color="#f0f0f0")  # off-white title
        ax1.tick_params(colors="#f0f0f0")  # tick labels color
        st.pyplot(fig1)

    with col2:
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        malnutrition_region.plot(kind="bar", color="#66c2ff", ax=ax2)  # light blue bars
        ax2.set_title("Malnutrition by Region", color="#f0f0f0")
        ax2.tick_params(axis="x", rotation=45, colors="#f0f0f0")
        ax2.tick_params(axis="y", colors="#f0f0f0")
        st.pyplot(fig2)

    # -------- ROW 2: Heatmap & Scatter --------
    col3, col4 = st.columns(2)
    with col3:
        fig3, ax3 = plt.subplots(figsize=(6, 4))
        sns.heatmap(malnutrition_heatmap, cmap="YlGnBu", linewidths=0.5, ax=ax3)  # yellow-green-blue gradient
        ax3.set_title("Malnutrition Heatmap (Region vs Year)", color="#f0f0f0")
        ax3.tick_params(colors="#f0f0f0")
        st.pyplot(fig3)

    with col4:
        fig4, ax4 = plt.subplots(figsize=(6, 4))
        sns.scatterplot(
            data=df_malnutrition, 
            x="Mean_Estimate", 
            y="CI_Width", 
            hue="Region", 
            palette="pastel",  # pastel colors that contrast dark green
            ax=ax4
        )
        ax4.set_title("Malnutrition vs Uncertainty (CI Width)", color="#f0f0f0")
        ax4.tick_params(colors="#f0f0f0")
        ax4.legend(bbox_to_anchor=(1.05, 1), loc='upper left', facecolor="#2e4d2e", edgecolor="#f0f0f0", labelcolor="#f0f0f0")
        st.pyplot(fig4)


    # -------- ROW 3: Countplot & Stripplot --------
    col5, col6 = st.columns(2)
    with col5:
        fig5, ax5 = plt.subplots(figsize=(6, 3))
        sns.countplot(data=df_malnutrition, x="Region", hue="Gender", palette="pastel", ax=ax5)
        ax5.set_title("Count of Observations by Region & Gender", color="#1f3a3d")
        ax5.tick_params(axis="x", rotation=45)
        st.pyplot(fig5)
    with col6:
        fig6, ax6 = plt.subplots(figsize=(6, 3))
        sns.stripplot(data=df_malnutrition, x='age_group', y='Mean_Estimate', jitter=True, palette='pastel', ax=ax6)
        ax6.set_title('Malnutrition Estimates by Age Group', color="#1f3a3d")
        st.pyplot(fig6)

    # -------- ROW 4: Boxplot by Gender (full width) --------
    fig7, ax7 = plt.subplots(figsize=(12, 3))
    sns.boxplot(data=df_malnutrition, x='Gender', y='Mean_Estimate', palette='pastel', ax=ax7)
    ax7.set_title('Malnutrition Distribution by Gender', color="#1f3a3d")
    st.pyplot(fig7)
