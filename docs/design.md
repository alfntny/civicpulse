\# Design Notes



\## Reason codes (data validation)



| Code | Meaning |

|---|---|

| EMPTY\_DATE | pickup or dropoff datetime is null |

| PICKUP\_AFTER\_DROPOFF | pickup\_datetime is later than dropoff\_datetime |

| NEGATIVE\_AMOUNT | fare\_amount or total\_amount is negative |

| INVALID\_PASSENGER\_COUNT | passenger\_count is null, zero, or negative |

| ZERO\_OR\_NEGATIVE\_DISTANCE | trip\_distance is zero or negative |

