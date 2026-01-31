-- Optimized PyPI Downloads Query
-- See analysis.md for detailed explanation of changes

-- CTE 1: Historical downloads (before 2023)
WITH historical_downloads AS (
    SELECT
        file.project AS package_name,
        COUNT(*) AS download_count
    FROM `bigquery-public-data.pypi.file_downloads`
    WHERE timestamp < '2023-01-01'
    GROUP BY file.project
),

-- CTE 2: January 2023 data with proper date filtering (enables partition pruning)
jan_2023_raw AS (
    SELECT
        file.project AS package_name,
        file.version AS version_string,
        details.installer.name AS installer_name,
        details.python AS python_version,
        details.distro.name AS distro_name,
        details.distro.version AS distro_version,
        details.system.release AS system_release,
        country_code,
        timestamp,
        EXTRACT(DAYOFWEEK FROM timestamp) AS day_of_week
    FROM `bigquery-public-data.pypi.file_downloads`
    WHERE
        timestamp >= '2023-01-01' AND timestamp < '2023-02-01'
        AND details.system.name = 'Linux'
        AND details.distro.name IN ('Ubuntu', 'Debian', 'CentOS', 'Fedora')
        AND file.project NOT LIKE 'test-%'
        AND file.project NOT LIKE '%-test'
        AND file.project NOT LIKE 'temp-%'
        AND file.project NOT LIKE 'demo-%'
        AND country_code IS NOT NULL
        AND LENGTH(country_code) = 2
),

-- CTE 3: Aggregate by base columns
jan_2023_aggregated AS (
    SELECT
        package_name,
        version_string,
        installer_name,
        python_version,
        distro_name,
        distro_version,
        country_code,
        COUNT(*) AS current_downloads,
        SUM(CASE WHEN day_of_week IN (1, 7) THEN 1 ELSE 0 END) AS weekend_downloads,
        SUM(CASE WHEN day_of_week NOT IN (1, 7) THEN 1 ELSE 0 END) AS weekday_downloads,
        MAX(timestamp) AS latest_download,
        MIN(timestamp) AS earliest_download,
        APPROX_COUNT_DISTINCT(system_release) AS unique_sys_releases
    FROM jan_2023_raw
    GROUP BY package_name, version_string, installer_name, python_version, distro_name, distro_version, country_code
    HAVING COUNT(*) > 1000
),

-- CTE 4: Join historical data and compute derived columns
with_metrics AS (
    SELECT
        j.package_name,
        j.version_string,
        j.country_code,
        j.current_downloads,
        j.weekend_downloads,
        j.weekday_downloads,
        j.latest_download,
        j.earliest_download,
        j.unique_sys_releases,
        COALESCE(h.download_count, 0) AS historical_downloads,
        REGEXP_REPLACE(j.version_string, r'[^0-9.]', '') AS cleaned_version_num,
        REGEXP_EXTRACT(j.python_version, r'^([0-9]+\.[0-9]+)') AS python_env_version,
        CASE
            WHEN j.installer_name = 'pip' THEN 'Standard'
            WHEN j.installer_name IN ('bandersnatch', 'nexus', 'artifactory') THEN 'Mirror/Proxy'
            WHEN j.installer_name IS NULL THEN 'Unknown'
            ELSE 'Other-Tool'
        END AS installer_type,
        CONCAT(j.country_code, '-', j.distro_name, '-', j.distro_version) AS environment_fingerprint
    FROM jan_2023_aggregated j
    LEFT JOIN historical_downloads h ON j.package_name = h.package_name
    WHERE j.weekday_downloads > j.weekend_downloads
),

-- CTE 5: Calculate growth and rankings
final AS (
    SELECT
        *,
        ROUND((current_downloads - historical_downloads) / NULLIF(historical_downloads, 0) * 100, 2) AS growth_pct,
        PERCENT_RANK() OVER (PARTITION BY country_code ORDER BY current_downloads DESC) AS regional_rank
    FROM with_metrics
)

SELECT
    package_name,
    version_string,
    historical_downloads,
    growth_pct,
    cleaned_version_num,
    python_env_version,
    regional_rank,
    weekend_downloads,
    weekday_downloads,
    installer_type,
    environment_fingerprint,
    latest_download,
    earliest_download AS earliest_download_in_window,
    unique_sys_releases
FROM final
ORDER BY regional_rank ASC, growth_pct DESC, package_name
LIMIT 1000;
