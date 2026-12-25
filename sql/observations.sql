-- PostgreSQL. One source series and observation month per lookup.
-- Illustrates the study's single archived version per numbered release.
-- To retain corrections separately, key each issue independently and keep
-- its availability time. The uniqueness constraint below assumes one issue.
CREATE TABLE economic_observations (
    series_id VARCHAR(100) NOT NULL,
    observation_month DATE NOT NULL,
    value NUMERIC NOT NULL,
    published_at TIMESTAMPTZ NOT NULL,
    release_number INTEGER NOT NULL,
    source_url TEXT NOT NULL,
    CHECK (release_number >= 1),
    CHECK (EXTRACT(DAY FROM observation_month) = 1),
    PRIMARY KEY (series_id, observation_month, published_at),
    UNIQUE (series_id, observation_month, release_number)
);

-- Example after ingesting the BLS data. Unit is thousands of jobs.
SELECT *
FROM economic_observations
WHERE series_id = 'US_NFP_CHANGE_SA_K'
  AND observation_month = DATE '2009-11-01'
  AND published_at <= TIMESTAMPTZ '2009-12-04 09:00:00-05:00'
ORDER BY published_at DESC
LIMIT 1;
