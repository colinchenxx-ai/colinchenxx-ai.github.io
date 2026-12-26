import unittest
import pandas as pd
from pm25report import config
from pm25report.analyze import classify_changes, weekly_report

class SeasonalThresholdTests(unittest.TestCase):
    def test_season_boundaries(self):
        self.assertEqual([config.change_threshold(m) for m in range(1,13)],
                         [2.81,2.81,2.89,2.89,2.89,3.95,3.95,3.95,5.71,5.71,5.71,2.81])
    def test_absolute_only_and_coverage(self):
        st=pd.DataFrame(dict(change=[3.0,-3.0,2.8,2.81,10.0,10.0,0.5,float("nan")],
                             change_pct=[.1,-.1,.99,1,1,1,5,0],
                             this_hours=[168,168,168,168,125,168,126,168],
                             prev_hours=[168,168,168,168,168,125,126,168]))
        self.assertEqual(list(classify_changes(st,pd.Timestamp("2026-12-21"))),
                         ["Increase","Decrease","Normal","Normal","Insufficient data","Insufficient data","Normal","Insufficient data"])
        self.assertEqual(list(classify_changes(st,pd.Timestamp("2026-09-21")))[:4],["Normal"]*4)
    def test_integration_weekly_report(self):
        end=pd.Timestamp("2026-12-21 15:00")
        hours=pd.date_range(end-pd.Timedelta(hours=335),end,freq="h")
        df=pd.DataFrame(dict(time=hours,ems_id="test",station="Test",lat=49.3,lon=-123.1,
                             value=[30.0]*168+[33.0]*168))
        r=weekly_report(df,end=end)
        self.assertEqual(r.stations.iloc[0]["status"],"Increase")
        self.assertEqual(r.stations.iloc[0]["change"],3)
        self.assertEqual(len(r.anomalies),1)
if __name__=="__main__": unittest.main()
