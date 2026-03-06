# receiver_sse.py
from flask import Flask, request, Response, stream_with_context, jsonify
import os, time, json
from datetime import datetime

app = Flask(__name__)
outdir = os.path.expanduser("~/ciac/dashboard/data")
os.makedirs(outdir, exist_ok=True)
logfile = os.path.join(outdir, "sensor.log")

# keep your existing ingest endpoint (unchanged behavior)
@app.route("/ingest", methods=["POST"])
def ingest():
    payload = request.get_data(as_text=True).strip()
    if not payload:
        return "empty\n", 400
    with open(logfile, "a") as f:
        f.write(payload + "\n")
    print(f"{datetime.utcnow().isoformat()} INGESTED: {payload[:200]}")
    return "ok\n", 200

# allow simple CORS for testing so browser can connect from another port
@app.after_request
def add_cors_headers(resp):
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Cache-Control'] = 'no-cache'
    return resp

def tail_f_lines(path, last_n=200):
    """Yield the last_n lines from file, then follow new lines."""
    try:
        with open(path, "r") as f:
            # read last_n lines efficiently: seek from end
            try:
                f.seek(0, os.SEEK_END)
                file_size = f.tell()
                block_size = 4096
                blocks = []
                bytes_remaining = file_size
                while bytes_remaining > 0 and len(blocks) < 50:  # prevent pathological loops
                    read_size = min(block_size, bytes_remaining)
                    f.seek(bytes_remaining - read_size)
                    data = f.read(read_size)
                    blocks.append(data)
                    bytes_remaining -= read_size
                text = "".join(reversed(blocks))
            except OSError:
                f.seek(0)
                text = f.read()

            lines = text.splitlines()
            # send only the last_n existing lines
            for ln in lines[-last_n:]:
                yield ln

            # now follow: go to end and wait for new lines
            f.seek(0, os.SEEK_END)
            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.2)
                    continue
                yield line.rstrip("\n")
    except FileNotFoundError:
        # if file doesn't exist yet, wait for it
        while True:
            if os.path.exists(path):
                yield from tail_f_lines(path, last_n=last_n)
                return
            time.sleep(0.5)

@app.route('/stream')
def stream():
    """SSE endpoint that streams each newline from sensor.log as an 'data:' event.
       Sends the last 200 lines on connect, then pushes new lines as they arrive.
    """
    def generate():
        for raw_line in tail_f_lines(logfile, last_n=200):
            # ensure it's valid JSON (if not, wrap as {"raw": "..."} )
            try:
                obj = json.loads(raw_line)
            except Exception:
                obj = {"raw": raw_line}
            # add server receive timestamp if not present
            if "_recv_ts" not in obj:
                obj["_recv_ts"] = datetime.utcnow().isoformat()
            data = json.dumps(obj)
            yield f"data: {data}\n\n"
    return Response(stream_with_context(generate()), mimetype='text/event-stream')

if __name__ == "__main__":
    # run on whichever port you prefer (5001 used earlier)
    app.run(host="0.0.0.0", port=5001, threaded=True)
