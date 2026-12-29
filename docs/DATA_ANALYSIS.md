# Data analysis

Rebuild with python scripts/analyze_data.py --write. See DATA_ANALYSIS.md#data-dictionary for per-field audits.

One outlet has one reported town and type per master row. Many outlets may share each. Each BDM has one distinct territory. No outlet territory key exists. Candidate links require review. See DATABASE_DESIGN.md for keys.

## Relationships and review flags

Billing → outlet many to one. Matched 2142/2142, orphan rows 0, distinct parents 492, unused parents 328.

Visit → outlet many to one. Matched 5904/5904, orphan rows 0, distinct parents 819, unused parents 1.

Visit → BDM many to one. Matched 5904/5904, orphan rows 0, distinct parents 12, unused parents 0.

Outlet Code unexpected master/event pattern 0.

BDM Code unexpected master/event pattern 0.

Visit ID unexpected master/event pattern 0.

820 master rows, nonblank phones outside 10 digits or 91 + 10 after removing punctuation 32.

12 master rows, nonblank phones outside 10 digits or 91 + 10 after removing punctuation 1.

Onboarding 2019-06-03 to 2025-06-09, joining 2021-01-23 to 2025-04-21. Visits before onboarding 0, before joining 0. Billing before onboarding month 0.

### Town raw counts

~~~

Town
KARUR              45
VELLORE            41
Vellore            39
Karur              36
trichy             27
TIRUNELVELI        27
Erode              26
COIMBATORE         25
Salem              25
dindigul           24
Dindigul           24
ERODE              23
salem              23
Thanjavur          22
Tiruppur           22
erode              21
Trichy             20
Tirunelveli        20
SALEM              19
chennai            19
Nellai             19
madurai            19
Madurai            19
coimbatore         18
Tiruchirappalli    16
Mdu                16
DINDIGUL           16
CHENNAI            16
Tanjore            16
CBE                16
Madras             14
Cbe                14
TIRUPUR            13
MADURAI            13
THANJAVUR          13
Coimbatore         12
Chennai            12
Tirupur            11
TRICHY             10
tirupur             9

~~~

### Status raw counts

~~~

Status
Active      259
Dormant      86
ACTIVE       85
dormant      84
Hold         79
active       77
<NA>         77
Inactive     73

~~~

### Credit Days raw counts

~~~

Credit Days
30         208
45         109
<NA>       108
30 days    105
COD        103
0           99
15          88

~~~

### Purpose raw counts

~~~

Purpose
Routine visit     845
New onboarding    590
followup          584
Collection        574
Follow up         568
Order             568
Complaint         561
routine           553
<NA>              534
Stock check       527

~~~

Town aliases proposed after title casing {'Cbe': 'Coimbatore', 'Madras': 'Chennai', 'Mdu': 'Madurai', 'Nellai': 'Tirunelveli', 'Tanjore': 'Thanjavur', 'Tiruchirappalli': 'Trichy', 'Tiruppur': 'Tirupur'}. Validate with business. Normalize case on status and merge followup/Follow up and routine/Routine visit only in reporting. Neither names nor phone numbers are identifiers.

### town distribution

~~~

             outlets  visits  billing rows  billed outlets
town                                                      
Chennai           61     484           167              37
Coimbatore        85     498           209              49
Dindigul          64     407           142              34
Erode             70     520           174              42
Karur             81     474           231              52
Madurai           67     552           156              38
Salem             67     505           211              40
Thanjavur         51     472           121              33
Tirunelveli       66     500           134              35
Tirupur           55     509           177              39
Trichy            73     489           182              40
Vellore           80     494           238              53

~~~

### town recorded value

~~~

Month        2026-02-01  2026-03-01  2026-04-01  2026-05-01  2026-06-01  2026-07-01
town                                                                               
Chennai        26732000    32517000    26567000    22491000    23463000    26520000
Coimbatore     31693000    30661000    39334000    29020000    34213000    29807000
Dindigul       18118000    24534000    25017000    20301000    14516000    16975000
Erode          31655000    28290000    38919000    23656000    31931000    31952000
Karur          42010000    30744000    37557000    37709000    36490000    42903000
Madurai        23325000    21188000    24380000    24104000    21706000    24962000
Salem          39757000    44077000    42925000    42519000    36519000    40618000
Thanjavur      10542000    14040000    10062000    12591000     8556000    13370000
Tirunelveli    22875000    18618000    15935000    16511000    15913000    13844000
Tirupur        39453000    32078000    26071000    27187000    29564000    25292000
Trichy         17954000    23798000    24143000    14887000    22454000    23867000
Vellore        48570000    34453000    47667000    38880000    36186000    42633000

