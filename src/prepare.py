"""Rebuild the two replay inputs from the public Temmler (2020) workbook.
Mendeley Data V1, DOI 10.17632/mk4jhv3h7k.1. CC BY 4.0.
Only the six complete 14-setting sweeps are used. No optimizer reads the workbook.
"""
import csv
import hashlib
import re
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1] / 'data'
RAW = ROOT / 'AISI410.xlsx'
BANDS = ['0.625_1.25','1.25_2.5','2.5_5','5_10','10_20','20_40','40_80','80_160']
FEATURES = ['power_W','frequency_kHz','pulse_ns','spot_um','speed_mm_s','hatch_um','passes']


def save(name, columns, rows):
    with (ROOT/name).open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns)
        w.writerows(rows)


def spectra():
    assert hashlib.sha256(RAW.read_bytes()).hexdigest() == 'd9bccdec2c9531c1b3bf2acc4b60e91853c35f0ccb593b948f02379af06ab4e4'
    workbook = load_workbook(RAW, read_only=True, data_only=True)
    protocol, measurements = workbook.worksheets[:2]
    parameters, lookup, observations = {}, {}, {}
    # Six complete 14-power sweeps, all with the same speed and pulse setting.
    # Blanks inherit group constants only within a documented sweep.
    for r in protocol.iter_rows(min_row=21,max_row=104,values_only=True):
        field, code = r[1], str(r[3]).strip()
        assert code == f'{(field-1)//7+1}.{(field-1)%7+1}'
        values = [r[c] for c in (4,7,9,10,12,14,20)]
        if (field-1)%14 == 0:
            assert None not in values
            reference = values
        params = tuple(round(v if v is not None else b, 8) for v,b in zip(values,reference))
        assert params[1:] == tuple(reference[1:])
        assert params[2:] == (250,params[3],1000,25,1)
        parameters[field] = params
        lookup[code] = field
    assert len(parameters) == len(set(parameters.values())) == 84
    assert len({p[0] for p in parameters.values()}) == 14
    assert len({p[1:] for p in parameters.values()}) == 6
    duplicates = []
    for rownum,r in enumerate(measurements.iter_rows(min_row=3,values_only=True),3):
        match = re.fullmatch(r'\s*(\d+\.\d+)\s*-\s*(\d+)\s*',r[0])
        code, scan = match.groups()
        if code not in lookup:
            continue
        key = lookup[code],int(scan)
        band_values = [v if isinstance(v,(int,float)) else None for v in r[1:9]]
        if key in observations:
            prev = observations[key][2:]
            assert all(a==b or abs(a-b)<1e-8 for a,b in zip(prev,band_values))
            duplicates.append(key)
            continue
        observations[key] = [code,rownum]+band_values
    workbook.close()
    assert duplicates == [(81,m) for m in range(1,8)]
    assert len(observations) == 84*7
    save('candidates.csv',['field']+FEATURES,[[key,*params] for key,params in parameters.items()])
    save('hidden_wli.csv',['field','scan','source_code','source_row']+['Sa_'+v+'_um' for v in BANDS],
         [[*k,*v] for k,v in sorted(observations.items())])
    valid = sum(x[2+BANDS.index("5_10")] is not None for x in observations.values())
    assert valid == 558
    print(f'{len(parameters)} fields, {len(observations)} scan records, {valid} valid values at 5–10 µm')


if __name__ == '__main__':
    spectra()
