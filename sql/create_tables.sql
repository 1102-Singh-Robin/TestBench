
CREATE TABLE IF NOT EXISTS sensors(
    sensor_id TEXT NOT NULL CHECK(sensor_id != '') PRIMARY KEY,
    sensor_type TEXT NOT NULL CHECK(sensor_type != ''),
    unit TEXT NOT NULL CHECK(unit != ''),
    location TEXT NOT NULL CHECK(location != '')
);

            
CREATE TABLE IF NOT EXISTS test_configs(
    config_id INTEGER PRIMARY KEY,
    test_name TEXT NOT NULL CHECK(test_name != ''),
    sensor_id TEXT NOT NULL CHECK(sensor_id != '') REFERENCES sensors(sensor_id),
    num_readings INTEGER NOT NULL CHECK(num_readings > 0),
    readings_interval REAL NOT NULL CHECK(readings_interval > 0),
    lower_limit REAL NOT NULL,
    upper_limit REAL NOT NULL,
    safety_lower_limit REAL NOT NULL,
    safety_upper_limit REAL NOT NULL,
    CHECK(lower_limit < upper_limit),
    CHECK(safety_lower_limit <= lower_limit),
    CHECK(safety_upper_limit >= upper_limit),
    CHECK(safety_upper_limit > safety_lower_limit)
);

CREATE TABLE IF NOT EXISTS test_runs(
    run_id INTEGER PRIMARY KEY,
    config_id INTEGER NOT NULL REFERENCES test_configs(config_id),
    status TEXT NOT NULL DEFAULT 'NOT_STARTED' CHECK(status IN('NOT_STARTED', 'COMPLETED', 'ABORTED', 'RUNNING')),
    start_time TEXT,
    end_time TEXT,
    overall_result INTEGER CHECK(overall_result IN (0,1))
);

CREATE TABLE IF NOT EXISTS measurements(
    measurement_id INTEGER PRIMARY KEY,
    run_id INTEGER NOT NULL REFERENCES test_runs(run_id),
    value REAL NOT NULL,
    unit TEXT NOT NULL CHECK(unit != ''),
    timestamp TEXT NOT NULL CHECK(timestamp != '')
);
            