# Parallel Stream Throughput Audit

Created and owned by Shoukhin.

Audit aggregate transfer throughput and concurrency from timestamped per-stream byte counts without double-counting elapsed time.

## Usage

Python 3.10+; standard library only. Save this synthetic input as input.json:

```json
{
  "streams": [
    {
      "id": "stream-a",
      "start_ns": 0,
      "end_ns": 1000000000,
      "bytes": 1000000
    },
    {
      "id": "stream-b",
      "start_ns": 500000000,
      "end_ns": 1500000000,
      "bytes": 2000000
    }
  ]
}
```

```sh
python tool.py input.json
python -m unittest -v
```

Rates use integer floor in bits per second. Intervals are half-open; simultaneous end/start times do not artificially increase concurrency. All timestamps must use the same monotonic clock and unit. The wall span includes gaps; the active interval is their union.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | A nonempty array of stream IDs, integer start/end timestamps in nanoseconds on one clock, and nonnegative payload byte counts. |
| Output | Wall-span and active-time payload rates, per-stream rates, total bytes, peak simultaneous streams and average concurrency. |
| Limitations | Offline arithmetic on completed stream intervals. Rates assume the byte counts represent distinct transferred payload; duplicate application data, retransmissions, shared bottlenecks, actual instantaneous rates and clock uncertainty are not measured. Active time includes any time with at least one stream open, not verified active transmission. |

Use synthetic or authorized inputs. Read the source and examples before integrating. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#Speedtest #Multistream #Throughput #Bandwidth #NetworkPerformance #Python #UnlimitedbdLabs #Automation #OpenSource #OfflineTools

## License
MIT. See LICENSE.