~~~

### Type distribution

~~~

                   outlets  visits  billing rows  billed outlets
Type                                                            
General Trade          444    3238          1216             273
Mobile Specialist      222    1477           578             133
Multi-Yard              43     347            81              19
Premium Reseller       111     842           267              67

~~~

### Type recorded value

~~~

Month              2026-02-01  2026-03-01  2026-04-01  2026-05-01  2026-06-01  2026-07-01
Type                                                                                     
General Trade       199475000   191377000   196351000   189779000   165369000   195197000
Mobile Specialist    83732000    81215000    95795000    70568000    86775000    74126000
Multi-Yard           18273000    15776000    14367000    11921000    17335000    18257000
Premium Reseller     51204000    46630000    52064000    37588000    42032000    45163000

~~~

### Visit counts by BDM and inferred town

~~~

BDM Code     BDM001  BDM002  BDM003  BDM004  BDM005  BDM006  BDM007  BDM008  BDM009  BDM010  BDM011  BDM012
town                                                                                                       
Chennai         455       0       1       1       0       0       0       0       1       0      13      13
Coimbatore        0       0      13       0       0       0      13     458       1       0       0      13
Dindigul         13       0       0       1       0       0     380       0      13       0       0       0
Erode             0       1       0       0       1       1      26       0       0       0     490       1
Karur             0       0     473       0       0       1       0       0       0       0       0       0
Madurai          13     496       0       0       0       0       2      13       1      13      13       1
Salem             0       1       0       0       0       0       0       0       0       0       0     504
Thanjavur         0       0       0       0       1     456       1       0       0      13       1       0
Tirunelveli       0       0       0       2       0       0       0       0      13     484       0       1
Tirupur           0       0       0     495       0       1       0       0       0       0      13       0
Trichy            0       0       1       0       0       0       0      13     462       0      13       0
Vellore           0      13       1       1     465       1      13       0       0       0       0       0

~~~

### BDM territory and activity

~~~

            Territory  visits  outlets  town_candidates
BDM Code                                               
BDM001        Chennai     481       63               61
BDM002        Madurai     511       70               67
BDM003          Karur     489       85               81
BDM004        Tirupur     500       60               55
BDM005        Vellore     467       82               80
BDM006      Thanjavur     460       55               51
BDM007       Dindigul     435       71               64
BDM008     Coimbatore     484       86               85
BDM009         Trichy     491       78               73
BDM010    Tirunelveli     510       68               66
BDM011          Erode     543       75               70
BDM012          Salem     533       72               67

~~~

### Assignments by candidate territory

~~~

assignment  Ambiguous  Inferred
candidate                      
BDM001              5        56
BDM002              8        59
BDM003              1        80
BDM004              2        53
BDM005              5        75
BDM006              4        47
BDM007              3        61
BDM008              4        81
BDM009              3        70
BDM010              4        62
BDM011              6        64
BDM012              1        66

~~~

### Assignments by distinct historical visitors

~~~

visitors    0    1   2
assignment            
Ambiguous   0    0  46
Inferred    1  773   0

~~~

No explicit ownership. 5618 visits agree with town candidate, 286 disagree. Name differences where both labels present after trim, outlet 0, BDM 0.

Visits 2026-05-01 to 2026-07-31. 231 outlet-days have multiple IDs (466 events), 0 extra same staff/time keys. Retain separate IDs as possible repeat visits pending review. 811 outlets revisited, 82 last seen over 30 days ago. Average per visited outlet 7.21.

### Visits and days since last event at 2026-07-31

~~~

           visits        days
count  820.000000  819.000000
mean     7.200000   13.710623
std      3.361275   13.154639
min      0.000000    0.000000
25%      5.000000    4.000000
50%      7.000000   10.000000
75%      9.000000   20.000000
max     23.000000   87.000000

~~~

### Minutes including missing

~~~

Duration (mins)
<NA>    811
20      772
30      714
25      581
15      574
10      521
12      496
8       490
5       478
45      467

~~~

Review durations under 10 or over 120 minutes and nonpositive entries. No visit GPS fields. All event distances unavailable, inside/outside counts and distribution unknown. Short or incomplete records are review signals only.

## Counter proximity
712 valid, 108 incomplete, 0 invalid. Haversine metres, unique unordered pairs.

