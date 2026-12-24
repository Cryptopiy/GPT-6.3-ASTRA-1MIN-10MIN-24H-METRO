"""Summarise recorded frame times of the Zaton window, preserving the warmup.
Run from the root with a profile directory or a QA folder name as argument.
This does not attempt to estimate monitor refresh or displayed frames.
"""
from pathlib import Path
import sys,csv,math,json,statistics,argparse,collections
root=Path(__file__).resolve().parents[1]
def percentile(items,p):
    return items[round(p*(len(items)-1))] if items else 0
def stats(rows):
    t=sorted(float(r["milliseconds"]) for r in rows if int(r["warmup"])==0)
    warm=sorted(float(r["milliseconds"]) for r in rows if int(r["warmup"])>0)
    if not t:return dict(frames=0,warmup_frames=len(warm))
    d=statistics.median([int(r["draws"]) for r in rows if not int(r["warmup"])])
    return dict(frames=len(t),mean_fps=round(len(t)*1000/sum(t),2),median_ms=percentile(t,.5),
        p95_ms=percentile(t,.95),p99_ms=percentile(t,.99),p999_ms=percentile(t,.999),maximum_ms=t[-1],
        over_60hz=sum(v>1000/60 for v in t),over_30hz=sum(v>1000/30 for v in t),
        warmup_frames=len(warm),warmup_max_ms=max(warm,default=0),draws_median=int(d))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("profiles",nargs="+")
    parser.add_argument("--save",action="store_true")
    parser.add_argument("--whole",action="store_true")
    args=parser.parse_args()
    for key in args.profiles:
        folder=root/"QA"/key
        with (folder/"frametimes.csv").open("rt",encoding="utf-8-sig",newline="") as stream:
            rows=list(csv.DictReader(stream))
        groups=collections.defaultdict(list)
        for row in rows:groups[row["view"]].append(row)
        result={k:stats(group) for k,group in groups.items()}
        result["all"]=stats(rows)
        print(key)
        for view,item in result.items():
            if args.whole and view!="all":continue
            if item.get("frames",0)==0:continue
            print(f"{view:16s} {item['frames']:>5}  {item['mean_fps']:>7.2f} fps   p99 {item['p99_ms']:>7.3f} ms  peak {item['maximum_ms']:>8.3f} ms  over {item['over_60hz']:<4}  draws {item['draws_median']:>6} warm {item['warmup_max_ms']:>7.2f} ms")
        if args.save:
            path=folder/"timings.json"
            path.write_text(json.dumps(result,indent=2)+"\n","utf8")
if __name__=="__main__":main()
