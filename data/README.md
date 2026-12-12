# Public measurements

[Home](../README.md) · [Study design](../docs/project.md) · [中文版](README.zh-CN.md)

Andre Temmler (2020). *Data for: Influence of pulse duration and pulse frequency on micro-roughness for laser micro polishing (LµP) of stainless steel AISI 410*. [Mendeley Data, V1](https://data.mendeley.com/datasets/mk4jhv3h7k/1). [DOI](https://doi.org/10.17632/mk4jhv3h7k.1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We selected six complete power sweeps from plate 130724-A1, checked duplicate rows, removed duplicate copies and reorganized the data into two CSV files. Scan speed is 1,000 mm/s, pulse duration is 250 ns, hatch spacing is 25 µm and each area received one pass.

| File | Contents | Use during replay |
|---|---|---|
| [candidates.csv](candidates.csv) | 84 processed areas, each identified by `field`, with the process settings | Select the 14 candidate powers for one frequency and spot diameter |
| [hidden_wli.csv](hidden_wli.csv) | 588 white-light interferometry scan records with eight spatial wavelength bands | The replay program returns a score only for a queried area. The policy has no access to this table |

The term *hidden* refers to the search protocol. Both files are public. Keep `source_code` and `source_row` for provenance and exclude them from model inputs.

## One measurement per query

1. Select the rows matching the queried `field`. Read the nonempty `Sa_5_10_um` values. The 5–10 µm range describes lateral wavelengths. Multiply the measured heights by 1,000 to express them in nm.
2. Record the number of valid scans, mean and sample standard deviation. Use the score defined in the [study design](../docs/project.md).
3. Charge one trial for that processed area. Each area has 3–7 usable readings, with 558 in total. The readings describe spatial variation and measurement error within a single area. Independent process repeats would require new specimens.

## Optional source check

To rebuild both inputs, download the V1 workbook as `data/AISI410.xlsx` and run `python src/prepare.py` from the repository root. This overwrites both CSV files. The [extraction script](../src/prepare.py) checks the file digest and verifies the repeated seven rows for source area 12.4 before keeping one copy. The workbook is excluded from Git.
