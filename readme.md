-->Now i have downloaded the dataset from the kaggle, in six files to turn the six files data into one way, So i used the concat
-->To understand the dataset i have done the .info(),.describe(),.isnull().sum()
-->The most features i want are the latitude,longitude,mag,time,depth
-->To understand the types of datatypes, i have sued and found it that the earthquakes few are from diff.types(nuclear test,landslide) so i removed them 
-->changed the dtype of time from object to int



--># Earthquake Forecaster
Estimates the chance of an M5+ earthquake per 5° cell, using USGS data (2000–2026).

## Results on unseen data (2022–2026)
| Model | PR-AUC | Brier |
|---|---|---|
| Historical rate (baseline) | 0.538 | 0.0609 |
| XGBoost | 0.543 | 0.0605 |

The gain over the baseline is small.

**A study project, not a warning system.**

