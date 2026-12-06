"""One-time preparation of 2025 BTS Reporting Carrier data for the dashboard.

Input: EITHER 'BTS 2025 Data.zip' containing the 12 original monthly BTS CSV
       files, OR a folder named 'raw_data' holding the same 12 CSV files
       (e.g. JAN_2025.csv ... DEC_2025.csv), placed next to this script.
Outputs (one file per month, 01-12):
  data/cube_parts/cube_MM.csv.gz        exact grouped counts and sums
  data/cube_parts/metadata_MM.json      per-month check totals
  data/sample_parts/sample_MM.csv.gz    2.5% sample for the box plot
  data/aircraft_parts/aircraft_MM.csv.gz  flights of the example aircraft
  data/lookup.json, data/metadata.json  filter lists and yearly totals

The flight_cube contains exact grouped counts and sums; only the boxplot and
aircraft drill-down use labeled illustrative subsets of real BTS flight rows.
"""
from __future__ import annotations
import json
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / 'BTS 2025 Data.zip'
RAW_DIR = ROOT / 'raw_data'
OUT = ROOT / 'data'
OUT.mkdir(exist_ok=True)
CHUNK_SIZE = 140_000
CAUSE_COLS = ['CARRIER_DELAY','WEATHER_DELAY','NAS_DELAY','SECURITY_DELAY','LATE_AIRCRAFT_DELAY']
CUBE_KEYS = ['MONTH','OP_UNIQUE_CARRIER','ORIGIN','DEST','DAY_OF_WEEK','DEPARTURE_WINDOW']
CUBE_COLS = ['flights','eligible','late15','late60','cancelled','diverted','severe60',
             'sum_arr_delay','sum_pos_arr_delay','sum_dep_delay','dep_delay_count',
             'cancel_A','cancel_B','cancel_C','cancel_D',
             'delay_under15','delay_15_59','delay_60_119','delay_120_239','delay_240plus',
             'recovery_sum','recovery_count'] + [c.lower() for c in CAUSE_COLS]
USE = ['MONTH','FL_DATE','DAY_OF_WEEK','OP_UNIQUE_CARRIER','ORIGIN','DEST',
       'TAIL_NUM','OP_CARRIER_FL_NUM','CRS_DEP_TIME','CRS_ARR_TIME',
       'DEP_TIME','ARR_TIME','DEP_DELAY','ARR_DELAY', 'CANCELLED',
       'CANCELLATION_CODE','DIVERTED'] + CAUSE_COLS
WINDOWS = ['00:00–03:59','04:00–07:59','08:00–11:59','12:00–15:59','16:00–19:59','20:00–23:59']


def parse_flight_date(values):
    """Return FL_DATE as YYYY-MM-DD text.

    BTS files are not consistent: most months write '1/6/2025 12:00:00 AM',
    but June 2025 writes '6/2/2025 0:00'. Try each known format in turn and
    stop with an error if any date is still unreadable, instead of silently
    dropping it.
    """
    text = values.astype('string').str.strip()
    parsed = pd.to_datetime(text, format='%m/%d/%Y %I:%M:%S %p', errors='coerce')
    for fmt in ('%m/%d/%Y %H:%M', '%m/%d/%Y', '%Y-%m-%d'):
        todo = parsed.isna() & text.notna()
        if not todo.any():
            break
        parsed[todo] = pd.to_datetime(text[todo], format=fmt, errors='coerce')
    bad = parsed.isna() & text.notna()
    if bad.any():
        raise ValueError(f'Unreadable FL_DATE values, e.g. {text[bad].iloc[0]!r}')
    return parsed.dt.strftime('%Y-%m-%d')


class FolderSource:
    """Lets a plain folder of CSV files stand in for the ZIP archive."""
    def __init__(self, folder):
        self.folder = Path(folder)
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        return False
    def namelist(self):
        return [p.name for p in self.folder.iterdir() if p.is_file()]
    def open(self, name):
        return open(self.folder / name, 'rb')


def pick_example_tails(zip_obj, names):
    # Small preliminary scan of raw January for varied carriers. Includes the
    # exact aircraft highlighted in the group's original project proposal.
    counts = defaultdict(lambda: defaultdict(int))
    name = next((n for n in names if Path(n).name.upper().startswith('JAN')), names[0])
    with zip_obj.open(name) as fh:
        for ch in pd.read_csv(fh, usecols=['OP_UNIQUE_CARRIER','TAIL_NUM'], chunksize=170_000):
            counts_chunk = ch.dropna().groupby(['OP_UNIQUE_CARRIER','TAIL_NUM']).size()
            for (carrier,tail), v in counts_chunk.items():
                counts[str(carrier)][str(tail)] += int(v)
    chosen = {'N304SY'}
    for carrier, tails in counts.items():
        chosen.update(t for t,_ in sorted(tails.items(), key=lambda e: -e[1])[:7])
    print(f'Selected {len(chosen)} representative aircraft registrations')
    return chosen


