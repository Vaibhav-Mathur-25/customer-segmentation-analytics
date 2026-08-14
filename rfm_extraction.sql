-- RFM (Recency, Frequency, Monetary) extraction query
-- Run against the 'online_retail_clean' table in the 'online_retail' database.
-- Reference date (2011-12-10) = one day after the last transaction in the dataset.

SELECT
    `Customer ID`,
    DATEDIFF('2011-12-10', MAX(InvoiceDate)) AS Recency,
    COUNT(DISTINCT Invoice) AS Frequency,
    ROUND(SUM(Quantity * Price), 2) AS Monetary
FROM online_retail_clean
GROUP BY `Customer ID`;