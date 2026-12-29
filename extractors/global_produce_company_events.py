"""Mission news archive and SEC broad produce-peer financial context."""
import xml.etree.ElementTree as ET
import pandas as pd
from import_utils import _ensure_utils_import
from mission_produce_financials import parse_facts, release_get, RSS
from produce_sources.common import get,publish
PEER='https://data.sec.gov/api/xbrl/companyfacts/CIK0001047340.json'


def run():
    payload=get(PEER).json()
    peer=parse_facts(payload)
    peer['SOURCE']=PEER;peer['COMPANY']=payload['entityName'];peer['CIK']=str(payload['cik'])
    events=pd.DataFrame([{'DATE':pd.Timestamp(item.findtext('pubDate')).strftime('%Y-%m-%d'),
        'TITLE':item.findtext('title'),'URL':item.findtext('link'),'EVENT_COUNT':1,'SOURCE':RSS}
        for item in ET.fromstring(release_get(RSS)).findall('.//item')])
    return (publish(peer,'GLOBAL_PRODUCE_PEER_FINANCIALS',keys=['DATE','START_DATE','PERIOD_TYPE','METRIC','CIK','UNIT'],numeric=['VALUE'],source=PEER,
        note='SEC CIK1047340 (formerly Fresh Del Monte Produce, current filer name retained). Consolidated broad produce/food peer, not a pure avocado competitor or segment margin.'),
        publish(events,'MISSION_PRODUCE_EVENTS',keys=['DATE','URL'],numeric=['EVENT_COUNT'],source=RSS,
        note='Recent official RSS backfill; future runs archive newly released company events. Financial targets, guidance and earnings announcements are events, not reported actuals.'))

if __name__=='__main__':run()