All (712 sites) cumulative pairs {0: 20, 25: 20, 50: 21, 75: 21, 100: 27}. Closest [(0.0, 'OA0007', 'OA0806'), (0.0, 'OA0069', 'OA0805'), (0.0, 'OA0099', 'OA0818')].

Madurai (55 sites) cumulative pairs {0: 2, 25: 2, 50: 2, 75: 2, 100: 2}. Closest [(0.0, 'OA0099', 'OA0818'), (0.0, 'OA0169', 'OA0812'), (191.3434703616532, 'OA0675', 'OA0765')].

Nearby pins can share an accuracy circle. Coordinates describe registration, not which counter was visited. Exact matches may also reflect reused coordinates.

## Monthly billing

### Average uses only positive rows

~~~

            rows  distinct  positive  zero      total     peak         avg
Month                                                                     
2026-02-01   466       466       457     9  352684000  8643000   771737.42
2026-03-01   421       421       413     8  334998000  7224000   811133.17
2026-04-01   362       362       356     6  358577000  6204000  1007238.76
2026-05-01   322       322       314     8  309856000  6321000   986802.55
2026-06-01   286       286       282     4  311511000  6063000  1104648.94
2026-07-01   285       285       279     6  332743000  8256000  1192627.24

~~~

Negative values 0, negative units 0, inconsistent zeros 0. Above empirical 99th percentile 5547000.00 count 19. No transaction ID, returns flag, currency, profit or collections ledger. Unique outlet-month suggests aggregates. Similar June and July row counts do not establish closure.

2778 missing cells. All months positive 223, intermittent (some but fewer than all positive) 269, no rows 328, only zero rows 0, previous positive then latest absent 207. Prior observed mean P90 among positive means 2108080.0000.

### Latest calendar comparison

~~~

comparison
Both absent       528
Decline           136
Growth            133
Current absent      7
Flat                6
Prior absent        6
Zero baseline       4

~~~

At or above P90 and declining 25.

### Recorded gap and priority

~~~

band            Low  Medium  Review
comparison                         
Both absent       0       0     528
Current absent    0       0       7
Decline          97      39       0
Flat              5       1       0
Growth          128       5       0
Prior absent      0       0       6
Zero baseline     4       0       0

~~~

### Prototype counts

~~~

assignment  Ambiguous  Inferred
band                           
Low                 3       231
Medium              4        41
Review             39       502

~~~

### Reproducible examples

~~~

                   town               Type candidate assignment  visits       last  days  visitors      comparison  2026-02  2026-03  2026-04  2026-05  2026-06  2026-07    drop     age   scale  zero  points    band  prior_mean
Outlet Code                                                                                                                                                                                                                       
OA0207            Salem  Mobile Specialist    BDM012   Inferred       4 2026-07-22   9.0         1         Decline   476000   930000   680000  1768000  1975000   620000  0.6861  0.3000  0.5530   0.0   44.07     Low   1165800.0
OA0595           Trichy  Mobile Specialist    BDM009   Inferred       2 2026-06-05  56.0         1         Decline  1419000  1935000  4257000   748000  2212000   806000  0.6356  1.0000  1.0000   0.0   72.25  Medium   2114200.0
OA0057            Karur      General Trade    BDM003   Inferred       2 2026-05-05  87.0         1     Both absent   434000     <NA>     <NA>     <NA>     <NA>     <NA>     NaN  1.0000  0.2059   NaN     NaN  Review    434000.0
OA0175           Trichy  Mobile Specialist    BDM009   Inferred       4 2026-07-11  20.0         1  Current absent  1106000  1422000  1020000  1504000   790000     <NA>     NaN  0.6667  0.5542   NaN     NaN  Review   1168400.0
OA0030       Coimbatore   Premium Reseller    BDM008   Inferred       6 2026-07-01  30.0         1            Flat  1222000  4257000  5934000  2294000  4902000  4902000  0.0000  1.0000  1.0000   0.0   50.00  Medium   3721800.0
OA0708            Karur      General Trade    BDM003   Inferred       1 2026-06-12  49.0         1          Growth  4278000  1798000  2632000  3002000  4515000  5547000  0.0000  1.0000  1.0000   0.0   50.00  Medium   3245000.0
OA0103         Dindigul      General Trade    BDM007   Inferred       5 2026-07-04  27.0         1    Prior absent   237000   158000   136000   136000     <NA>   136000     NaN  0.9000  0.0791   0.0     NaN  Review    166750.0
OA0570          Chennai      General Trade    BDM001   Inferred      11 2026-07-16  15.0         1   Zero baseline     <NA>   158000    79000    62000        0   258000     NaN  0.5000  0.0355   0.0   24.17     Low     74750.0
OA0101         Dindigul  Mobile Specialist    BDM007   Inferred       3 2026-07-22   9.0         1         Decline  1185000  1598000  1027000   846000  1292000        0     NaN  0.3000  0.5643   1.0   54.29  Medium   1189600.0
OA0363          Tirupur  Mobile Specialist    BDM004   Inferred      12 2026-07-09  22.0         1         Decline  4386000  2162000   816000  2294000  4386000  1020000  0.7674  0.7333  1.0000   0.0   68.86  Medium   2808800.0

