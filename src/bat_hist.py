from datetime import datetime as dt, timedelta
from os import get_terminal_size, remove, getenv
from os.path import dirname, realpath
from pathlib import Path
from statistics import mean, median
from subprocess import CalledProcessError, DEVNULL, call, TimeoutExpired
from psutil import sensors_battery
from dotenv import load_dotenv

import numpy as np


def remove_outliers(data: list[float]) -> tuple[
        np.array, np.array, np.array, np.array
    ]:
    THRESHOLD_MAX: float = 7.0
    THRESHOLD_MIN: float = 2.0
    d = np.abs(data - np.median(data))
    m = np.median(d)
    s = d / m if m else np.zeros(len(d))
    return (
        data[s < THRESHOLD_MAX],
        data[s > THRESHOLD_MAX],
        data[s < THRESHOLD_MIN],
        data[s > THRESHOLD_MIN]
    )


def format_minutes(time_min: float) -> str:
    return (
            "{:02d} hr {:02d} min ({time_min:.2f} min)"
        ).format(
            *divmod(int(time_min), 60), time_min=time_min
        ) if time_min > 60.0 else f"{time_min} min"


def analyze_bat(file: Path, lim_p: int, curr_bat_p: int) -> None:
    diff_p: int = lim_p - curr_bat_p

    with open(file, "r", encoding="utf-8") as bat_file:
        bat_hist: list[str] = bat_file.readlines()

    bat_info_arr: list[tuple[float, str]] = []

    for line in bat_hist[::-1]:
        try:
            bat_stat: str = line[34:].strip()
            bat_p: float = round(float(line[27:34].strip()), 2)
            log_time: str = line[6:17].strip()

            #print(bat_p)
            if (
                (
                    bat_stat in [
                            "discharging",
                            "pending-charge"
                        ]
                    ) and (bat_p > 0.0)
                ):
                bat_info_arr.append(
                    (bat_p, log_time)
                )
            if int(bat_p) == 80:
                break
        except ValueError as verr_:
            pass

    FMT = "%H:%M:%S"
    bat_info_arr.reverse()

    time_delta_arr: list[float] = []
    print(bat_info_arr)
    for i in range(1, len(bat_info_arr)):
        time_i: dt = dt.strptime(bat_info_arr[i-1][1], FMT)
        time_f: dt = dt.strptime(bat_info_arr[i][1], FMT)
        time_f = time_f + timedelta(hours=24) if time_f < time_i else time_f

        time_delta: timedelta = time_f - time_i
        time_delta_m: float = round(
                time_delta.total_seconds() / 60, 2
            )

        time_delta_arr.append(time_delta_m)
        time_delta_str: str = format_minutes(time_delta_m)

        print(
            (
                "Batt_i = %i, "
                "Time_i = %s, "
                "Time_f = %s, "
                "Time_d = %s"
            ) % (
                bat_info_arr[i][0],
                time_i.time(),
                time_f.time(),
                time_delta_str
            )
        )

    (
        clean_time_delta_HIGH_THRESH,
        time_delta_out_HIGH_THRESH,
        clean_time_delta_LOW_THRESH,
        time_delta_out_LOW_THRESH
    ) = remove_outliers(
            np.array(time_delta_arr)
        )

    mean_time_delta_HIGH_THRESH: float = mean(clean_time_delta_HIGH_THRESH)
    median_time_delta_HIGH_THRESH: float = median(clean_time_delta_HIGH_THRESH)
    total_time_used_clean_HIGH_THRESH: str = format_minutes(
            sum(clean_time_delta_HIGH_THRESH)
        )

    mean_time_delta_LOW_THRESH: float = mean(clean_time_delta_LOW_THRESH)
    median_time_delta_LOW_THRESH: float = mean(clean_time_delta_LOW_THRESH)
    total_time_used_clean_LOW_THRESH: str = format_minutes(
            sum(clean_time_delta_LOW_THRESH)
        )

    total_time_used_raw: str = format_minutes(
            sum(time_delta_arr)
        )

    print(
        (
            "{}\n"
            "Outliers removed (THRESHOLD = 7.5): {}\n"
            "Minute / 1% (THRESHOLD = 7.5) = {:.2f} min\n"
            "Mean Minute / 1% (THRESHOLD = 7.5) = {:.2f} min\n"
            "Median Minute / 1% (THRESHOLD = 7.5) = {:.2f} min\n"
            "Mean % Consumed / Minute (THRESHOLD = 7.5) = {:.2f}%\n"
            "Median % Consumed / Minute (THRESHOLD = 7.5) = {:.2f}%\n"
            "Total Time Used (Clean) (THRESHOLD = 7.5) = {}\n"
            "{}\n"
            "Outliers removed (THRESHOLD = 2.0): {}\n"
            "Minute / 1% (THRESHOLD = 2.0) = {:.2f} min\n"
            "Mean Minute / 1% (THRESHOLD = 2.0) = {:.2f} min\n"
            "Median Minute / 1% (THRESHOLD = 2.0) = {:.2f} min\n"
            "Mean % Consumed / Minute (THRESHOLD = 2.0) = {:.2f}% \n"
            "Median % Consumed / Minute (THRESHOLD = 2.0) = {:.2f}%\n"
            "Total Time Used (Clean) (THRESHOLD = 2.0) = {}\n"
            "{}\n"
            "Total Time Used (Gross) = {}\n"
            "Battery: Limit, Current, Used = {}%, {}%, {}%"
        ).format(
            "=" * get_terminal_size()[0],
            sorted(time_delta_out_HIGH_THRESH.tolist()),
            sum(clean_time_delta_HIGH_THRESH) / diff_p,
            mean_time_delta_HIGH_THRESH,
            median_time_delta_HIGH_THRESH,
            1 / mean_time_delta_HIGH_THRESH,
            1 / median_time_delta_HIGH_THRESH,
            total_time_used_clean_HIGH_THRESH,
            "*" * int(get_terminal_size()[0] / 2),
            sorted(time_delta_out_LOW_THRESH.tolist()),
            sum(clean_time_delta_LOW_THRESH) / diff_p,
            mean_time_delta_LOW_THRESH,
            median_time_delta_LOW_THRESH,
            1 / mean_time_delta_LOW_THRESH,
            1 / median_time_delta_LOW_THRESH,
            total_time_used_clean_LOW_THRESH,
            "*" * int(get_terminal_size()[0] / 2),
            total_time_used_raw,
            lim_p, curr_bat_p, diff_p
        )
    )

