CREATE TABLE IF NOT EXISTS public.earthquakes_clean (
    id TEXT PRIMARY KEY,
    magnitude DOUBLE PRECISION,
    place TEXT,
    country_region TEXT,
    event_time TIMESTAMPTZ,
    event_date_utc DATE,
    event_hour_utc INTEGER,
    event_day_of_week TEXT,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    depth_km DOUBLE PRECISION,
    magnitude_category TEXT,
    depth_category TEXT,
    magnitude_type TEXT,
    alert TEXT,
    tsunami INTEGER,
    significance INTEGER,
    event_type TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.earthquakes_summary_magnitude (
    magnitude_category TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    average_depth_km DOUBLE PRECISION,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.earthquakes_summary_depth (
    depth_category TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    average_depth_km DOUBLE PRECISION,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.earthquakes_summary_geo (
    country_region TEXT PRIMARY KEY,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    tsunami_events BIGINT,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.earthquakes_summary_time (
    event_date_utc DATE,
    event_hour_utc INTEGER,
    total_events BIGINT,
    average_magnitude DOUBLE PRECISION,
    PRIMARY KEY (event_date_utc, event_hour_utc)
);

CREATE TABLE IF NOT EXISTS public.pipeline_run_audit (
    run_id TEXT PRIMARY KEY,
    window_start_utc TIMESTAMPTZ NOT NULL,
    window_end_utc TIMESTAMPTZ NOT NULL,
    raw_count INTEGER NOT NULL,
    clean_count INTEGER NOT NULL,
    rejected_count INTEGER NOT NULL,
    execution_duration_sec DOUBLE PRECISION NOT NULL,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
