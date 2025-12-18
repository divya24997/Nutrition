import seaborn as sns
import matplotlib.pyplot as plt

#-----1.Global Obesity Trend Over Time-----#
obesity_year = (
    df_obesity
    .groupby("Year")["Mean_Estimate"]
    .mean()
    .reset_index()
)

sns.lineplot(data=obesity_year, x="Year", y="Mean_Estimate", marker="o")
plt.title("Global Obesity Trend Over Time")
plt.ylabel("Mean Estimate")
plt.show()

#-----2.Global Malnutrition Trend Over Time-----#

malnutrition_year = (
    df_malnutrition
    .groupby("Year")["Mean_Estimate"]
    .mean()
    .reset_index()
)

sns.lineplot(data=malnutrition_year, x="Year", y="Mean_Estimate", marker="o", color="green")
plt.title("Global Malnutrition Trend Over Time")
plt.ylabel("Mean Estimate")
plt.show()

#-----3.Global Obesity and Malnutrition Trend Over Time-----#

plt.plot(obesity_year["Year"], obesity_year["Mean_Estimate"], label="Obesity")
plt.plot(malnutrition_year["Year"], malnutrition_year["Mean_Estimate"], label="Malnutrition")

plt.title("Obesity vs Malnutrition Trends Over Time")
plt.xlabel("Year")
plt.ylabel("Mean Estimate")
plt.legend()
plt.show()

#-----4.Top 10 Countries by Average Obesity-----#

top_obesity = (
    df_obesity
    .groupby("Country")["Mean_Estimate"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

top_obesity.plot(kind="bar", color="tomato")
plt.title("Top 10 Countries by Average Obesity")
plt.ylabel("Mean Estimate")
plt.xlabel("Country")
plt.xticks(rotation=45)
plt.show()

#-----5.Bottom 10 Countries by Average Obesity-----#

bottom_obesity = (
    df_obesity
    .groupby("Country")["Mean_Estimate"]
    .mean()
    .sort_values()
    .head(10)
)

bottom_obesity.plot(kind="bar", color="skyblue")
plt.title("Bottom 10 Countries by Average Obesity")
plt.ylabel("Mean Estimate")
plt.xlabel("Country")
plt.xticks(rotation=45)
plt.show()

#-----6.Average Obesity by Region-----#
region_obesity = (
    df_obesity
    .groupby("Region")["Mean_Estimate"]
    .mean()
    .sort_values(ascending=False)
)

sns.barplot(x=region_obesity.values, y=region_obesity.index, palette="Reds_r")
plt.title("Average Obesity by Region")
plt.xlabel("Mean Estimate")
plt.ylabel("Region")
plt.show()

#-----7.Obesity Distribution by Region-----#

sns.boxplot(
    data=df_obesity,
    x="Region",
    y="Mean_Estimate",
    hue="Region",
    palette="Reds"
)

plt.title("Obesity Distribution by Region")
plt.xlabel("Region")
plt.ylabel("Mean Estimate")
plt.xticks(rotation=45)
plt.show()

#-----8.Malnutrition Distribution by Region-----#

sns.boxplot(
    data=df_malnutrition,
    x="Region",
    y="Mean_Estimate",
    hue="Region",
    palette="Greens"
)

plt.title("Malnutrition Distribution by Region")
plt.xlabel("Region")
plt.ylabel("Mean Estimate")
plt.xticks(rotation=45)
plt.show()

#-----9.Obesity Mean Estimate by Region and Year-----#

obesity_heatmap = (
    df_obesity
    .pivot_table(
        values="Mean_Estimate",
        index="Region",
        columns="Year",
        aggfunc="mean"
    )
)

sns.heatmap(
    obesity_heatmap,
    cmap="Reds",
    linewidths=0.5
)

plt.title("Obesity Mean Estimate by Region and Year")
plt.xlabel("Year")
plt.ylabel("Region")
plt.show()


#-----10.Malnutrition Mean Estimate by Region and Year-----#

malnutrition_heatmap = (
    df_malnutrition
    .pivot_table(
        values="Mean_Estimate",
        index="Region",
        columns="Year",
        aggfunc="mean"
    )
)

sns.heatmap(
    malnutrition_heatmap,
    cmap="Greens",
    linewidths=0.5
)

plt.title("Malnutrition Mean Estimate by Region and Year")
plt.xlabel("Year")
plt.ylabel("Region")
plt.show()


#-----11.Malnutrition vs Uncertainty (CI Width)-----#

sns.scatterplot(
    data=df_obesity,
    x="Mean_Estimate",
    y="CI_Width",
    hue="Region"
)

plt.title("Malnutrition vs Uncertainty (CI Width)")
plt.xlabel("Mean Estimate")
plt.ylabel("CI Width")
plt.show()

#-----12.Count of Observations by Region & Gender-----#

sns.countplot(
    data=df_malnutrition,
    x="Region",
    hue="Gender"
)
plt.title("Count of Observations by Region & Gender")
plt.xticks(rotation=45)
plt.show()

#-----13.Correlation Matrix of Obesity Indicators-----#

corr = df_obesity[['Mean_Estimate','LowerBound','UpperBound','CI_Width']].corr()
sns.heatmap(corr, annot=True, cmap='coolwarm')
plt.title('Correlation Matrix of Obesity Indicators')
plt.show()

#-----14.Malnutrition Distribution by Gender-----#

sns.boxplot(data=df_malnutrition, x='Gender', y='Mean_Estimate', palette='Greens')
plt.title('Malnutrition Distribution by Gender')
plt.show()

#-----15.Obesity Distribution by Age Group-----#

sns.violinplot(data=df_obesity, x='age_group', y='Mean_Estimate', palette='Reds')
plt.title('Obesity Distribution by Age Group')
plt.show()

#-----16.Malnutrition Estimates by Age Group-----#


sns.stripplot(
    data=df_malnutrition,
    x='age_group',
    y='Mean_Estimate',
    jitter=True,
    color='darkgreen',
    alpha=0.6
)
plt.title('Malnutrition Estimates by Age Group')
plt.ylabel('Mean Malnutrition Estimate')
plt.xlabel('Age Group')
plt.show()

#-----17.Count of People Across Obesity Levels by Region-----#

sns.countplot(
    data=df_obesity,
    x='Region',
    hue='obesity_level',
    palette='Reds'
)
plt.title('Count of People Across Obesity Levels by Region')
plt.xlabel('Region')
plt.ylabel('Count')
plt.xticks(rotation=45)
plt.show()

