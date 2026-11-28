import unittest
from gpx_track_summary import summarize_xml

GPX='''<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg><trkpt lat="35.0" lon="139.0"><ele>10</ele><time>2026-01-01T00:00:00Z</time></trkpt><trkpt lat="35.001" lon="139.0"><ele>25</ele><time>2026-01-01T00:01:00Z</time></trkpt></trkseg></trk></gpx>'''

class GPXTests(unittest.TestCase):
    def test_namespaced_track_metrics(self):
        r=summarize_xml(GPX.encode()); self.assertEqual(r["trackpoints"],2); self.assertEqual(r["segments"],1); self.assertEqual(r["elapsed_seconds"],60); self.assertEqual((r["elevation_min_m"],r["elevation_max_m"]),(10.0,25.0)); self.assertGreater(r["distance_km"],0)
    def test_empty_track(self):
        r=summarize_xml(b'<gpx><trk><trkseg/></trk></gpx>'); self.assertEqual(r["trackpoints"],0); self.assertIsNone(r["elapsed_seconds"])
    def test_segments_not_connected(self):
        xml=b'<gpx><trk><trkseg><trkpt lat="0" lon="0"/><trkpt lat="0" lon="1"/></trkseg><trkseg><trkpt lat="40" lon="40"/><trkpt lat="40" lon="41"/></trkseg></trk></gpx>'
        r=summarize_xml(xml); self.assertEqual(r["segments"],2); self.assertLess(r["distance_km"],200)
    def test_invalid_xml_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid GPX XML"): summarize_xml(b'<gpx>')
    def test_missing_coordinates_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid coordinates"): summarize_xml(b'<gpx><trk><trkseg><trkpt lat="1"/></trkseg></trk></gpx>')
    def test_coordinate_range_rejected(self):
        with self.assertRaisesRegex(ValueError,"out of range"): summarize_xml(b'<gpx><trk><trkseg><trkpt lat="91" lon="0"/></trkseg></trk></gpx>')
    def test_dtd_rejected(self):
        with self.assertRaisesRegex(ValueError,"DTD"): summarize_xml(b'<!DOCTYPE gpx [<!ENTITY x "y">]><gpx/>')
    def test_timezone_required(self):
        with self.assertRaisesRegex(ValueError,"timezone"): summarize_xml(b'<gpx><trk><trkseg><trkpt lat="0" lon="0"><time>2026-01-01T00:00:00</time></trkpt></trkseg></trk></gpx>')
    def test_elevation_range_summary(self):
        xml=b'<gpx><trk><trkseg><trkpt lat="0" lon="0"><ele>-5</ele></trkpt><trkpt lat="0" lon="0"><ele>0</ele></trkpt></trkseg></trk></gpx>'
        r=summarize_xml(xml); self.assertEqual((r["elevation_min_m"],r["elevation_max_m"]),(-5.0,0.0))
    def test_coordinates_not_returned(self): self.assertNotIn("coordinates",summarize_xml(GPX.encode()))

if __name__=="__main__": unittest.main()
