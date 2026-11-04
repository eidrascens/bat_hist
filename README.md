# Battery History

A simple Python script to analyze the battery consumption
based on number of minutes per 1% decreased logged in
`/var/lib/upower/*.dat`.

# Installation

Determine the location of your battery information file (usually inside
`/var/lib/upower/` and ending in `.dat`) (_e.g._ `history-charge-ASUS_Battery-63.dat`)
and replace the variable `BAT_DIR` at line #116 in `bat_hist.py` with
the absolute path of the battery file.

Place `src/bat_hist.py` inside any of your `$PATH` (_e.g._ `$HOME/.local/bin`
(RECOMMENDED)) and create a virtual environment at the same DIR of `bat_hist.py`
with

```bash
python -m venv venv
```

Hereafter, activate the virtual environment with `source venv/bin/activate.*`
(replace with appropriate extension, _e.g._ `.fish` for FISH). Install the
dependencies with

```
pip install numpy==2.5.4 psutil==7.2.2
```

Finally, create an alias for `<DIR>/venv/bin/python <DIR>/bat_hist.py`.

# Output

Example output:

```
[(20.0, '10:52:50'), (19.0, '10:56:20'), (18.0, '11:00:21'), (17.0, '11:05:51'), (16.0, '11:11:21'), (15.0, '11:19:22'), (14.0, '11:29:52'), (13.0, '12:27:24'), (79.0, '14:33:54'), (78.0, '14:37:54'), (77.0, '14:44:25'), (76.0, '14:51:55'), (75.0, '15:02:26'), (74.0, '15:10:26'), (73.0, '15:17:27')]
Batt_i = 19, Time_i = 10:52:50, Time_f = 10:56:20, Time_d = 3.5 min
Batt_i = 18, Time_i = 10:56:20, Time_f = 11:00:21, Time_d = 4.02 min
Batt_i = 17, Time_i = 11:00:21, Time_f = 11:05:51, Time_d = 5.5 min
Batt_i = 16, Time_i = 11:05:51, Time_f = 11:11:21, Time_d = 5.5 min
Batt_i = 15, Time_i = 11:11:21, Time_f = 11:19:22, Time_d = 8.02 min
Batt_i = 14, Time_i = 11:19:22, Time_f = 11:29:52, Time_d = 10.5 min
Batt_i = 13, Time_i = 11:29:52, Time_f = 12:27:24, Time_d = 57.53 min
Batt_i = 79, Time_i = 12:27:24, Time_f = 14:33:54, Time_d = 02 hr 06 min (126.50 min)
Batt_i = 78, Time_i = 14:33:54, Time_f = 14:37:54, Time_d = 4.0 min
Batt_i = 77, Time_i = 14:37:54, Time_f = 14:44:25, Time_d = 6.52 min
Batt_i = 76, Time_i = 14:44:25, Time_f = 14:51:55, Time_d = 7.5 min
Batt_i = 75, Time_i = 14:51:55, Time_f = 15:02:26, Time_d = 10.52 min
Batt_i = 74, Time_i = 15:02:26, Time_f = 15:10:26, Time_d = 8.0 min
Batt_i = 73, Time_i = 15:10:26, Time_f = 15:17:27, Time_d = 7.02 min
=========================================================================================================================================================================
Outliers removed (THRESHOLD = 7.5): [57.53, 126.5]
Minute / 1% (THRESHOLD = 7.5) = 8.96 min
Mean Minute / 1% (THRESHOLD = 7.5) = 6.72 min
Median Minute / 1% (THRESHOLD = 7.5) = 6.77 min
Mean % Consumed / Minute (THRESHOLD = 7.5) = 0.15%
Median % Consumed / Minute (THRESHOLD = 7.5) = 0.15%
Total Time Used (Clean) (THRESHOLD = 7.5) = 01 hr 20 min (80.60 min)
************************************************************************************
Outliers removed (THRESHOLD = 2.0): [57.53, 126.5]
Minute / 1% (THRESHOLD = 2.0) = 8.96 min
Mean Minute / 1% (THRESHOLD = 2.0) = 6.72 min
Median Minute / 1% (THRESHOLD = 2.0) = 6.72 min
Mean % Consumed / Minute (THRESHOLD = 2.0) = 0.15%
Median % Consumed / Minute (THRESHOLD = 2.0) = 0.15%
Total Time Used (Clean) (THRESHOLD = 2.0) = 01 hr 20 min (80.60 min)
************************************************************************************
Total Time Used (Gross) = 04 hr 24 min (264.63 min)
Battery: Limit, Current, Used = 80%, 71%, 9%
```

# Contributing

This software was written purely by AI (Actual Intelligence) and without
any assistance—even in the most remote manner—from *clankers*.

Any contributions that used or received—in any form, even infinitesimal—
assistance from any LLM, shall declare its use with a Git trailer `Assisted
by: <LLM> (<SCOPE_OF_ASSISTANCE>)`. Undeclared but apparent use of LLM
will lead to ban in this repository.
