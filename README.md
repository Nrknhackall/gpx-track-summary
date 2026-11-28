# GPX Track Summary

Summarize a local GPX file with point count, track distance, elapsed time, and elevation range. The standard-library parser does not print coordinates, modify the file, or connect to a service. Input is limited to 32 MiB; DTD/entity declarations are rejected.

```powershell
py -3.12 .\gpx_track_summary.py .\hike.gpx
py -3.12 -m unittest discover -s tests -v
```

Distance uses the haversine formula on consecutive points within each track segment; separate segments are not connected. Elapsed time is the span from earliest to latest timestamp. This is a summary estimate, not a survey-grade distance.