def prep_chunk(d):
    for c in ['MONTH','DAY_OF_WEEK','CRS_DEP_TIME','CRS_ARR_TIME','DEP_TIME','ARR_TIME',
              'DEP_DELAY','ARR_DELAY','CANCELLED','DIVERTED'] + CAUSE_COLS:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    for c in ['OP_UNIQUE_CARRIER','ORIGIN','DEST','TAIL_NUM','CANCELLATION_CODE']:
        d[c] = d[c].astype('string').str.strip().str.upper()
    hrs = (d['CRS_DEP_TIME'] // 100).where(d['CRS_DEP_TIME'] != 2400,0)
    mins = d['CRS_DEP_TIME'] % 100
    valid = hrs.between(0,23) & mins.between(0,59)
    win = (hrs.where(valid) // 4).map({i:v for i,v in enumerate(WINDOWS)})
    d['DEPARTURE_WINDOW'] = win
    cancel = d.CANCELLED.eq(1)
    divert = d.DIVERTED.eq(1)
    eligible = ~cancel & ~divert & d.ARR_DELAY.notna()
    depok = eligible & d.DEP_DELAY.notna()
    d['flights'] = np.int32(1)
    d['eligible'] = eligible.astype('int32')
    d['late15'] = (eligible & d.ARR_DELAY.ge(15)).astype('int32')
    d['late60'] = (eligible & d.ARR_DELAY.ge(60)).astype('int32')
    d['cancelled'] = cancel.astype('int32')
    d['diverted'] = divert.astype('int32')
    d['severe60'] = (cancel | divert | (eligible & d.ARR_DELAY.ge(60))).astype('int32')
    d['sum_arr_delay'] = d.ARR_DELAY.where(eligible,0).fillna(0).astype('float32')
    d['sum_pos_arr_delay'] = d.ARR_DELAY.where(eligible,0).clip(lower=0).fillna(0).astype('float32')
    d['sum_dep_delay'] = d.DEP_DELAY.where(depok,0).fillna(0).astype('float32')
    d['dep_delay_count'] = depok.astype('int32')
    for k in 'ABCD':
        d[f'cancel_{k}'] = (cancel & d.CANCELLATION_CODE.eq(k)).astype('int32')
    bands = [(-np.inf,15,'delay_under15'),(15,60,'delay_15_59'),(60,120,'delay_60_119'),
             (120,240,'delay_120_239'),(240,np.inf,'delay_240plus')]
    for low, high, name in bands:
        d[name] = (eligible & d.ARR_DELAY.ge(low) & d.ARR_DELAY.lt(high)).astype('int32')
    # Mean recovery calculated for flights departing >=15 minutes late.
    rec = depok & d.DEP_DELAY.ge(15)
    d['recovery_sum'] = (d.DEP_DELAY-d.ARR_DELAY).where(rec,0).fillna(0).astype('float32')
    d['recovery_count'] = rec.astype('int32')
    for c in CAUSE_COLS:
        d[c.lower()] = d[c].fillna(0).astype('float32')
    return d


def main():
    if RAW_DIR.is_dir():
        source = FolderSource(RAW_DIR)
    elif INPUT.exists():
        source = ZipFile(INPUT)
    else:
        raise SystemExit(f'Place BTS 2025 Data.zip, or a raw_data folder with the 12 monthly CSVs, in {ROOT} and rerun.')
    (OUT/'cube_parts').mkdir(exist_ok=True)
    (OUT/'sample_parts').mkdir(exist_ok=True)
    (OUT/'aircraft_parts').mkdir(exist_ok=True)
    month_from_abbrev = {m[:3].upper(): i for i,m in enumerate(
        ['January','February','March','April','May','June','July','August',
         'September','October','November','December'],1)}
    with source as z:
        names = sorted(n for n in z.namelist() if n.lower().endswith('.csv'))
        if len(names)!=12: raise ValueError(f'Expected 12 monthly CSV files, found {len(names)}')
        tails=pick_example_tails(z,names)
        for file_no,name in enumerate(names,1):
            m = month_from_abbrev[Path(name).name[:3].upper()]
            target = OUT/'cube_parts'/f'cube_{m:02d}.csv.gz'
            sm = OUT/'sample_parts'/f'sample_{m:02d}.csv.gz'
            ac = OUT/'aircraft_parts'/f'aircraft_{m:02d}.csv.gz'
            meta_out = OUT/'cube_parts'/f'metadata_{m:02d}.json'
            if all(x.exists() for x in [target,sm,ac,meta_out]):
                print(f'[{file_no}/12] Already prepared {name}',flush=True)
                continue
            print(f'[{file_no}/12] Preparing {name}',flush=True)
            with z.open(name) as fh:
                d=pd.read_csv(fh,usecols=lambda c:c in USE,low_memory=False)
            d=prep_chunk(d)
            monthly_group = d.groupby(CUBE_KEYS,dropna=False,observed=True,sort=False)[CUBE_COLS].sum().reset_index()
            for c in CUBE_COLS:
                monthly_group[c]=monthly_group[c].fillna(0)
            monthly_group.to_csv(target,index=False,compression={'method':'gzip','compresslevel':4})
            sample = d.loc[d.eligible.eq(1)].sample(frac=.025,random_state=1337+m*100)
            sample[['MONTH','OP_UNIQUE_CARRIER','ORIGIN','DEST','DEPARTURE_WINDOW',
                    'ARR_DELAY','DEP_DELAY']].to_csv(sm,index=False,compression='gzip')
            subset=d[d.TAIL_NUM.isin(tails)]
            keep=['FL_DATE','TAIL_NUM','OP_UNIQUE_CARRIER','OP_CARRIER_FL_NUM',
                  'ORIGIN','DEST','CRS_DEP_TIME','CRS_ARR_TIME',
                  'DEP_TIME','ARR_TIME','DEP_DELAY','ARR_DELAY','CANCELLED','DIVERTED',
                  'DEPARTURE_WINDOW']
            subset=subset[keep].copy()
            subset['FL_DATE']=parse_flight_date(subset['FL_DATE'])
            subset=subset.drop_duplicates(subset=['FL_DATE','TAIL_NUM','OP_CARRIER_FL_NUM',
                                                  'ORIGIN','DEST','CRS_DEP_TIME'])
            subset.to_csv(ac,index=False,compression='gzip')
            meta={'month':m,'source_member':name,'raw_flights':int(len(d)),
                  'cube_rows':int(len(monthly_group)), 'sample_rows':int(len(sample)),
                  'aircraft_example_rows':int(len(subset)),'late15':int(d.late15.sum()),
                  'eligible':int(d.eligible.sum()),'cancelled':int(d.cancelled.sum()),
                  'diverted':int(d.diverted.sum()),'severe60':int(d.severe60.sum())}
            meta_out.write_text(json.dumps(meta,indent=2))
            print('  ',meta,flush=True)
            del d,monthly_group,sample,subset
    metas=[json.loads(p.read_text()) for p in (OUT/'cube_parts').glob('metadata_*.json')]
    if len(metas)!=12: raise RuntimeError(f'Only {len(metas)} months prepared.')
    totals={'source':'BTS 2025 reporting carrier on-time data; user-provided files',
            'months':12,'raw_flights':sum(m['raw_flights'] for m in metas),
            'cube_rows':sum(m['cube_rows'] for m in metas),
            'sample_rows':sum(m['sample_rows'] for m in metas),
            'aircraft_example_rows':sum(m['aircraft_example_rows'] for m in metas),
            'late15':sum(m['late15'] for m in metas),
            'eligible':sum(m['eligible'] for m in metas),
            'cancelled':sum(m['cancelled'] for m in metas),
            'diverted':sum(m['diverted'] for m in metas),
            'severe60':sum(m['severe60'] for m in metas)}
    # Small lookup file keeps sidebar startup fast; raw CSVs not needed at runtime.
    unique={'airlines':set(),'origin':set(),'dest':set()}
    for i in range(1,13):
        d=pd.read_csv(OUT/'cube_parts'/f'cube_{i:02d}.csv.gz',
                      usecols=['OP_UNIQUE_CARRIER','ORIGIN','DEST'])
        unique['airlines'].update(d.OP_UNIQUE_CARRIER.dropna().unique())
        unique['origin'].update(d.ORIGIN.dropna().unique())
        unique['dest'].update(d.DEST.dropna().unique())
    (OUT/'lookup.json').write_text(json.dumps({k:sorted(v) for k,v in unique.items()},indent=2))
    (OUT/'metadata.json').write_text(json.dumps(totals,indent=2))
    print('DONE',json.dumps(totals,indent=2))

if __name__=='__main__': main()