def main() -> None:
    load_dotenv(Path.home() / ".local" / "my_secrets" / "my_secrets.env")
    SUDO_PW: str = getenv("SUDO_PW")

    CWD: Path = Path(dirname(realpath(__file__)))

    temp_file: Path = CWD / "bat.temp"
    BAT_DIR: str = "/var/lib/upower/history-charge-ASUS_Battery-63.dat"

    LIM_P: int = 80 # limit percent
    curr_bat_p: int = int(round(sensors_battery().percent, 0))
    diff_p: int = LIM_P - curr_bat_p

    get_lines: int = diff_p + int(round(curr_bat_p / diff_p, 0))

    CMD: str = " ".join(
            [
                "echo",
                SUDO_PW,
                "|",
                "sudo",
                "-S",
                "tail",
                "-n",
                f"{get_lines}",
                BAT_DIR,
                "|",
                "while read f; do",
                r'd=$(date +"%b %e %H:%M:%S"',
                r'-d @`echo $f | cut -d\  -f1`);',
                f'echo "$d  $f" >> {temp_file};',
                "done"
            ]
        )

    try:
        call(
            CMD,
            shell=True,
            timeout=5,
            stdin=DEVNULL
            #stdout=DEVNULL,
            #stderr=DEVNULL
        )
    except (SystemError, CalledProcessError) as _:
        print(f"Encountered an error excuting {CMD}")
    except TimeoutExpired as err_:
        print(
            f"{err_}: Likely due to sudo waiting for password."
        )
    except KeyboardInterrupt as kerr_:
        print(f"{kerr_}: Interrupted.")
    except ValueError as verr_:
        print(f"{verr_}: Seems like you are charging?")
    else:
        analyze_bat(temp_file, LIM_P, curr_bat_p)
        remove(temp_file)

main()
