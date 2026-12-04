CREATE VIEW market_monthly AS
SELECT substr(date,1,7) AS month,
       avg(wti) AS wti,
       avg(henry_hub) AS henry_hub,
       avg(treasury_10y) AS treasury_10y,
       count(wti) AS wti_days,
       count(henry_hub) AS gas_days,
       count(treasury_10y) AS treasury_days
FROM market_daily
GROUP BY substr(date,1,7);

CREATE VIEW market_returns AS
WITH lagged AS (
  SELECT month, wti, henry_hub, treasury_10y,
         lag(wti) OVER (ORDER BY month) AS prev_wti,
         lag(henry_hub) OVER (ORDER BY month) AS prev_gas,
         lag(treasury_10y) OVER (ORDER BY month) AS prev_rate
  FROM market_monthly
)
SELECT month,
       100.0 * (wti / nullif(prev_wti,0) - 1) AS wti_return_pct,
       100.0 * (henry_hub / nullif(prev_gas,0) - 1) AS gas_return_pct,
       100.0 * (treasury_10y - prev_rate) AS rate_change_bps
FROM lagged;
