import glob, os, numpy as np, pandas as pd
BASE=os.path.expanduser("~/ALL_PARL")
rows=[]
for f in sorted(glob.glob(BASE+"/corpora/*/documents.txt")):
    cc=f.split("/")[-2]
    if cc.endswith(".v1"): continue
    if not os.path.exists(BASE+f"/results/{cc}/ntr.tsv.gz"): continue
    lens=[]; dates=[]
    with open(f) as fh:
        for i,line in enumerate(fh):
            p=line.split(" ",2)
            lens.append(int(p[1]))
    dfp=BASE+f"/corpora/{cc}/speech_dates.txt"
    nday=np.nan
    if os.path.exists(dfp):
        d=pd.read_csv(dfp,header=None,names=["d"])
        nday=len(d)/d["d"].nunique()
    rows.append(dict(cc=cc,n=len(lens),mean_len=np.mean(lens),med_len=np.median(lens),
                     frac_short=np.mean(np.array(lens)<20),speeches_per_day=nday))
t=pd.DataFrame(rows)
g=pd.read_csv(BASE+"/results/cross_country/gamma_table.tsv",sep="\t")[["cc","gamma_conv","corr_NT"]]
m=t.merge(g,on="cc")
print(m.round(3).to_string(index=False))
print()
print("corr(gamma, mean_len) =", round(m["gamma_conv"].corr(m["mean_len"]),3))
print("corr(gamma, frac_short) =", round(m["gamma_conv"].corr(m["frac_short"]),3))
print("corr(gamma, speeches_per_day) =", round(m["gamma_conv"].corr(m["speeches_per_day"]),3))
print("corr(gamma, corr_NT) =", round(m["gamma_conv"].corr(m["corr_NT"]),3))
