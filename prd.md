Help me write a python script that does the following

1. Make a call to /v1/trade/search/suppliers with the following query

supplier_name -- shall pull from the list of Suppliers

Panasonic
Flex
Murata
Delta Electronics
Samsung
ABB

The same HS Codes


```
curl --location 'api.sayari.com/v1/trade/search/suppliers' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IlJEVkNNakk0T0VRME0wUkVPRU0zTURoRVJUYzJSVFU0UlRRNU9UTkRSVGhHUkRSRFJrTXlRZyJ9.eyJpc3MiOiJodHRwczovL3NheWFyaS5hdXRoMC5jb20vIiwic3ViIjoiUXVMU1htdThwb0FNbldvd1F0cDB4azBPSVJyNVlzaW1AY2xpZW50cyIsImF1ZCI6InNheWFyaS5jb20iLCJpYXQiOjE3NTYyMzE4MzgsImV4cCI6MTc1NjMxODIzOCwic2NvcGUiOiJvcmdfUVR6YUIxZGZYekpaSVZXZyIsImd0eSI6ImNsaWVudC1jcmVkZW50aWFscyIsImF6cCI6IlF1TFNYbXU4cG9BTW5Xb3dRdHAweGswT0lScjVZc2ltIn0.I49cSM9kkyn5Paco5YMBLoS5YWtv0tIX9APfeAox_RJWwADA7FGLHi1PTFJv8VzBjBwONkETT69cIT9_kO1HJzdBK-cO4KOid33lVf8vE_-PzW4gEkjmwoRcrWCbQEFvGuIKjZyGS3uYM3ElsmvUPrnAQpGY9fDpB3G9O0xrDjUAqt0AMqZculCnNjDaID0q3IaN2ntGHbRKURCPNti7BWB3aBbRuAR3s7FldIfgrii8y5gAffSytED5yLNiftVMHlsRIBl3CNbhvo573Dl2fIV7BCdEAMN1X-nmL_inzKe07wwxgv_KVgvyWR2lTn6FBSRB_HtwMYf9ekkEsO2E7g' \
--data '{
    "filter": {
        "supplier_name": [
            "Panasonic"
        ],
        "hs_code": [
            "2530",
            "2604",
            "2605",
            "2608",
            "2613",
            "2614",
            "2615",
            "2805",
            "2825",
            "2846",
            "8415",
            "8418",
            "8419",
            "8471",
            "8502",
            "8504",
            "8507",
            "8523"
        ]
    }
}'
```


From the response, retain each `id` and `label` - we are going to use the `id` in subsequent calls to pull back supply-chains.

```
"data": [

{

"id": "69FLPlYrS2x9CBdeOgZ_vw",

"label": "CôNG TY TNHH PANASONIC SYSTEM NETWORKS VIệT NAM",
```


2. Make a call to https://documentation.sayari.com/api/api-reference/supply-chain/upstream-trade-traversal per entity `id`

```
curl --location 'api.sayari.com/v1/supply_chain/upstream/69FLPlYrS2x9CBdeOgZ_vw?min_date=2023-01-01&component=2530&component=2604&component=2605&component=2608&component=2613&component=2614&component=2615&component=2805&component=2846&component=2825&tier2_shipment_country=CHN' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IlJEVkNNakk0T0VRME0wUkVPRU0zTURoRVJUYzJSVFU0UlRRNU9UTkRSVGhHUkRSRFJrTXlRZyJ9.eyJpc3MiOiJodHRwczovL3NheWFyaS5hdXRoMC5jb20vIiwic3ViIjoiUXVMU1htdThwb0FNbldvd1F0cDB4azBPSVJyNVlzaW1AY2xpZW50cyIsImF1ZCI6InNheWFyaS5jb20iLCJpYXQiOjE3NTYyMzE4MzgsImV4cCI6MTc1NjMxODIzOCwic2NvcGUiOiJvcmdfUVR6YUIxZGZYekpaSVZXZyIsImd0eSI6ImNsaWVudC1jcmVkZW50aWFscyIsImF6cCI6IlF1TFNYbXU4cG9BTW5Xb3dRdHAweGswT0lScjVZc2ltIn0.I49cSM9kkyn5Paco5YMBLoS5YWtv0tIX9APfeAox_RJWwADA7FGLHi1PTFJv8VzBjBwONkETT69cIT9_kO1HJzdBK-cO4KOid33lVf8vE_-PzW4gEkjmwoRcrWCbQEFvGuIKjZyGS3uYM3ElsmvUPrnAQpGY9fDpB3G9O0xrDjUAqt0AMqZculCnNjDaID0q3IaN2ntGHbRKURCPNti7BWB3aBbRuAR3s7FldIfgrii8y5gAffSytED5yLNiftVMHlsRIBl3CNbhvo573Dl2fIV7BCdEAMN1X-nmL_inzKe07wwxgv_KVgvyWR2lTn6FBSRB_HtwMYf9ekkEsO2E7g'
```

And if there is a valid response return back the supply-chain response 

3. I want the output file to be in csv that allows me to easily filter on which entities had supply-chains. And other filters for me to understand the entities that are included in the supply-chain.


Lastly 

- Allow me to request a single supplier if i want or the entire list 

