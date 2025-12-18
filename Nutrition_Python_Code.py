import requests
import pandas as pd

url_obs_ad = 'https://ghoapi.azureedge.net/api/NCD_BMI_30C'
url_obs_chd = 'https://ghoapi.azureedge.net/api/NCD_BMI_PLUS2C'
url_mal_ad = 'https://ghoapi.azureedge.net/api/NCD_BMI_18C'
url_mal_chd = 'https://ghoapi.azureedge.net/api/NCD_BMI_MINUS2C'

response = requests.get(url_obs_ad)
obs_data = response.json()
df_obs_ad = pd.DataFrame(obs_data['value'])
df_obs_ad['age_group'] = 'Adult'

response = requests.get(url_obs_chd)
obs_data = response.json()
df_obs_chd = pd.DataFrame(obs_data['value'])
df_obs_chd['age_group'] = 'Child/Adolescent'

df_obesity = (pd.concat([df_obs_ad, df_obs_chd], ignore_index=True).query("TimeDim >= 2012 and TimeDim <= 2022"))

response = requests.get(url_mal_ad)
mal_data = response.json()
df_mal_ad = pd.DataFrame(mal_data['value'])
df_mal_ad['age_group'] = 'Adult'

response = requests.get(url_mal_chd)
mal_data = response.json()
df_mal_chd = pd.DataFrame(mal_data['value'])
df_mal_chd['age_group'] = 'Child/Adolescent'

df_malnutrition = (pd.concat([df_mal_ad, df_mal_chd], ignore_index=True).query("TimeDim >= 2012 and TimeDim <= 2022"))


cols = ['ParentLocation', 'Dim1', 'TimeDim', 'Low', 'High', 'NumericValue', 'SpatialDim', 'age_group']

df_obesity = df_obesity[cols]
df_malnutrition = df_malnutrition[cols]
df_malnutrition.head()

df_obesity.rename(columns={'TimeDim': 'Year','Dim1': 'Gender','NumericValue': 'Mean_Estimate','Low': 'LowerBound','High': 'UpperBound','ParentLocation': 'Region','SpatialDim': 'Country'}, inplace=True)
df_malnutrition.rename(columns={'TimeDim': 'Year','Dim1': 'Gender','NumericValue': 'Mean_Estimate','Low': 'LowerBound','High': 'UpperBound','ParentLocation': 'Region','SpatialDim': 'Country'}, inplace=True)


df_obesity['Gender'] = df_obesity['Gender'].str.upper().replace({
    'SEX_MLE': 'Male',
    'SEX_FMLE': 'Female',
    'SEX_BTSX': 'Both'
})

df_malnutrition['Gender'] = df_malnutrition['Gender'].str.upper().replace({
    'SEX_MLE': 'Male',
    'SEX_FMLE': 'Female',
    'SEX_BTSX': 'Both'
})
import pycountry

special_cases = {
    'GLOBAL': 'Global',
    'WB_LMI': 'Low & Middle Income',
    'WB_HI': 'High Income',
    'WB_LI': 'Low Income',
    'EMR': 'Eastern Mediterranean Region',
    'EUR': 'Europe',
    'AFR': 'Africa',
    'SEAR': 'South-East Asia Region',
    'WPR': 'Western Pacific Region',
    'AMR': 'Americas Region',
    'WB_UMI': 'Upper Middle Income'
}

def get_country_name(Country):
    
    if not Country:
        return 'Unknown'
    
    Country = Country.upper()
    
    # Check special cases
    if Country in special_cases:
        return special_cases[Country]
    
    # Try pycountry for alpha-3 code
    try:
        country = pycountry.countries.get(alpha_3=Country)
        if country:
            return country.name
    except:
        pass
    
    # Fallback
    return 'Unknown'


# Assuming your DataFrame is called final_df
df_obesity['Country'] = df_obesity['Country'].apply(get_country_name)
df_malnutrition['Country'] = df_malnutrition['Country'].apply(get_country_name)



df_obesity['obesity_level'] = df_obesity['Mean_Estimate'].apply(lambda x: 'High' if x >= 30 else ('Moderate' if x >= 25 else 'Low'))
df_obesity.head()

df_malnutrition['malnutrition_level'] = df_malnutrition['Mean_Estimate'].apply(lambda x: 'High' if x >= 20 else ('Moderate' if x >= 10 else 'Low'))
df_malnutrition.head()

from sqlalchemy import create_engine

engine = create_engine('mysql+pymysql://root:Temp4now@localhost:3306/nutrition_project')

df_obesity.to_sql(
    name='obesity',        # target table name
    con=engine,           # SQLAlchemy engine
    if_exists='append',   # 'append' adds rows to existing table
    index=False,          # don’t write DataFrame index as a column
    chunksize=5000         # optional: insert in chunks for large datasets
)

df_malnutrition.to_sql(
    name='malnutrition',        # target table name
    con=engine,           # SQLAlchemy engine
    if_exists='append',   # 'append' adds rows to existing table
    index=False,          # don’t write DataFrame index as a column
    chunksize=5000         # optional: insert in chunks for large datasets
)

