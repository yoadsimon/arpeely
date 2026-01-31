-- Original Legacy Query (Unmodified)
-- This query has multiple performance and maintainability issues

SELECT
    a.file.project AS package_name,
    a.file.version AS version_string,
    (SELECT COUNT(*)
        FROM `bigquery-public-data.pypi.file_downloads` internal
        WHERE internal.file.project = a.file.project
        AND internal.timestamp < '2023-01-01') AS historical_downloads,
    ((COUNT(*) - (SELECT COUNT(*)
        FROM `bigquery-public-data.pypi.file_downloads` i2
        WHERE i2.file.project = a.file.project
        AND i2.timestamp < '2023-01-01'))
        / NULLIF((SELECT COUNT(*)
            FROM `bigquery-public-data.pypi.file_downloads` i3
            WHERE i3.file.project = a.file.project
            AND i3.timestamp < '2023-01-01'), 0)) * 100 AS growth_pct,
    REGEXP_REPLACE(a.file.version, r'[^0-9.]', '') AS cleaned_version_num,
    REGEXP_EXTRACT(a.details.python, r'^([0-9]+\.[0-9]+)') AS python_env_version,
    PERCENT_RANK() OVER(PARTITION BY a.country_code ORDER BY COUNT(*) DESC) AS regional_rank,
    SUM(CASE WHEN EXTRACT(DAYOFWEEK FROM a.timestamp) IN (1, 7) THEN 1 ELSE 0 END) AS weekend_downloads,
    SUM(CASE WHEN EXTRACT(DAYOFWEEK FROM a.timestamp) NOT IN (1, 7) THEN 1 ELSE 0 END) AS weekday_downloads,
    CASE
        WHEN a.details.installer.name = 'pip' THEN 'Standard'
        WHEN a.details.installer.name IN ('bandersnatch', 'nexus', 'artifactory') THEN 'Mirror/Proxy'
        WHEN a.details.installer.name IS NULL THEN 'Unknown'
        ELSE 'Other-Tool'
    END AS installer_type,
    CONCAT(a.country_code, '-', a.details.distro.name, '-', a.details.distro.version) AS environment_fingerprint,
    MAX(a.timestamp) AS latest_download,
    MIN(a.timestamp) AS earliest_download_in_window,
    APPROX_COUNT_DISTINCT(a.details.system.release) AS unique_sys_releases
FROM
    `bigquery-public-data.pypi.file_downloads` AS a
WHERE
    CAST(a.timestamp AS STRING) LIKE '2023-01-%'
    AND a.file.project NOT LIKE 'test-%'
    AND a.file.project NOT LIKE '%-test'
    AND a.file.project NOT LIKE 'temp-%'
    AND a.file.project NOT LIKE 'demo-%'
    AND a.details.system.name = 'Linux'
    AND a.details.distro.name IN ('Ubuntu', 'Debian', 'CentOS', 'Fedora')
    AND a.country_code > 'A'
    AND a.country_code < 'Z'
GROUP BY
    package_name, version_string, cleaned_version_num, python_env_version,
    installer_type, environment_fingerprint, a.country_code
HAVING
    COUNT(*) > 1000 AND weekday_downloads > weekend_downloads
ORDER BY
    regional_rank ASC, growth_pct DESC, package_name
LIMIT 1000;