~~~

### Latest events for examples

~~~

     Outlet Code BDM Code Visit ID Visit Date Check In  Duration (mins)         Purpose
1622      OA0057   BDM003   V01623 2026-05-05    10:22               45         routine
5590      OA0595   BDM009   V05591 2026-06-05    11:35               20  New onboarding
1767      OA0708   BDM003   V01768 2026-06-12    14:09               10       Complaint
4239      OA0030   BDM008   V04240 2026-07-01    11:40               10     Stock check
3174      OA0103   BDM007   V03175 2026-07-04    10:09                5           Order
681       OA0363   BDM004   V00682 2026-07-09    12:10               30       Follow up
3145      OA0175   BDM009   V03146 2026-07-11    10:16                8           Order
1082      OA0570   BDM001   V01083 2026-07-16    14:41               30      Collection
2378      OA0101   BDM007   V02379 2026-07-22    10:07               30       Follow up
5115      OA0207   BDM012   V05116 2026-07-22    15:02               25        followup

~~~

Private per-outlet value series, assignment candidates, counts, last dates and scores go to data/derived/outlets.csv. See BUSINESS_RULES.md for assumptions. No source changes or imputations.

## Input SHA-256

- outlets.csv 8b7abdd127aa2d72d851f95ee62ee89002ca95595f08a44213a45e5ff1e7478f
- billing-monthly.csv 982156716c8f816d48f05332c5dcbdc9fd85c81bc311df280d9cf5e58e0f19ba
- visit-log.csv cdbf62ce5ab4a9178c97d4ea4f03930282db3cc6866bd3ee48da0a1692d2c2f4
- bdms.csv 1647e504bf58eba11f7dbb4af7a33f75702fedeb1a42c474b00a2a9e93e7339e

## Data Dictionary

