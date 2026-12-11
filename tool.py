# Created and owned by Shoukhin.
"""Analyze aggregate throughput from completed transfer intervals."""
import argparse
import json

def uint(value,low=0):
    if type(value) is not int or not low<=value<=2**63-1:
        raise ValueError("integer outside supported range")
    return value

def rate(n,ns):
    return n*8*10**9//ns

def audit(data):
    if not isinstance(data,dict):raise ValueError("object required")
    streams=data.get("streams")
    if not isinstance(streams,list) or not 1<=len(streams)<=100000:
        raise ValueError("invalid stream inventory")
    seen=set();events={};rows=[];total=0;stream_time=0
    for s in streams:
        if not isinstance(s,dict):raise ValueError("stream object required")
        name=s.get("id")
        if not isinstance(name,str) or not name.strip() or len(name)>128 or name in seen:
            raise ValueError("invalid or duplicate stream ID")
        seen.add(name)
        a=uint(s.get("start_ns"));b=uint(s.get("end_ns"));n=uint(s.get("bytes"))
        if b<=a:raise ValueError("end must exceed start")
        total+=n;stream_time+=b-a
        events[a]=events.get(a,0)+1;events[b]=events.get(b,0)-1
        rows.append({"id":name,"duration_ns":b-a,"bytes":n,"payload_bps":rate(n,b-a)})
    times=sorted(events)
    active=peak=occupied=0;last=times[0]
    for t in times:
        if active:occupied+=t-last
        active+=events[t];peak=max(peak,active)
        last=t
    span=times[-1]-times[0]
    assert active==0 and occupied>0
    return {"stream_count":len(rows),"total_bytes":total,"wall_span_ns":span,
            "active_interval_ns":occupied,"idle_interval_ns":span-occupied,
            "wall_span_payload_bps":rate(total,span),"active_interval_payload_bps":rate(total,occupied),
            "peak_concurrency":peak,"mean_concurrency_over_span":stream_time/span,
            "streams":sorted(rows,key=lambda x:x["id"])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:data=json.load(f)
        print(json.dumps(audit(data),indent=2,allow_nan=False))
    except (OSError,ValueError):p.error("invalid transfer interval inventory")
if __name__=="__main__":main()
