"""Parse district poverty rates from the text of 'Poverty Map of Bangladesh 2022' (BBS/WB/WFP), Annex 1.

Each district row looks like:
  Barguna District   992721   Moderate (Q3)   19.8   2.9   Low   24.4   2.5
-> district, population (2022), quintile label, HCR 2022 (upper poverty line, %), SE 2022,
   2010 category, HCR 2010, SE 2010.
"""
import re, sys, csv

BODY = (r"\s+(?P<pop>\d{5,9})\s+"
    r"(?P<q22>[A-Za-z ]+?(?:\(Q\d\))?)\s+(?P<hcr22>\d+\.\d)\s+(?P<se22>\d+\.\d)\s+"
    r"(?P<q10>[A-Za-z ]+?(?:\(Q\d\))?)\s+(?P<hcr10>\d+\.\d)\s+(?P<se10>\d+\.\d)\s*$")
ROW = re.compile(r"^\s*(?P<name>[A-Z][A-Za-z' .-]+?) District" + BODY)
# long names wrap: "Brahmanbaria   3227902 ..." followed by a line holding only "District"
ROW_WRAPPED = re.compile(r"^\s*(?P<name>[A-Z][A-Za-z' .-]+?)" + BODY)

def parse(path):
    rows = {}
    in_annex1 = False
    prev = ""
    for line in open(path, encoding="utf-8"):
        candidate = None
        if "UPAZILA LEVEL POVERTY RATES OF 2022" in line.upper():
            in_annex1 = True
        if "ANNEX 2" in line.upper() and "EXTREME" in line.upper():
            in_annex1 = False
        if not in_annex1:
            prev = line; continue
        m = ROW.match(line)
        if not m and line.strip() == "District":
            m = ROW_WRAPPED.match(prev)
        prev = line
        if m:
            d = m.groupdict()
            name = " ".join(d["name"].split())
            rows[name] = {
                "district": name,
                "population_2022": int(d["pop"]),
                "poverty_quintile_2022": " ".join(d["q22"].split()),
                "poverty_hcr_2022": float(d["hcr22"]),
                "poverty_se_2022": float(d["se22"]),
                "poverty_hcr_2010": float(d["hcr10"]),
            }
    return list(rows.values())

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    rows = parse(src)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(len(rows), "districts ->", out)
