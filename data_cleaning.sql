-- Data cleaning: exclude transactions with no Customer ID (unattributable to any customer)
-- and non-positive Price (mostly internal adjustment/damage entries, not real purchases).
-- Negative Quantity (returns) is deliberately KEPT to reflect net customer value.

CREATE TABLE online_retail_clean AS
SELECT *
FROM online_retail_raw
WHERE `Customer ID` IS NOT NULL
  AND Price > 0;