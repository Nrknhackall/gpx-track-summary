"""Summarize GPX tracks locally without emitting coordinates."""
from __future__ import annotations
from datetime import datetime
import argparse
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

MAX_BYTES=32*1024*1024
EARTH_RADIUS_M=6_371_008.8

def local(tag: str) -> str: return tag.rsplit("}",1)[-1]
def haversine(a: tuple[float,float], b: tuple[float,float]) -> float:
    lat1,lon1=map(math.radians,a); lat2,lon2=map(math.radians,b)
    dlat=lat2-lat1; dlon=lon2-lon1
    h=math.sin(dlat/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2*EARTH_RADIUS_M*math.asin(math.sqrt(min(1.0,h)))

def summarize_xml(data: bytes) -> dict:
    if len(data)>MAX_BYTES: raise ValueError("GPX exceeds 32 MiB limit")
    upper=data.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper: raise ValueError("DTD and entity declarations are not supported")
    try: root=ET.fromstring(data)
    except ET.ParseError as exc: raise ValueError("invalid GPX XML") from exc
    segments=[]; all_points=[]; elevations=[]; timestamps=[]
    for seg in root.iter():
        if local(seg.tag)!="trkseg": continue
        points=[]
        for node in seg:
            if local(node.tag)!="trkpt": continue
            try: lat=float(node.attrib["lat"]); lon=float(node.attrib["lon"])
            except (KeyError,ValueError) as exc: raise ValueError("trackpoint has invalid coordinates") from exc
            if not math.isfinite(lat) or not math.isfinite(lon) or not -90<=lat<=90 or not -180<=lon<=180: raise ValueError("trackpoint coordinates out of range")
            point=(lat,lon); points.append(point); all_points.append(point)
            for child in node:
                if local(child.tag)=="ele" and child.text:
                    try: elevation=float(child.text)
                    except ValueError as exc: raise ValueError("invalid elevation") from exc
                    if not math.isfinite(elevation): raise ValueError("invalid elevation")
                    elevations.append(elevation)
                if local(child.tag)=="time" and child.text:
                    try:
                        stamp=datetime.fromisoformat(child.text.strip().replace("Z","+00:00"))
                    except ValueError as exc: raise ValueError("invalid trackpoint time") from exc
                    if stamp.tzinfo is None: raise ValueError("trackpoint time must include timezone")
                    timestamps.append(stamp)
        if points: segments.append(points)
    distance=sum(haversine(p,q) for seg in segments for p,q in zip(seg,seg[1:]))
    elapsed=int((max(timestamps)-min(timestamps)).total_seconds()) if len(timestamps)>=2 else None
    return {"trackpoints":len(all_points),"segments":len(segments),"distance_km":round(distance/1000,3),"elapsed_seconds":elapsed,"elevation_min_m":min(elevations) if elevations else None,"elevation_max_m":max(elevations) if elevations else None}

def main():
    parser=argparse.ArgumentParser(description="Summarize a local GPX track; coordinates are not printed or uploaded.")
    parser.add_argument("file",type=Path); args=parser.parse_args()
    try:
        if args.file.stat().st_size>MAX_BYTES: raise ValueError("GPX exceeds 32 MiB limit")
        result=summarize_xml(args.file.read_bytes())
    except (OSError,ValueError) as exc:
        print(json.dumps({"ok":False,"error":str(exc)})); return 2
    print(json.dumps({"ok":True,**result},indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
