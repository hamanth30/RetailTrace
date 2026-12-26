# Source dictionary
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
