import glob, os, csv, numpy as np, pandas as pd
BASE=os.path.expanduser("~/ALL_PARL"); W=36
def slope(x,y,minn=200):
    m=np.isfinite(x)&np.isfinite(y)
    return np.polyfit(x[m],y[m],1)[0] if m.sum()>=minn else np.nan
rows=[]
for f in sorted(glob.glob(BASE+"/results/*/ntr_h50.tsv.gz")):
    cc=f.split("/")[-2]
    d=pd.read_csv(f,sep="\t",usecols=["ID",f"N{W}",f"T{W}",f"R{W}"])
    meta=pd.read_csv(BASE+f"/corpora/{cc}/speeches.tsv.gz",sep="\t",
        usecols=["ID","Date","Speaker_role","Party_status","Speaker_gender"],
        dtype=str,quoting=csv.QUOTE_NONE)
    d=d.merge(meta,on="ID",how="left")
    d["House"]=(d["ID"].str.replace(r"\.u\d+$","",regex=True)
        .str.replace(r"^ParlaMint-[A-Z-]+_","",regex=True).str.replace(r"[0-9-]+","",regex=True))
    d=d[d["House"]==d["House"].value_counts().idxmax()]
    d["year"]=pd.to_datetime(d["Date"],errors="coerce").dt.year
    rec=dict(cc=cc,n=len(d),y0=int(d["year"].min()),y1=int(d["year"].max()),
             gamma_h=slope(d[f"N{W}"].to_numpy(),d[f"R{W}"].to_numpy()),
             corr_NT=d[f"N{W}"].corr(d[f"T{W}"]))
    reg=d[d["Speaker_role"]!="Chairperson"].copy()
    reg["zN"]=reg.groupby("year")[f"N{W}"].transform(lambda x:(x-x.mean())/(x.std() or 1))
    st=reg.groupby("Party_status")["zN"].mean()
    for k,t in (("Coalition","gov"),("Opposition","opp")):
        if k in st.index: rec["zN_"+t]=st[k]
    if "zN_opp" in rec and "zN_gov" in rec: rec["opp_gov"]=rec["zN_opp"]-rec["zN_gov"]
    g=reg.groupby("Speaker_gender")["zN"].mean()
    if "F" in g.index and "M" in g.index: rec["F_M"]=g["F"]-g["M"]
    rows.append(rec)
t=pd.DataFrame(rows).sort_values("gamma_h",ascending=False)
t.to_csv(BASE+"/results/cross_country/gamma_harmonized.tsv",sep="\t",index=False)
print(t.round(3).to_string(index=False))
