"""Calls standard GTFS functions to generate HTML rows for Shuttle-UM departures"""

import bisect
from typing import Optional
from datetime import datetime
from requests import Response
from .gtfs_helpers import (
    get_sched_for_day,
    combine_realtime_with_sched,
    filter_and_sort,
    get_next_scheduled,
)


# pylint: disable=duplicate-code disable=too-many-locals
def get_shuttle_um_rows(
    gtfs_info: dict,
    gtfs_sched: dict,
    stop_ids: list[int],
    realtime: Optional[Response],
    now: datetime,
) -> list[str]:
    """Parse realtime data into HTML rows"""
    today_sched = get_sched_for_day(gtfs_info, gtfs_sched, now.date())
    with_realtime = combine_realtime_with_sched(realtime, stop_ids, today_sched)
    fully_sorted = filter_and_sort(with_realtime, "route_id", now)

    rows = []
    if fully_sorted:
        flattened: list[dict] = []
        # flatten the 2D array into so that each route_id can appear multiple times
        for route_id, departures in fully_sorted:
            for dept in departures:
                bisect.insort_right(
                    flattened,
                    {"route_id": route_id, **dept},
                    key=(lambda x: x["minutes_away"]),
                )
        for entry in flattened:
            style_str = "rt" if entry["realtime"] else "sc"
            rows.append(
                f'<div class="service-name">{entry["route_id"]}</div><div>'
                f'<span class="{style_str}">{entry["minutes_away"]}</span></div>'
            )
    else:  # No buses soon
        next_time = get_next_scheduled(gtfs_info, gtfs_sched, now)
        if next_time:
            if next_time.day == now.day:
                time_str = next_time.strftime("%-I:%M %p")  # Resumes 5:22 PM
            else:
                time_str = next_time.strftime("%A")  # Resumes Monday
            rows.append(
                '<div class="service-name"><span class="sc">Resumes</span></div>'
            )
            rows.append(
                f'<div class="service-name"><span class="sc">{time_str}</span></div>'
            )
    return rows