Raw distinct excludes blanks. Read as text first. Null reflects observed blanks. Require keys, reject missing required fields and preserve raw values for review. Bad counts are conversion failures.
## outlets.csv (820 × 11)
Candidate key ['Outlet Code']. Extra exact rows 0, extra key rows 0.
|Column|Inferred|Target|Blank n (%)|Nullable|Distinct|Outer spaces|Bad|Meaning / checks|
|---|---|---|---|---|---|---|---|---|
|Outlet Code|string|TEXT|0 (0.00%)|no|820|0|0|Outlet identifier, OA + 4 digits observed |
|Outlet Name|string|TEXT|9 (1.10%)|yes|366|8|0|Nonunique label, nullable even on master. Preserve historical snapshot |
|Type|string|TEXT|0 (0.00%)|no|4|0|0|Channel, validate against observed set |
|Town|string|TEXT|0 (0.00%)|no|40|0|0|Locality, keep raw spelling |
|Owner Name|string|TEXT|0 (0.00%)|no|199|0|0|Private owner label |
|Phone|string|TEXT|57 (6.95%)|yes|720|0|0|Private text, flag placeholders and formats |
|Onboarded|datetime64[ns]|DATE|0 (0.00%)|no|745|0|0|Outlet onboarding day, review century %d/%m/%Y, %Y-%m-%d, %d-%b-%y|
|Credit Days|string|TEXT|108 (13.17%)|yes|6|0|0|Raw terms, parse day counts separately, keep COD distinct |
|Latitude|Float64|NUMERIC|108 (13.17%)|yes|692|0|0|Private degrees within ±90 |
|Longitude|Float64|NUMERIC|108 (13.17%)|yes|690|0|0|Private degrees within ±180 |
|Status|string|TEXT|77 (9.39%)|yes|7|0|0|Reported state, effective date unknown |
## billing-monthly.csv (2142 × 4)
Candidate key ['Outlet Code', 'Month']. Extra exact rows 0, extra key rows 0.
|Column|Inferred|Target|Blank n (%)|Nullable|Distinct|Outer spaces|Bad|Meaning / checks|
|---|---|---|---|---|---|---|---|---|
|Outlet Code|string|TEXT|0 (0.00%)|no|492|0|0|Outlet identifier, OA + 4 digits observed |
|Month|datetime64[ns]|DATE|0 (0.00%)|no|6|0|0|Billing period, store first day %Y-%m|
|Units|Int64|INTEGER|0 (0.00%)|no|70|0|0|Reported count, review negatives |
|Value|Int64|NUMERIC|0 (0.00%)|no|257|0|0|Exact billed amount, currency unspecified, review negatives |
## visit-log.csv (5904 × 10)
Candidate key ['Visit ID']. Extra exact rows 0, extra key rows 0.
|Column|Inferred|Target|Blank n (%)|Nullable|Distinct|Outer spaces|Bad|Meaning / checks|
|---|---|---|---|---|---|---|---|---|
|Visit ID|string|TEXT|0 (0.00%)|no|5904|0|0|Historical event, V + 5 digits |
|BDM Code|string|TEXT|0 (0.00%)|no|12|0|0|Staff identifier, BDM + 3 digits |
|BDM Name|string|TEXT|0 (0.00%)|no|12|0|0|Historical staff label, private |
|Outlet Code|string|TEXT|0 (0.00%)|no|819|0|0|Outlet identifier, OA + 4 digits observed |
|Outlet Name|string|TEXT|231 (3.91%)|yes|365|70|0|Nonunique label, nullable even on master. Preserve historical snapshot |
|Visit Date|datetime64[ns]|DATE|0 (0.00%)|no|183|0|0|Reported visit day %d/%m/%Y, %Y-%m-%d|
|Check In|datetime64[ns]|TIME|14 (0.24%)|yes|491|0|0|Local reported time, zone unspecified %H:%M|
|Duration (mins)|Int64|INTEGER|811 (13.74%)|yes|9|0|0|Reported minutes, review nonpositive |
|Purpose|string|TEXT|534 (9.04%)|yes|9|0|0|Reported reason, normalize variants |
|Remarks|string|TEXT|2262 (38.31%)|yes|8|0|0|Free text, potentially sensitive, no structured outcomes |
## bdms.csv (12 × 5)
Candidate key ['BDM Code']. Extra exact rows 0, extra key rows 0.
|Column|Inferred|Target|Blank n (%)|Nullable|Distinct|Outer spaces|Bad|Meaning / checks|
|---|---|---|---|---|---|---|---|---|
|BDM Code|string|TEXT|0 (0.00%)|no|12|0|0|Staff identifier, BDM + 3 digits |
|Name|string|TEXT|0 (0.00%)|no|12|0|0|Staff display label, private |
|Territory|string|TEXT|0 (0.00%)|no|12|0|0|BDM coverage label, no boundary |
|Phone|string|TEXT|1 (8.33%)|yes|11|0|0|Private text, flag placeholders and formats |
|Joined|datetime64[ns]|DATE|0 (0.00%)|no|12|0|0|BDM joining day %Y-%m-%d|
Use day-first slashes and English month abbreviations. Preserve identifiers including zeros. Retain phone text with restricted access. Review nonstandard labels before mapping. Reject conflicting keys into a private exception report, never silently merge by name.

## Phase 2 database mapping
Headers below follow source order. Only reporting_town is added for normalized territory matching.

### outlets.csv -> outlets
|Header|Column|
|---|---|
|Outlet Code|outlet_code|
|Outlet Name|outlet_name|
|Type|type|
|Town|town|
|Owner Name|owner_name|
|Phone|phone|
|Onboarded|onboarded|
|Credit Days|credit_days|
|Latitude|latitude|
|Longitude|longitude|
|Status|status|

### billing-monthly.csv -> monthly_billing
|Header|Column|
|---|---|
|Outlet Code|outlet_code|
|Month|month|
|Units|units|
|Value|value|

### visit-log.csv -> historical_visits
|Header|Column|
|---|---|
|Visit ID|visit_id|
|BDM Code|bdm_code|
|BDM Name|bdm_name|
|Outlet Code|outlet_code|
|Outlet Name|outlet_name|
|Visit Date|visit_date|
|Check In|check_in|
|Duration (mins)|duration_mins|
|Purpose|purpose|
|Remarks|remarks|

### bdms.csv -> bdms
|Header|Column|
|---|---|
|BDM Code|bdm_code|
|Name|name|
|Territory|territory|
|Phone|phone|
|Joined|joined|