**Pre-requisite**

**Authentication**

env variables

```
client_id:QuLSXmu8poAMnWowQtp0xk0OIRr5Ysim
client_secret:-6x67gB4B-GuWXRt48PvveUT0Wwk6zR_g899c1VuSzmdW-82z6mZOYj7wZKdEffG
```

Sample Request 

```
curl --location 'api.sayari.com/oauth/token' \
--header 'Content-Type: application/json' \
--data '{
    "client_id": "QuLSXmu8poAMnWowQtp0xk0OIRr5Ysim",
    "client_secret": "-6x67gB4B-GuWXRt48PvveUT0Wwk6zR_g899c1VuSzmdW-82z6mZOYj7wZKdEffG",
    "audience": "sayari.com",
    "grant_type": "client_credentials"
}'
```

Sample Response
```
{
    "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IlJEVkNNakk0T0VRME0wUkVPRU0zTURoRVJUYzJSVFU0UlRRNU9UTkRSVGhHUkRSRFJrTXlRZyJ9.eyJpc3MiOiJodHRwczovL3NheWFyaS5hdXRoMC5jb20vIiwic3ViIjoiUXVMU1htdThwb0FNbldvd1F0cDB4azBPSVJyNVlzaW1AY2xpZW50cyIsImF1ZCI6InNheWFyaS5jb20iLCJpYXQiOjE3NTYxMjYxOTMsImV4cCI6MTc1NjIxMjU5Mywic2NvcGUiOiJvcmdfUVR6YUIxZGZYekpaSVZXZyIsImd0eSI6ImNsaWVudC1jcmVkZW50aWFscyIsImF6cCI6IlF1TFNYbXU4cG9BTW5Xb3dRdHAweGswT0lScjVZc2ltIn0.pTy5tC0n3qMtFedAPo4vIonbRHq9mbEbbs_INoxG7UcWqfa1zkm3Vmc7_mnLUi30jan78avVLY9ywOPoLYLKt47JcXcCMETVziI3H7jrmdYaJLxnYCGsTh9A-1slSkraEnphl9iNM5SKzbPL-DsJF1-K9y-oPKsY62u0B_tptRPsE_U48tgfrFVDSfZMcWHAxlI38MrFYNj26q8rCLxJ8dGVAiAkjlTtoG59KBedW0fkKMDjR8fR7LYDuxVTSit3ThPYcfubrcfUMbI6Ans1xSPiiq-b86uRXGfGmD2i7sFT-XkkXYyOzt6Ot9tK4bpsA8b5kA7_cQ_KgAKmRThj-A",
    "scope": "org_QTzaB1dfXzJZIVWg",
    "expires_in": 81771,
    "token_type": "Bearer"
}
```



---


**List of Tier 1 Suppliers**

Panasonic
Flex
Murata
Delta Electronics
Samsung
ABB

**List of Target Products**

| Product Category        | HS Code | Description                                                                          |
| ----------------------- | ------- | ------------------------------------------------------------------------------------ |
| **Batteries**           | 8507    | Electric accumulators (batteries), including separators therefor                     |
| **Data Storage/Memory** |         |                                                                                      |
| Hard Disk Drives        | 8471    | Automatic data processing machines and units thereof; magnetic or optical readers    |
| Storage Media           | 8523    | Discs, tapes, solid-state non-volatile storage devices and other media for recording |
| **Cooling Systems**     |         |                                                                                      |
| Climate Control         | 8415    | Air conditioning machines                                                            |
| Refrigeration Equipment | 8418    | Refrigerators, freezers and other refrigerating or freezing equipment                |
| Industrial Cooling      | 8419    | Machinery for temperature change treatment                                           |
| **Power Systems**       |         |                                                                                      |
| Power Conversion        | 8504    | Electrical transformers, static converters (rectifiers, inverters, UPS)              |
| Power Generation        | 8502    | Electric generating sets and rotary converters                                       |

List of Target Components

| 4-Digit HS Code | Description                                                                                      |
| --------------- | ------------------------------------------------------------------------------------------------ |
| 2530            | Mineral substances not elsewhere specified or included                                           |
| 2604            | Nickel ores and concentrates                                                                     |
| 2605            | Cobalt ores and concentrates                                                                     |
| 2608            | Zinc ores and concentrates                                                                       |
| 2613            | Molybdenum ores and concentrates                                                                 |
| 2614            | Titanium ores and concentrates                                                                   |
| 2615            | Niobium, tantalum, vanadium or zirconium ores and concentrates                                   |
| 2805            | Rare-earth metals, scandium, and yttrium                                                         |
| 2846            | Compounds of rare-earth metals, yttrium or scandium                                              |
| 2825            | Hydrazine and hydroxylamine; other inorganic bases; other metal oxides, hydroxides and peroxides |

{
  "component": [
    "2530",
    "2604",
    "2605",
    "2608",
    "2613",
    "2614",
    "2615",
    "2805",
    "2846",
    "2825"
  ]
}

{ "distinct_hs_codes_4_digit": [ "2530", "2604", "2605", "2608", "2613", "2614", "2615", "2805", "2825", "2846", "8415", "8418", "8419", "8471", "8502", "8504", "8507", "8523" ] }

