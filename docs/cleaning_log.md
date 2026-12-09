# Cleaning log

| Step | Column | Rule | Rows affected |
|---|---|---|---:|
| text | Currency | split into currency_code and currency_name (a tab character was mixed with spaces) | 8,766 |
| text | Currency | 'none' (currency without an ISO code) set to missing in currency_code | 3 |
| non-answer | Age | 'Prefer not to say' set to missing | 378 |
| non-answer | Employment | 'I prefer not to say' set to missing | 518 |
| outlier | WorkExp | values above 60 set to missing | 54 |
| outlier | YearsCode | values above 60 set to missing | 71 |
| outlier | ToolCountWork | values above 100 set to missing | 95 |
| flag | WorkExp / YearsCode | flag exp_inconsistent = work experience greater than total years coding (rows kept) | 3,548 |
| salary | ConvertedCompYearly | values below 1,000 USD/year set to missing in salary_usd | 724 |
| salary | ConvertedCompYearly | values above 1,000,000 USD/year set to missing in salary_usd | 46 |
| recode | AISent | 'Unsure' left missing, other answers mapped to 1-5 | 759 |
| recode | AIAcc | answers mapped to 1-5 | 33,297 |
| recode | AIComplex | mapped to 1-5; 'I don't use AI for complex tasks / I don't know' left missing | 5,582 |
| recode | AIAgentChange | ai_changed_work = 1 for 'Yes, somewhat' or 'Yes, to a great extent', else 0 | 31,678 |
| reshape | LanguageHaveWorkedWith | split on ';' into a long table (194,584 languages rows) | 31,671 |
| reshape | DatabaseHaveWorkedWith | split on ';' into a long table (90,090 databases rows) | 25,550 |
| reshape | LearnCode | split on ';' into a long table (145,075 learning methods rows) | 33,556 |
| reshape | LanguageWantToWorkWith | split on ';' into a long table (139,779 wanted languages rows) | 27,079 |
| reshape | PlatformHaveWorkedWith | split on ';' into a long table (173,140 platforms rows) | 24,258 |
| reshape | WebframeHaveWorkedWith | split on ';' into a long table (86,984 web frameworks rows) | 22,992 |
| reshape | AIFrustration | split on ';' into a long table (58,857 AI frustrations rows) | 31,522 |
| reshape | AIHuman | split on ';' into a long table (129,250 situations asking a person rows) | 29,194 |

Rows in: 49,191. Rows out: 49,191. No respondent was deleted; invalid values were set to missing or flagged.

`CompTotal` is not carried into the clean file (mixed currencies and impossible values); `salary_usd` is used instead.