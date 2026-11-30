"""Scene data for the 60 system design / architecture pages.

N(id, type, x, y, label, sub)        a component (types: see SHAPES in viz/assets/engine.js)
S(title, subtitle, text, p=[...], st={...})
   p:  packets  (from, to, label[, tone])
   st: node state (status, badge) — status: ok, down, hot, new, dim, hidden, active
State accumulates from step 1 to the current step.
"""


def N(i, t, x, y, label, sub=""):
    return [i, t, x, y, label, sub]


def S(t, s, x, p=None, st=None):
    return {"t": t, "s": s, "x": x, "p": p or [], "st": st or {}}


SCENES = {}

# ---------------- Week 1 ----------------
SCENES[(1, 1)] = dict(
    nodes=[N("u", "user", 0, 2, "Users"), N("lb", "lb", 3, 2, "Load balancer"),
           N("s1", "server", 6, 0, "App 1", "2 vCPU"), N("s2", "server", 6, 2, "App 2"), N("s3", "server", 6, 4, "App 3")],
    links=[["u", "lb"], ["lb", "s1"], ["lb", "s2"], ["lb", "s3"]],
    steps=[
        S("One server", "Traffic goes to one machine", "All requests reach App 1. CPU is near its limit.",
          [("u", "lb", "GET /"), ("lb", "s1", "GET /")], {"s1": ("hot", "CPU 92%"), "s2": ("hidden",), "s3": ("hidden",)}),
        S("Scale vertically", "Make the machine bigger", "We move App 1 to a larger instance. It works, but there is a ceiling, and App 1 is still a single point of failure.",
          [("u", "lb", "GET /"), ("lb", "s1", "GET /")], {"s1": ("ok", "16 vCPU")}),
        S("Single point of failure", "The big server fails", "One machine fails and the whole service is down.",
          [("u", "lb", "GET /"), ("lb", "s1", "✕", "down")], {"s1": ("down", "DOWN")}),
        S("Scale horizontally", "Add more machines", "Three smaller stateless servers sit behind the load balancer. The load is shared.",
          [("u", "lb", "req"), ("lb", "s1", "req 1"), ("lb", "s2", "req 2"), ("lb", "s3", "req 3")],
          {"s1": ("ok", "35%"), "s2": ("ok", "33%"), "s3": ("ok", "32%")}),
        S("Survive a failure", "One node fails, service stays up", "The load balancer health check removes App 2. The other two take the traffic. Auto scaling adds a new node.",
          [("lb", "s1", "req"), ("lb", "s3", "req")], {"s2": ("down", "unhealthy"), "s1": ("hot", "52%"), "s3": ("hot", "51%")}),
    ])

SCENES[(1, 2)] = dict(
    nodes=[N("c", "client", 0, 2, "Client"), N("lb", "lb", 3, 2, "Load balancer"), N("a", "server", 6, 0, "App A"),
           N("b", "server", 6, 4, "App B"), N("r", "cache", 9, 2, "Session store", "Redis")],
    links=[["c", "lb"], ["lb", "a"], ["lb", "b"], ["a", "r"], ["b", "r"]],
    steps=[
        S("Login", "Request 1 goes to App A", "The user logs in. App A writes the session to the shared store, not to its own memory.",
          [("c", "lb", "POST /login"), ("lb", "a", "login"), ("a", "r", "SET sess:42")], {"r": ("ok", "sess:42")}),
        S("Next request", "Request 2 goes to App B", "The load balancer sends the next request to App B. App B reads the same session.",
          [("c", "lb", "GET /cart"), ("lb", "b", "GET /cart"), ("b", "r", "GET sess:42"), ("r", "b", "user 42")]),
        S("Instance dies", "App A is replaced", "App A fails. Nothing is lost, because no session was in App A's memory.",
          [("c", "lb", "GET /orders"), ("lb", "b", "GET /orders")], {"a": ("down", "terminated")}),
        S("Scale freely", "New instances join", "A new instance starts and can serve any user at once.",
          [("lb", "a", "GET /"), ("a", "r", "GET sess:42")], {"a": ("new", "new instance")}),
    ])

SCENES[(2, 1)] = dict(
    nodes=[N("c", "client", 0, 2, "Clients"), N("lb", "lb", 3, 2, "Load balancer"), N("a", "server", 6, 0, "A", "fast"),
           N("b", "server", 6, 2, "B", "slow req"), N("d", "server", 6, 4, "C", "fast")],
    links=[["c", "lb"], ["lb", "a"], ["lb", "b"], ["lb", "d"]],
    steps=[
        S("Round robin", "Each server in turn", "Requests go A → B → C → A. Simple and fair when requests are similar.",
          [("lb", "a", "1"), ("lb", "b", "2"), ("lb", "d", "3")]),
        S("Uneven work", "B is stuck on a slow request", "Round robin still sends B its share, so requests queue behind the slow one.",
          [("lb", "a", "4"), ("lb", "b", "5"), ("lb", "d", "6")], {"b": ("hot", "queue 5")}),
        S("Least connections", "Send to the least busy server", "The balancer counts open requests and skips B until it catches up.",
          [("lb", "a", "7"), ("lb", "d", "8"), ("lb", "a", "9")], {"b": ("hot", "busy"), "a": ("ok", "2 open"), "d": ("ok", "1 open")}),
        S("Hash by key", "Same user, same server", "Consistent hashing on the user ID keeps a user on one server, which helps local caches.",
          [("c", "lb", "user 7"), ("lb", "d", "user 7"), ("c", "lb", "user 7"), ("lb", "d", "user 7")], {"b": ("ok", ""), "d": ("active", "user 7")}),
    ])

SCENES[(2, 2)] = dict(
    nodes=[N("app", "server", 0, 2, "App"), N("ca", "cache", 4, 0, "Cache"), N("db", "db", 4, 4, "Database")],
    links=[["app", "ca"], ["app", "db"]],
    steps=[
        S("Cache miss", "Cache-aside read", "The app asks the cache first. The key is not there.",
          [("app", "ca", "GET p:9"), ("ca", "app", "miss", "down")], {"ca": ("down", "miss")}),
        S("Read the database", "Then fill the cache", "The app reads the DB and writes the value to the cache with a TTL.",
          [("app", "db", "SELECT"), ("db", "app", "row"), ("app", "ca", "SET p:9 TTL 300")], {"ca": ("ok", "p:9")}),
        S("Cache hit", "Fast path", "The next read is served from memory in about 1 ms.",
          [("app", "ca", "GET p:9"), ("ca", "app", "hit", "ok")], {"ca": ("ok", "hit")}),
        S("Update", "Write the DB, delete the key", "On update, write the DB and delete the cache key, so the next read gets fresh data.",
          [("app", "db", "UPDATE"), ("app", "ca", "DEL p:9", "hot")], {"ca": ("hot", "invalidated")}),
        S("Write-through (other choice)", "Write both together", "Write-through updates the cache and the DB in one path. Reads are always fresh, writes are slower.",
          [("app", "ca", "SET"), ("ca", "db", "write")], {"ca": ("ok", "fresh")}),
    ])

SCENES[(3, 1)] = dict(
    nodes=[N("u1", "user", 0, 0, "User", "Pune"), N("u2", "user", 0, 4, "User", "Mumbai"), N("e", "cdn", 3, 2, "Edge", "CDN PoP"),
           N("o", "server", 7, 2, "Origin", "us-east-1"), N("s3", "storage", 7, 5, "S3 assets")],
    links=[["u1", "e"], ["u2", "e"], ["e", "o"], ["e", "s3"]],
    steps=[
        S("First request", "Edge cache miss", "The edge does not have app.4f2a.js, so it fetches it from the origin bucket.",
          [("u1", "e", "GET app.4f2a.js"), ("e", "s3", "fetch"), ("s3", "e", "200"), ("e", "u1", "200")], {"e": ("hot", "MISS")}),
        S("Next users", "Edge cache hit", "Other users near the same edge get the file from cache. No trip to the origin.",
          [("u2", "e", "GET app.4f2a.js"), ("e", "u2", "200 HIT", "ok")], {"e": ("ok", "HIT")}),
        S("Dynamic request", "Pass through to origin", "Personal data is not cached. The edge forwards it to the origin.",
          [("u1", "e", "GET /api/me"), ("e", "o", "forward"), ("o", "e", "200"), ("e", "u1", "200")]),
        S("Deploy", "Versioned file names", "A new deploy uses app.9c1b.js. No invalidation is needed: the old file stays valid.",
          [("u1", "e", "GET app.9c1b.js"), ("e", "s3", "fetch")], {"e": ("new", "new version")}),
    ])

SCENES[(3, 2)] = dict(
    nodes=[N("u", "user", 0, 2, "User", "India"), N("dns", "service", 3, 2, "Route 53"), N("r1", "cloud", 7, 0, "ap-south-1"),
           N("r2", "cloud", 7, 4, "us-east-1")],
    links=[["u", "dns"], ["dns", "r1"], ["dns", "r2"]],
    steps=[
        S("Latency routing", "DNS picks the closest region", "Route 53 returns the IP of ap-south-1, because it has the lowest latency for this user.",
          [("u", "dns", "A? api.example.com"), ("dns", "u", "13.x (Mumbai)"), ("u", "r1", "HTTPS")], {"r1": ("ok", "healthy")}),
        S("Health check fails", "Region becomes unhealthy", "Route 53 health checks fail for ap-south-1.",
          [("dns", "r1", "health check", "down")], {"r1": ("down", "unhealthy")}),
        S("Failover", "DNS answers change", "New DNS answers point to us-east-1. Clients that cached the old answer wait until the TTL ends.",
          [("u", "dns", "A?"), ("dns", "u", "3.x (Virginia)"), ("u", "r2", "HTTPS")], {"r2": ("ok", "serving")}),
        S("Faster option", "Anycast", "Global Accelerator gives one static anycast IP and fails over in seconds, without waiting for DNS TTLs.",
          [("u", "r2", "anycast IP")]),
    ])

SCENES[(4, 1)] = dict(
    nodes=[N("ci", "service", 0, 2, "CI build"), N("reg", "storage", 3, 2, "Image registry"), N("v1a", "server", 7, 0, "v1"),
           N("v1b", "server", 7, 2, "v1"), N("v2a", "server", 7, 4, "v2")],
    links=[["ci", "reg"], ["reg", "v1a"], ["reg", "v1b"], ["reg", "v2a"]],
    steps=[
        S("Build once", "One image per commit", "CI builds image v2 from the commit and pushes it to the registry.",
          [("ci", "reg", "push v2")], {"v2a": ("hidden",), "reg": ("new", "v2")}),
        S("Never patch in place", "No SSH changes", "We do not change the v1 servers. Manual changes would cause drift.",
          [], {"v1a": ("dim", "no SSH"), "v1b": ("dim", "no SSH")}),
        S("Replace", "Start new, stop old", "New v2 instances start from the image. When healthy, the old v1 instances stop.",
          [("reg", "v2a", "pull v2")], {"v2a": ("new", "v2 healthy"), "v1a": ("down", "draining")}),
        S("Rollback", "Redeploy the old image", "If v2 is bad, deploy the v1 image again. Rollback is just another deploy.",
          [("reg", "v1b", "pull v1")], {"v1b": ("ok", "v1 back")}),
    ])

SCENES[(4, 2)] = dict(
    nodes=[N("dev", "client", 0, 2, "Engineer"), N("git", "storage", 3, 2, "Git repo"), N("ci", "service", 6, 0, "CI: plan"),
           N("agent", "pod", 6, 4, "Argo CD"), N("cl", "cloud", 9, 2, "Cloud / cluster")],
    links=[["dev", "git"], ["git", "ci"], ["git", "agent"], ["ci", "cl"], ["agent", "cl"]],
    steps=[
        S("Pull request", "Change as code", "The engineer changes a .tf or a Helm values file and opens a pull request.",
          [("dev", "git", "PR #12")]),
        S("Plan and review", "See the diff first", "CI runs terraform plan and posts the result. A reviewer approves.",
          [("git", "ci", "plan"), ("ci", "git", "+1 ~2 -0")], {"ci": ("ok", "plan OK")}),
        S("Apply / sync", "Git is the source of truth", "After merge, CI applies the infra. Argo CD pulls the new manifests and syncs the cluster.",
          [("ci", "cl", "apply"), ("agent", "git", "pull"), ("agent", "cl", "sync")], {"cl": ("ok", "in sync")}),
        S("Drift", "Someone changes prod by hand", "Argo CD sees that the live state differs from git and reverts it.",
          [("agent", "cl", "revert", "hot")], {"cl": ("hot", "drift → fixed")}),
    ])

SCENES[(5, 1)] = dict(
    nodes=[N("a", "service", 0, 2, "orders"), N("dns", "service", 3, 2, "DNS / registry"), N("p1", "pod", 6, 0, "payments", "10.0.1.4"),
           N("p2", "pod", 6, 2, "payments", "10.0.2.9"), N("p3", "pod", 6, 4, "payments", "10.0.3.7")],
    links=[["a", "dns"], ["a", "p1"], ["a", "p2"], ["a", "p3"]],
    steps=[
        S("Call by name", "Not by IP", "The orders service calls http://payments. It does not know any pod IP.",
          [("a", "dns", "payments?"), ("dns", "a", "3 endpoints")], {"p3": ("hidden",)}),
        S("Traffic spreads", "Service routes to healthy pods", "kube-proxy (or the mesh) sends each call to one of the ready endpoints.",
          [("a", "p1", "POST /pay"), ("a", "p2", "POST /pay")]),
        S("Pods change", "A pod dies, a new pod starts", "The endpoints list updates. The name stays the same.",
          [("a", "dns", "payments?"), ("dns", "a", "updated")], {"p1": ("down", "gone"), "p3": ("new", "new pod")}),
        S("Still works", "Callers did not change", "Orders keeps calling the same name and reaches the new pod.",
          [("a", "p3", "POST /pay"), ("a", "p2", "POST /pay")]),
    ])

SCENES[(5, 2)] = dict(
    nodes=[N("spec", "storage", 0, 2, "Desired state", "replicas: 3"), N("ctl", "service", 3, 2, "Controller"),
           N("p1", "pod", 7, 0, "pod-1"), N("p2", "pod", 7, 2, "pod-2"), N("p3", "pod", 7, 4, "pod-3")],
    links=[["spec", "ctl"], ["ctl", "p1"], ["ctl", "p2"], ["ctl", "p3"]],
    steps=[
        S("Observe", "Compare desired and actual", "The controller reads the spec (3 replicas) and counts the running pods (3).",
          [("ctl", "spec", "read"), ("ctl", "p1", "watch"), ("ctl", "p2", "watch"), ("ctl", "p3", "watch")], {"ctl": ("ok", "3 = 3")}),
        S("Something fails", "Actual state changes", "A node dies and pod-2 is lost.",
          [], {"p2": ("down", "lost"), "ctl": ("hot", "3 ≠ 2")}),
        S("Act", "Close the gap", "The controller creates a new pod to reach the desired count again.",
          [("ctl", "p2", "create")], {"p2": ("new", "recreated"), "ctl": ("ok", "3 = 3")}),
        S("Loop forever", "Level-triggered", "The loop repeats all the time. It does not need to see the failure event; it only compares states.",
          [("ctl", "spec", "read"), ("ctl", "p2", "watch")]),
    ])

SCENES[(6, 1)] = dict(
    nodes=[N("a", "service", 0, 2, "Service A", "SPIFFE ID"), N("idp", "lock", 3, 0, "Identity", "IAM / CA"),
           N("b", "service", 6, 2, "Service B"), N("x", "client", 3, 5, "Attacker", "inside VPC")],
    links=[["a", "idp"], ["a", "b"], ["x", "b"]],
    steps=[
        S("Get an identity", "Short-lived credentials", "Service A gets a short-lived certificate or token for its own identity.",
          [("a", "idp", "who am I?"), ("idp", "a", "cert (1h)")], {"a": ("ok", "identity")}),
        S("Call with proof", "mTLS + authorization", "B checks A's certificate and its policy: 'A may call GET /orders'.",
          [("a", "b", "mTLS GET /orders"), ("b", "a", "200", "ok")], {"b": ("ok", "authz ✓")}),
        S("Inside the network is not enough", "No trust by location", "An attacker inside the VPC calls B without a valid identity. B refuses.",
          [("x", "b", "GET /orders", "down"), ("b", "x", "403", "down")], {"x": ("down", "no identity")}),
    ])

SCENES[(6, 2)] = dict(
    nodes=[N("x", "client", 0, 2, "Attacker"), N("waf", "gateway", 2.5, 2, "WAF / edge"), N("sg", "lb", 5, 2, "Network", "SG / NACL"),
           N("iam", "lock", 7.5, 2, "IAM"), N("app", "service", 10, 2, "Workload"), N("db", "db", 12.5, 2, "Data", "KMS encrypted")],
    links=[["x", "waf"], ["waf", "sg"], ["sg", "iam"], ["iam", "app"], ["app", "db"]],
    steps=[
        S("Layer 1: edge", "WAF blocks known attacks", "SQL injection patterns stop at the WAF.",
          [("x", "waf", "' OR 1=1", "down")], {"waf": ("ok", "blocked")}),
        S("Layer 2: network", "Only allowed paths", "A port scan that passes the edge hits security groups that allow only 443 from the ALB.",
          [("x", "waf", "scan"), ("waf", "sg", "scan", "down")], {"sg": ("ok", "denied")}),
        S("Layer 3: identity", "Stolen token, limited role", "A stolen token works, but IAM allows only read on one table.",
          [("x", "waf", "token"), ("waf", "sg", "token"), ("sg", "iam", "DeleteTable", "down")], {"iam": ("ok", "AccessDenied")}),
        S("Layer 4: data", "Encryption and detection", "Even a copied snapshot is useless without the KMS key, and GuardDuty raises an alert.",
          [("app", "db", "read")], {"db": ("ok", "encrypted"), "app": ("hot", "alert")}),
    ])

SCENES[(7, 1)] = dict(
    nodes=[N("a1", "service", 0, 0, "Service A"), N("a2", "service", 0, 4, "Service B"), N("col", "pod", 4, 2, "OTel collector"),
           N("m", "db", 8, 0, "Metrics"), N("l", "storage", 8, 2, "Logs"), N("t", "monitor", 8, 4, "Traces")],
    links=[["a1", "col"], ["a2", "col"], ["col", "m"], ["col", "l"], ["col", "t"]],
    steps=[
        S("Emit", "Apps send telemetry", "Apps send metrics, logs and traces with the OpenTelemetry SDK.",
          [("a1", "col", "OTLP"), ("a2", "col", "OTLP")]),
        S("Process", "Filter, sample, enrich", "The collector drops debug logs, keeps 10% of normal traces and 100% of error traces, and adds labels.",
          [], {"col": ("active", "sample 10%")}),
        S("Route", "Send to backends", "Each signal goes to the best backend. You can change vendors without changing app code.",
          [("col", "m", "metrics"), ("col", "l", "logs"), ("col", "t", "traces")], {"m": ("ok", ""), "l": ("ok", ""), "t": ("ok", "")}),
    ])

SCENES[(7, 2)] = dict(
    nodes=[N("p", "service", 0, 2, "Producer"), N("q", "queue", 4, 2, "Bounded queue", "max 1000"), N("c", "service", 8, 2, "Consumer", "slow")],
    links=[["p", "q"], ["q", "c"]],
    steps=[
        S("Normal", "Producer and consumer match", "The consumer keeps up and the queue stays short.",
          [("p", "q", "msg"), ("q", "c", "msg")], {"q": ("ok", "depth 12")}),
        S("Consumer slows", "Queue grows", "A slow dependency makes the consumer slow. The queue fills up.",
          [("p", "q", "msg"), ("p", "q", "msg"), ("p", "q", "msg")], {"c": ("hot", "slow"), "q": ("hot", "depth 990")}),
        S("Push back", "Signal the producer", "The queue is full, so new requests get 429 / a retry-after. The producer slows down.",
          [("p", "q", "msg", "down"), ("q", "p", "429 retry later", "down")], {"q": ("down", "full")}),
        S("Recover", "Without crashing", "Memory stays bounded and the system recovers when the consumer is fast again.",
          [("q", "c", "msg"), ("q", "c", "msg")], {"c": ("ok", ""), "q": ("ok", "depth 40")}),
    ])

# ---------------- Week 2 ----------------
SCENES[(8, 1)] = dict(
    nodes=[N("cpu", "service", 0, 2, "CPU"), N("mem", "disk", 2.5, 2, "Memory", "~100 ns"), N("ssd", "disk", 5, 2, "SSD", "~100 µs"),
           N("az", "server", 7.5, 2, "Same AZ", "~0.5 ms"), N("rg", "cloud", 10.5, 2, "Other region", "~100 ms")],
    links=[["cpu", "mem"], ["cpu", "ssd"], ["cpu", "az"], ["cpu", "rg"]],
    steps=[
        S("Memory", "Nanoseconds", "Reading memory takes about 100 ns. A cache in memory is very fast.", [("cpu", "mem", "100 ns")], {"mem": ("ok", "fast")}),
        S("SSD", "Microseconds", "An SSD read is about 1,000× slower than memory.", [("cpu", "ssd", "100 µs")], {"ssd": ("ok", "")}),
        S("Network in one AZ", "Sub-millisecond", "A call to another service in the same AZ is about 0.5 ms round trip.", [("cpu", "az", "0.5 ms")], {"az": ("ok", "")}),
        S("Cross-region", "Tens to hundreds of ms", "One cross-region round trip costs as much as many thousands of memory reads. Keep it out of the hot path.",
          [("cpu", "rg", "100 ms", "hot")], {"rg": ("hot", "slow")}),
    ])

SCENES[(8, 2)] = dict(
    nodes=[N("in", "user", 0, 2, "Arrivals", "200 req/s"), N("sys", "server", 4, 2, "Service", "latency 0.5 s"), N("pool", "queue", 8, 2, "Workers", "in flight ≈ 100")],
    links=[["in", "sys"], ["sys", "pool"]],
    steps=[
        S("Little's law", "L = λ × W", "With 200 requests per second and 0.5 s per request, about 100 requests are in the system at once.",
          [("in", "sys", "200/s"), ("sys", "pool", "100 in flight")], {"pool": ("ok", "L = 100")}),
        S("Latency rises", "Same traffic, slower", "If latency rises to 2 s, about 400 requests are in flight. A pool of 100 workers is now too small.",
          [("in", "sys", "200/s"), ("sys", "pool", "400 needed", "hot")], {"sys": ("hot", "W = 2 s"), "pool": ("down", "exhausted")}),
        S("Size for it", "Pool size and limits", "Size pools from L plus headroom, and set timeouts so that W cannot grow without limit.",
          [("in", "sys", "200/s"), ("sys", "pool", "≤ 150")], {"sys": ("ok", "timeout 1 s"), "pool": ("ok", "150 workers")}),
    ])

SCENES[(9, 1)] = dict(
    nodes=[N("c", "client", 0, 2, "Client"), N("api", "service", 4, 2, "Payments API"), N("k", "cache", 4, 5, "Idempotency store"), N("db", "db", 8, 2, "Ledger")],
    links=[["c", "api"], ["api", "k"], ["api", "db"]],
    steps=[
        S("First request", "With an idempotency key", "The client sends POST /charge with key abc-123.",
          [("c", "api", "POST /charge key=abc-123"), ("api", "k", "seen abc-123?"), ("k", "api", "no")]),
        S("Process and record", "Save the result for the key", "The API charges once and stores the result under the key.",
          [("api", "db", "insert charge"), ("api", "k", "save result"), ("api", "c", "timeout ✕", "down")], {"k": ("ok", "abc-123 → ch_9")}),
        S("Client retries", "Same key", "The client did not get the response, so it retries with the same key.",
          [("c", "api", "POST /charge key=abc-123"), ("api", "k", "seen abc-123?"), ("k", "api", "yes: ch_9", "ok")]),
        S("No double charge", "Return the saved result", "The API returns the stored result and does not charge again.",
          [("api", "c", "200 ch_9", "ok")], {"db": ("ok", "1 charge")}),
    ])

SCENES[(9, 2)] = dict(
    nodes=[N("c1", "client", 0, 0, "Client 1"), N("c2", "client", 0, 2, "Client 2"), N("c3", "client", 0, 4, "Client 3"), N("s", "service", 5, 2, "Service")],
    links=[["c1", "s"], ["c2", "s"], ["c3", "s"]],
    steps=[
        S("Short outage", "All calls fail", "The service has a short failure. All clients get errors.",
          [("c1", "s", "✕", "down"), ("c2", "s", "✕", "down"), ("c3", "s", "✕", "down")], {"s": ("down", "503")}),
        S("Retry storm", "No jitter", "All clients retry at the same moment, which hits the service with a spike as it recovers.",
          [("c1", "s", "retry @1s", "hot"), ("c2", "s", "retry @1s", "hot"), ("c3", "s", "retry @1s", "hot")], {"s": ("hot", "spike")}),
        S("Backoff + jitter", "Spread the retries", "Each client waits longer after each failure, plus a random part. Retries spread out.",
          [("c1", "s", "@0.4s"), ("c3", "s", "@1.3s"), ("c2", "s", "@2.7s")], {"s": ("ok", "recovered")}),
        S("Limits", "Cap and budget", "Cap the delay and the number of attempts, and retry only idempotent calls.",
          [("c2", "s", "ok", "ok")]),
    ])

SCENES[(10, 1)] = dict(
    nodes=[N("q", "client", 0, 2, "Query", "WHERE email=?"), N("ix", "vector", 4, 0, "B-tree index"), N("tb", "db", 4, 4, "Table", "10M rows"),
           N("lsm", "disk", 8, 2, "LSM store", "memtable + SSTables")],
    links=[["q", "ix"], ["q", "tb"], ["ix", "tb"], ["q", "lsm"]],
    steps=[
        S("No index", "Full table scan", "Without an index the DB reads all 10M rows.",
          [("q", "tb", "scan 10M rows", "hot")], {"tb": ("hot", "seq scan")}),
        S("B-tree index", "Log(n) lookup", "With an index on email, the DB walks a few tree levels, then reads one row.",
          [("q", "ix", "lookup"), ("ix", "tb", "row id 88213")], {"ix": ("ok", "3 levels"), "tb": ("ok", "1 row")}),
        S("Cost of indexes", "Writes do more work", "Every INSERT must also update each index. Index only what your queries use.",
          [("q", "tb", "INSERT"), ("q", "ix", "update index", "hot")], {"ix": ("hot", "write cost")}),
        S("LSM-tree (write-heavy)", "Append, then compact", "LSM stores write to memory and flush sorted files. Writes are fast; reads may check several files.",
          [("q", "lsm", "PUT"), ("q", "lsm", "PUT")], {"lsm": ("ok", "fast writes")}),
    ])

SCENES[(10, 2)] = dict(
    nodes=[N("u", "client", 0, 2, "User"), N("app", "service", 3.5, 2, "App"), N("l", "db", 7, 0, "Leader"), N("r", "db", 7, 4, "Replica", "async")],
    links=[["u", "app"], ["app", "l"], ["app", "r"], ["l", "r", "replication"]],
    steps=[
        S("Write", "Goes to the leader", "The user changes their name. The write goes to the leader.",
          [("u", "app", "PUT name"), ("app", "l", "UPDATE")], {"l": ("ok", "v2")}),
        S("Lag", "Replica is behind", "Replication is asynchronous. The replica still has the old value.",
          [("l", "r", "WAL …")], {"r": ("hot", "v1 (lag 200 ms)")}),
        S("Stale read", "Read from the replica", "The user reloads and sees the old name. This breaks read-your-writes.",
          [("u", "app", "GET profile"), ("app", "r", "SELECT"), ("r", "app", "v1 ✕", "down")]),
        S("Fix", "Route recent writers to the leader", "For a few seconds after a write, read that user's data from the leader.",
          [("u", "app", "GET profile"), ("app", "l", "SELECT"), ("l", "app", "v2 ✓", "ok")], {"r": ("ok", "caught up")}),
    ])

SCENES[(11, 1)] = dict(
    nodes=[N("app", "service", 0, 2, "App", "router"), N("s0", "db", 5, 0, "Shard 0", "ids A–H"), N("s1", "db", 5, 2, "Shard 1", "ids I–P"),
           N("s2", "db", 5, 4, "Shard 2", "ids Q–Z")],
    links=[["app", "s0"], ["app", "s1"], ["app", "s2"]],
    steps=[
        S("Route by key", "One shard per key", "The router picks the shard from the shard key (customer_id).",
          [("app", "s1", "customer K")], {"s1": ("active", "K")}),
        S("Scale writes", "Load spreads", "Each shard holds part of the data and takes part of the writes.",
          [("app", "s0", "C"), ("app", "s1", "M"), ("app", "s2", "T")]),
        S("Hot shard", "Bad key choice", "A range key puts a very big customer on one shard. That shard is overloaded.",
          [("app", "s1", "K"), ("app", "s1", "K"), ("app", "s1", "K")], {"s1": ("hot", "hot spot")}),
        S("Cross-shard query", "The hard part", "A report across all customers must query every shard and merge the results.",
          [("app", "s0", "SUM"), ("app", "s1", "SUM"), ("app", "s2", "SUM")], {"s1": ("ok", "")}),
    ])

SCENES[(11, 2)] = dict(
    nodes=[N("k", "client", 0, 2, "Key", "hash(user:7)"), N("a", "cache", 4, 0, "Node A"), N("b", "cache", 7, 2, "Node B"),
           N("c", "cache", 4, 4, "Node C"), N("d", "cache", 9, 4.5, "Node D", "new")],
    links=[["k", "a"], ["k", "b"], ["k", "c"], ["k", "d"]],
    steps=[
        S("Hash ring", "Keys map to the next node", "Nodes and keys are hashed onto a ring. A key goes to the next node clockwise.",
          [("k", "b", "user:7 → B")], {"d": ("hidden",), "b": ("active", "owns user:7")}),
        S("Add a node", "Only nearby keys move", "Node D joins. Only keys between C and D move to D: about 1/N of all keys.",
          [("k", "d", "user:9 → D")], {"d": ("new", "+1/4 keys")}),
        S("Compare: modulo hashing", "hash % N", "With hash % N, changing N moves almost every key, and the cache hit rate falls to near zero.",
          [("k", "a", "moved", "hot"), ("k", "b", "moved", "hot"), ("k", "c", "moved", "hot")], {"a": ("hot", ""), "c": ("hot", "")}),
        S("Virtual nodes", "Even out the load", "Each server owns many small points on the ring, so the load is even.",
          [], {"a": ("ok", "vnodes"), "b": ("ok", "vnodes"), "c": ("ok", "vnodes"), "d": ("ok", "vnodes")}),
    ])

SCENES[(12, 1)] = dict(
    nodes=[N("c1", "client", 0, 0, "Client 1"), N("n1", "db", 4, 0, "Node 1"), N("n2", "db", 4, 4, "Node 2"), N("c2", "client", 0, 4, "Client 2")],
    links=[["c1", "n1"], ["c2", "n2"], ["n1", "n2", "replication"]],
    steps=[
        S("Normal", "Replicas agree", "Writes replicate between the two nodes.",
          [("c1", "n1", "x=1"), ("n1", "n2", "x=1")], {"n1": ("ok", "x=1"), "n2": ("ok", "x=1")}),
        S("Partition", "The link breaks", "The network between the nodes fails. Now you must choose.",
          [("n1", "n2", "✕", "down")], {"n1": ("hot", "cut off"), "n2": ("hot", "cut off")}),
        S("Choose C (consistency)", "Refuse writes", "Node 2 cannot confirm the latest value, so it rejects requests. Data stays correct; availability drops.",
          [("c2", "n2", "x=2?"), ("n2", "c2", "503", "down")], {"n2": ("down", "unavailable")}),
        S("Choose A (availability)", "Accept writes", "Node 2 accepts the write. Both stay up, but values differ until the partition heals.",
          [("c2", "n2", "x=2"), ("n2", "c2", "200", "ok")], {"n2": ("ok", "x=2"), "n1": ("ok", "x=1")}),
        S("PACELC", "Even without a partition", "Else (no partition), you still trade latency for consistency: waiting for replicas is slower.",
          [("c1", "n1", "x=3"), ("n1", "n2", "sync wait")], {"n1": ("ok", "x=3"), "n2": ("ok", "x=3")}),
    ])

SCENES[(12, 2)] = dict(
    nodes=[N("me", "user", 0, 0, "Author"), N("other", "user", 0, 4, "Reader"), N("l", "db", 5, 0, "Leader"), N("r", "db", 5, 4, "Replica")],
    links=[["me", "l"], ["other", "r"], ["l", "r"]],
    steps=[
        S("Strong", "Everyone sees the latest", "Reads wait for the latest write. Correct, but slower.",
          [("me", "l", "post v2"), ("l", "r", "sync"), ("other", "r", "read"), ("r", "other", "v2", "ok")], {"r": ("ok", "v2")}),
        S("Eventual", "Readers may be behind", "The reader sees v1 for a short time, then v2. Fast and available.",
          [("me", "l", "post v3"), ("other", "r", "read"), ("r", "other", "v2 (old)", "hot")], {"r": ("hot", "lag")}),
        S("Read-your-writes", "The author always sees own edits", "The author's reads go to the leader (or wait for their write's version).",
          [("me", "l", "read"), ("l", "me", "v3", "ok")], {"r": ("ok", "v3")}),
    ])

SCENES[(13, 1)] = dict(
    nodes=[N("p", "service", 0, 1, "Producer"), N("q", "queue", 4, 0, "Queue", "SQS"), N("w1", "pod", 8, -1, "Worker 1"), N("w2", "pod", 8, 1, "Worker 2"),
           N("s", "stream", 4, 4, "Stream", "Kafka"), N("g1", "service", 8, 3.5, "Billing"), N("g2", "service", 8, 5.5, "Analytics")],
    links=[["p", "q"], ["q", "w1"], ["q", "w2"], ["p", "s"], ["s", "g1"], ["s", "g2"]],
    steps=[
        S("Queue", "Each message to one worker", "Workers compete for messages. A processed message is deleted.",
          [("p", "q", "job 1"), ("q", "w1", "job 1"), ("p", "q", "job 2"), ("q", "w2", "job 2")]),
        S("Stream", "Every group reads every event", "An event in the log is read by billing and by analytics, each at its own offset.",
          [("p", "s", "OrderPlaced"), ("s", "g1", "offset 41"), ("s", "g2", "offset 41")]),
        S("Replay", "Streams keep history", "A new consumer can start from an old offset and replay past events.",
          [("s", "g2", "replay from 0", "hot")], {"g2": ("new", "replaying")}),
    ])

SCENES[(13, 2)] = dict(
    nodes=[N("p", "service", 0, 2, "Orders"), N("t", "cloud", 3.5, 2, "SNS topic"), N("q1", "queue", 7, 0, "Email queue"), N("q2", "queue", 7, 2, "Stock queue"),
           N("q3", "queue", 7, 4, "Analytics queue")],
    links=[["p", "t"], ["t", "q1"], ["t", "q2"], ["t", "q3"]],
    steps=[
        S("Publish once", "Producer does not know the consumers", "Orders publishes one OrderPlaced event.", [("p", "t", "OrderPlaced")]),
        S("Fan out", "Every subscriber gets a copy", "SNS delivers a copy to each subscribed queue.",
          [("t", "q1", "copy"), ("t", "q2", "copy"), ("t", "q3", "copy")], {"q1": ("ok", ""), "q2": ("ok", ""), "q3": ("ok", "")}),
        S("Isolated failure", "One consumer is slow", "The analytics consumer is down. Its queue keeps the messages; others are not affected.",
          [("t", "q3", "copy")], {"q3": ("hot", "backlog 3k")}),
    ])

SCENES[(14, 1)] = dict(
    nodes=[N("o", "service", 0, 2, "Orders"), N("bus", "cloud", 4, 2, "Event bus"), N("pay", "service", 8, 0, "Payments"),
           N("inv", "service", 8, 2, "Inventory"), N("mail", "service", 8, 4, "Email")],
    links=[["o", "bus"], ["bus", "pay"], ["bus", "inv"], ["bus", "mail"]],
    steps=[
        S("Event", "Something happened", "Orders emits OrderPlaced. It does not call the other services.", [("o", "bus", "OrderPlaced")]),
        S("React", "Each service reacts on its own", "Payments, Inventory and Email consume the event in parallel.",
          [("bus", "pay", "OrderPlaced"), ("bus", "inv", "OrderPlaced"), ("bus", "mail", "OrderPlaced")]),
        S("Chain", "Events cause events", "Payments emits PaymentCaptured; Email sends a receipt.",
          [("pay", "bus", "PaymentCaptured"), ("bus", "mail", "PaymentCaptured")], {"mail": ("ok", "receipt")}),
        S("Add a service", "No change to producers", "A new Loyalty service subscribes. Orders did not change.", [], {"mail": ("ok", "")}),
    ])

SCENES[(14, 2)] = dict(
    nodes=[N("b", "queue", 0, 2, "Broker"), N("c", "service", 4, 2, "Consumer"), N("db", "db", 8, 2, "DB", "processed ids")],
    links=[["b", "c"], ["c", "db"]],
    steps=[
        S("Deliver", "At-least-once", "The broker delivers message m-7. The consumer processes it.",
          [("b", "c", "m-7"), ("c", "db", "apply m-7")], {"db": ("ok", "m-7 done")}),
        S("Ack lost", "Broker thinks it failed", "The consumer crashes before it acks. The broker delivers m-7 again.",
          [("c", "b", "ack ✕", "down"), ("b", "c", "m-7 again", "hot")]),
        S("Idempotent consumer", "Skip duplicates", "The consumer checks the processed-ids table and skips m-7. Effect: exactly once.",
          [("c", "db", "seen m-7? yes"), ("c", "b", "ack", "ok")], {"c": ("ok", "dedup")}),
    ])

# ---------------- Week 3 ----------------
SCENES[(15, 1)] = dict(
    nodes=[N("u", "client", 0, 2, "Client"), N("mono", "server", 4, 2, "Modular monolith", "orders | billing | users"),
           N("o", "service", 8, 0, "orders svc"), N("b", "service", 8, 2, "billing svc"), N("us", "service", 8, 4, "users svc")],
    links=[["u", "mono"], ["u", "o"], ["o", "b"], ["o", "us"]],
    steps=[
        S("Start modular", "One deploy, clear modules", "All modules run in one process with strict boundaries. Calls are in-memory.",
          [("u", "mono", "POST /order")], {"o": ("hidden",), "b": ("hidden",), "us": ("hidden",), "mono": ("ok", "1 deploy")}),
        S("Split when needed", "Team or scaling need", "Billing needs its own team and release speed. It moves out first.",
          [], {"b": ("new", "own DB"), "mono": ("hot", "orders | users")}),
        S("Microservices", "Independent deploys", "Each service owns its data and deploys alone.",
          [("u", "o", "POST /order"), ("o", "b", "charge"), ("o", "us", "get user")], {"o": ("ok", ""), "us": ("ok", ""), "mono": ("hidden",)}),
        S("New costs", "Network and data", "Calls can fail and add latency; data is spread across stores. You need tracing, retries and good contracts.",
          [("o", "b", "timeout?", "hot")], {"b": ("hot", "p99 ↑")}),
    ])

SCENES[(15, 2)] = dict(
    nodes=[N("web", "client", 0, 0, "Web"), N("mob", "client", 0, 4, "Mobile"), N("gw", "gateway", 3.5, 2, "API gateway", "auth · rate limit"),
           N("bff", "service", 6.5, 4, "Mobile BFF"), N("s1", "service", 10, 0, "Catalog"), N("s2", "service", 10, 4, "Orders")],
    links=[["web", "gw"], ["mob", "gw"], ["gw", "s1"], ["gw", "bff"], ["bff", "s1"], ["bff", "s2"]],
    steps=[
        S("One front door", "Cross-cutting concerns", "The gateway checks the token, applies rate limits and routes by path.",
          [("web", "gw", "GET /catalog"), ("gw", "s1", "route")], {"gw": ("ok", "authz ✓")}),
        S("Bad request", "Stopped at the edge", "A client over its limit gets 429 at the gateway; services never see it.",
          [("web", "gw", "burst", "down"), ("gw", "web", "429", "down")]),
        S("BFF", "One API per client type", "The mobile BFF combines catalog and orders into one small response for the phone.",
          [("mob", "gw", "GET /home"), ("gw", "bff", "home"), ("bff", "s1", "items"), ("bff", "s2", "recent")], {"bff": ("ok", "1 round trip")}),
    ])

SCENES[(16, 1)] = dict(
    nodes=[N("orc", "fn", 0, 2, "Orchestrator", "Step Functions"), N("o", "service", 4, 0, "Orders"), N("p", "service", 4, 2, "Payments"), N("i", "service", 4, 4, "Inventory")],
    links=[["orc", "o"], ["orc", "p"], ["orc", "i"]],
    steps=[
        S("Step 1", "Create order", "Local transaction in Orders.", [("orc", "o", "create")], {"o": ("ok", "PENDING")}),
        S("Step 2", "Charge payment", "Local transaction in Payments.", [("orc", "p", "charge")], {"p": ("ok", "charged")}),
        S("Step 3 fails", "Reserve stock", "Inventory has no stock. The saga must undo earlier steps.", [("orc", "i", "reserve", "down")], {"i": ("down", "out of stock")}),
        S("Compensate", "Undo in reverse order", "Refund the payment, then cancel the order. No distributed lock was needed.",
          [("orc", "p", "refund", "hot"), ("orc", "o", "cancel", "hot")], {"p": ("hot", "refunded"), "o": ("hot", "CANCELLED")}),
    ])

SCENES[(16, 2)] = dict(
    nodes=[N("app", "service", 0, 2, "Orders"), N("db", "db", 4, 2, "DB", "orders + outbox"), N("rel", "fn", 8, 2, "Relay"), N("bus", "stream", 12, 2, "Broker")],
    links=[["app", "db"], ["db", "rel"], ["rel", "bus"]],
    steps=[
        S("The problem", "Dual write", "Writing the DB and then the broker can fail in between: the order exists but no event is sent.",
          [("app", "db", "INSERT order"), ("app", "bus", "publish ✕", "down")]),
        S("One transaction", "Order + outbox row", "Insert the order and an outbox row in the same DB transaction. Both commit or neither does.",
          [("app", "db", "BEGIN; order; outbox; COMMIT")], {"db": ("ok", "outbox: 1")}),
        S("Relay", "Publish from the outbox", "The relay (poller or CDC) reads new outbox rows and publishes them.",
          [("rel", "db", "read outbox"), ("rel", "bus", "OrderPlaced")], {"bus": ("ok", "event")}),
        S("Mark sent", "At-least-once", "The relay marks the row sent. A crash may resend, so consumers stay idempotent.",
          [("rel", "db", "mark sent")], {"db": ("ok", "outbox: 0")}),
    ])

SCENES[(17, 1)] = dict(
    nodes=[N("c", "client", 0, 2, "Client"), N("cmd", "service", 4, 0, "Command API"), N("w", "db", 8, 0, "Write DB", "normalized"),
           N("proj", "fn", 8, 2.5, "Projector"), N("r", "storage", 8, 5, "Read model", "search index"), N("q", "service", 4, 5, "Query API")],
    links=[["c", "cmd"], ["cmd", "w"], ["w", "proj"], ["proj", "r"], ["c", "q"], ["q", "r"]],
    steps=[
        S("Command", "Write side", "The client sends a command. The write model checks rules and saves.",
          [("c", "cmd", "PlaceOrder"), ("cmd", "w", "insert")], {"w": ("ok", "saved")}),
        S("Project", "Update the read model", "A projector builds a denormalized view for fast queries.",
          [("w", "proj", "change"), ("proj", "r", "upsert view")], {"r": ("hot", "updating")}),
        S("Query", "Read side", "Queries hit the read model only. It can be eventually consistent.",
          [("c", "q", "search orders"), ("q", "r", "query"), ("r", "q", "results")], {"r": ("ok", "fast")}),
    ])

SCENES[(17, 2)] = dict(
    nodes=[N("c", "client", 0, 2, "Account API"), N("es", "stream", 4, 2, "Event store", "append-only"), N("st", "service", 8, 0, "Current state", "rebuilt"),
           N("au", "monitor", 8, 4, "Audit view")],
    links=[["c", "es"], ["es", "st"], ["es", "au"]],
    steps=[
        S("Append events", "Never update in place", "Deposited 100, Withdrew 30, Deposited 50 are appended.",
          [("c", "es", "Deposited 100"), ("c", "es", "Withdrew 30"), ("c", "es", "Deposited 50")], {"es": ("ok", "3 events")}),
        S("Rebuild state", "Replay the events", "Current balance = replay of all events = 120.",
          [("es", "st", "replay")], {"st": ("ok", "balance 120")}),
        S("Audit and time travel", "Full history", "The audit view shows every change and the balance at any past time.",
          [("es", "au", "history")], {"au": ("ok", "t=2 → 70")}),
        S("Snapshots", "Keep replay fast", "Store a snapshot every N events so that rebuilds start from it.",
          [("es", "st", "snapshot + tail")], {"st": ("new", "snapshot")}),
    ])

SCENES[(18, 1)] = dict(
    nodes=[N("a", "service", 0, 2, "Shop page"), N("cb", "lock", 4, 2, "Circuit breaker"), N("r", "service", 8, 2, "Recommendations"), N("fb", "cache", 4, 5, "Fallback", "cached top items")],
    links=[["a", "cb"], ["cb", "r"], ["cb", "fb"]],
    steps=[
        S("Closed", "Calls pass through", "The breaker is closed. Calls succeed.", [("a", "cb", "call"), ("cb", "r", "call"), ("r", "a", "200")], {"cb": ("ok", "CLOSED")}),
        S("Failures", "Errors pass a threshold", "Recommendations time out. 5 failures in 10 s.", [("cb", "r", "timeout", "down"), ("cb", "r", "timeout", "down")], {"r": ("down", "slow"), "cb": ("hot", "5 fails")}),
        S("Open", "Fail fast", "The breaker opens. Calls return the fallback at once; the page stays fast.", [("a", "cb", "call"), ("cb", "fb", "fallback"), ("fb", "a", "top items", "ok")], {"cb": ("down", "OPEN")}),
        S("Half-open", "Test with one call", "After 30 s, one trial call goes through. It succeeds, so the breaker closes.",
          [("cb", "r", "trial"), ("r", "cb", "200", "ok")], {"r": ("ok", ""), "cb": ("ok", "CLOSED")}),
    ])

SCENES[(18, 2)] = dict(
    nodes=[N("api", "service", 0, 2, "API"), N("p1", "queue", 4, 0, "Pool: payments", "20 threads"), N("p2", "queue", 4, 4, "Pool: search", "20 threads"),
           N("pay", "service", 8, 0, "Payment provider"), N("se", "service", 8, 4, "Search")],
    links=[["api", "p1"], ["api", "p2"], ["p1", "pay"], ["p2", "se"]],
    steps=[
        S("Separate pools", "One pool per dependency", "Each dependency has its own bounded pool.", [("api", "p1", "pay"), ("api", "p2", "search")]),
        S("One dependency hangs", "Its pool fills", "The payment provider hangs. Its 20 threads are all waiting.", [("p1", "pay", "…", "down")], {"pay": ("down", "hanging"), "p1": ("down", "20/20 busy")}),
        S("Others unaffected", "Blast radius contained", "Search still has its own threads, so search keeps working.", [("api", "p2", "search"), ("p2", "se", "ok", "ok")], {"p2": ("ok", "3/20 busy")}),
    ])

SCENES[(19, 1)] = dict(
    nodes=[N("c", "client", 0, 2, "Client", "API key k1"), N("rl", "gateway", 4, 2, "Rate limiter", "token bucket"), N("b", "cache", 4, 5, "Redis", "tokens"), N("s", "service", 8, 2, "Service")],
    links=[["c", "rl"], ["rl", "b"], ["rl", "s"]],
    steps=[
        S("Bucket full", "10 tokens, refill 5/s", "Each request takes one token.", [("c", "rl", "req"), ("rl", "b", "take 1"), ("rl", "s", "req")], {"b": ("ok", "9 tokens")}),
        S("Burst", "Bursts are allowed", "A burst of 9 requests uses the remaining tokens.", [("c", "rl", "×9"), ("rl", "s", "×9")], {"b": ("hot", "0 tokens")}),
        S("Limited", "No tokens left", "The next request gets 429 with Retry-After.", [("c", "rl", "req", "down"), ("rl", "c", "429", "down")]),
        S("Refill", "Tokens come back over time", "After 1 s there are 5 tokens again.", [("c", "rl", "req"), ("rl", "s", "req")], {"b": ("ok", "4 tokens")}),
    ])

SCENES[(19, 2)] = dict(
    nodes=[N("u", "user", 0, 2, "Users", "3× normal load"), N("lb", "lb", 3.5, 2, "Edge", "priority rules"), N("co", "service", 7, 0, "Checkout", "critical"),
           N("re", "service", 7, 2, "Recommendations"), N("rv", "service", 7, 4, "Reviews")],
    links=[["u", "lb"], ["lb", "co"], ["lb", "re"], ["lb", "rv"]],
    steps=[
        S("Overload", "Too much traffic", "Traffic is 3× normal. All parts slow down.", [("u", "lb", "×3"), ("lb", "co", "req"), ("lb", "re", "req"), ("lb", "rv", "req")], {"co": ("hot", "p99 4s"), "re": ("hot", ""), "rv": ("hot", "")}),
        S("Shed low priority", "Reject early", "The edge returns 503 for low-priority calls before they use resources.", [("lb", "rv", "503", "down"), ("lb", "re", "503", "down")], {"rv": ("dim", "off"), "re": ("dim", "off")}),
        S("Core stays up", "Graceful degradation", "Checkout keeps working. Pages show 'reviews unavailable'.", [("lb", "co", "checkout", "ok")], {"co": ("ok", "p99 300ms")}),
    ])

SCENES[(20, 1)] = dict(
    nodes=[N("u", "client", 0, 2, "Clients"), N("f", "lb", 4, 2, "Facade / ALB", "route by path"), N("old", "server", 8, 0, "Legacy app"), N("new", "service", 8, 4, "New service")],
    links=[["u", "f"], ["f", "old"], ["f", "new"]],
    steps=[
        S("Facade first", "All traffic to legacy", "Put a router in front. Nothing changes for users.", [("u", "f", "/*"), ("f", "old", "/*")], {"new": ("hidden",)}),
        S("Move one route", "/invoices to the new service", "The new service takes one path. Compare metrics and errors.", [("u", "f", "/invoices"), ("f", "new", "/invoices")], {"new": ("new", "/invoices")}),
        S("Grow", "More routes move", "Route by route, traffic moves to the new system.", [("f", "new", "/orders"), ("f", "new", "/users")], {"old": ("dim", "few routes")}),
        S("Retire", "Remove the legacy app", "When no routes remain, switch off the old system.", [("u", "f", "/*"), ("f", "new", "/*")], {"old": ("hidden",), "new": ("ok", "all routes")}),
    ])

SCENES[(20, 2)] = dict(
    nodes=[N("a", "pod", 0, 2, "App A"), N("pa", "fn", 2, 2, "Sidecar A"), N("pb", "fn", 6, 2, "Sidecar B"), N("b", "pod", 8, 2, "App B"),
           N("cp", "service", 4, 5, "Mesh control plane")],
    links=[["a", "pa"], ["pa", "pb"], ["pb", "b"], ["cp", "pa"], ["cp", "pb"]],
    steps=[
        S("Config", "Control plane pushes policy", "The control plane sends certificates, routes and retry rules to every sidecar.", [("cp", "pa", "policy"), ("cp", "pb", "policy")]),
        S("Call", "App talks to its sidecar", "App A sends plain HTTP to localhost. The sidecar does the rest.", [("a", "pa", "http"), ("pa", "pb", "mTLS"), ("pb", "b", "http")], {"pa": ("ok", "mTLS"), "pb": ("ok", "mTLS")}),
        S("Features without code", "Retries, metrics, traffic split", "Sidecars retry, record metrics and can send 10% to v2 — with no app changes.", [("pa", "pb", "retry", "hot")]),
        S("Cost", "Latency and resources", "Each hop adds a little latency and each pod runs an extra proxy.", [], {"pa": ("hot", "+1 ms"), "pb": ("hot", "+50 MB")}),
    ])

SCENES[(21, 1)] = dict(
    nodes=[N("t1", "user", 0, 0, "Tenant A", "small"), N("t2", "user", 0, 2, "Tenant B", "small"), N("t3", "user", 0, 5, "Tenant C", "regulated"),
           N("pool", "service", 4, 1, "Shared app", "pool"), N("pdb", "db", 8, 1, "Shared DB", "tenant_id col"),
           N("silo", "service", 4, 5, "Dedicated app", "silo"), N("sdb", "db", 8, 5, "Dedicated DB")],
    links=[["t1", "pool"], ["t2", "pool"], ["pool", "pdb"], ["t3", "silo"], ["silo", "sdb"]],
    steps=[
        S("Pool", "Shared everything", "Small tenants share the app and DB. Every query filters by tenant_id.", [("t1", "pool", "A"), ("t2", "pool", "B"), ("pool", "pdb", "WHERE tenant=A")], {"pdb": ("ok", "row-level security")}),
        S("Noisy neighbor", "One tenant takes the capacity", "Tenant B runs a huge export. Tenant A slows down. Add per-tenant quotas.", [("t2", "pool", "export ×1000", "hot")], {"pool": ("hot", "quota needed")}),
        S("Silo", "Separate stack", "The regulated tenant gets its own stack: strong isolation and clear cost, at a higher price.", [("t3", "silo", "C"), ("silo", "sdb", "C only")], {"silo": ("ok", "isolated"), "pool": ("ok", "")}),
    ])

SCENES[(21, 2)] = dict(
    nodes=[N("u", "user", 0, 2, "Customers"), N("r", "gateway", 3.5, 2, "Cell router", "customer → cell"), N("c1", "service", 7.5, 0, "Cell 1", "full stack"),
           N("c2", "service", 7.5, 2, "Cell 2", "full stack"), N("c3", "service", 7.5, 4, "Cell 3", "full stack")],
    links=[["u", "r"], ["r", "c1"], ["r", "c2"], ["r", "c3"]],
    steps=[
        S("Route to a cell", "Each customer has a home cell", "The router maps each customer to one cell.", [("u", "r", "cust 17"), ("r", "c2", "cust 17")]),
        S("Bad deploy", "Deploy to one cell first", "A bad release goes to cell 3 only. Only its customers are affected.", [("r", "c3", "errors", "down")], {"c3": ("down", "bad v2")}),
        S("Contained", "Others are fine", "Cells 1 and 2 serve normally. Roll back cell 3 before the next wave.", [("r", "c1", "ok", "ok"), ("r", "c2", "ok", "ok")], {"c3": ("hot", "rolled back")}),
    ])

# ---------------- Week 4 ----------------
SCENES[(22, 1)] = dict(
    nodes=[N("dau", "user", 0, 2, "Users", "10M DAU"), N("rps", "lb", 3.5, 2, "Traffic", "≈ 1,200 RPS"), N("app", "server", 7, 2, "App tier", "≈ 6 nodes"), N("st", "db", 10.5, 2, "Storage", "≈ 3.6 TB/yr")],
    links=[["dau", "rps"], ["rps", "app"], ["app", "st"]],
    steps=[
        S("Requests per day", "Users × actions", "10M users × 10 requests = 100M requests a day.", [("dau", "rps", "100M/day")]),
        S("Requests per second", "Divide by ~10⁵", "100M / 86,400 ≈ 1,160 RPS on average; peak ≈ 3× ≈ 3,500 RPS.", [("rps", "app", "peak 3.5k")], {"rps": ("hot", "peak 3.5k")}),
        S("Servers", "Capacity per node", "If one node serves 600 RPS, peak needs about 6 nodes, plus headroom for one AZ loss.", [("rps", "app", "6+2 nodes")], {"app": ("ok", "8 nodes")}),
        S("Storage", "Items × size × time", "1M new items/day × 10 KB = 10 GB/day ≈ 3.6 TB/year.", [("app", "st", "10 GB/day")], {"st": ("ok", "3.6 TB/yr")}),
    ])

SCENES[(22, 2)] = dict(
    nodes=[N("q", "client", 0, 2, "Access patterns", "list first"), N("sql", "db", 5, 0, "SQL", "relations, ad-hoc"), N("ddb", "db", 5, 4, "DynamoDB", "PK=CUST#id SK=ORDER#date")],
    links=[["q", "sql"], ["q", "ddb"]],
    steps=[
        S("List queries first", "Not tables first", "Get orders by customer; get order by id; list recent orders by status.", [], {"q": ("active", "3 patterns")}),
        S("SQL fits", "Flexible queries and joins", "Normalized tables + indexes. Easy to add new queries later.", [("q", "sql", "JOIN + WHERE")], {"sql": ("ok", "flexible")}),
        S("NoSQL fits", "Known patterns, huge scale", "Design keys for each pattern: PK = customer, SK = date. One query, no joins.", [("q", "ddb", "Query PK=CUST#7")], {"ddb": ("ok", "1 query")}),
        S("Trade-off", "Rigid for new questions", "A new query pattern may need a new index (GSI) or a data copy.", [("q", "ddb", "new pattern?", "hot")], {"ddb": ("hot", "add GSI")}),
    ])

SCENES[(23, 1)] = dict(
    nodes=[N("u1", "user", 0, 0, "EU users"), N("u2", "user", 0, 4, "US users"), N("r1", "cloud", 4, 0, "eu-west-1"), N("r2", "cloud", 4, 4, "us-east-1"),
           N("d1", "db", 8, 0, "Global table"), N("d2", "db", 8, 4, "Global table")],
    links=[["u1", "r1"], ["u2", "r2"], ["r1", "d1"], ["r2", "d2"], ["d1", "d2", "replicate"]],
    steps=[
        S("Both regions serve", "Low latency for everyone", "Each user group uses the nearest region.", [("u1", "r1", "req"), ("u2", "r2", "req")]),
        S("Writes replicate", "Both directions", "A write in one region appears in the other in about a second.", [("r1", "d1", "write"), ("d1", "d2", "replicate")], {"d2": ("ok", "synced")}),
        S("Conflict", "Same item, two regions", "Two regions update the same item at the same time. Last writer wins — or route each user's writes to a home region.",
          [("r1", "d1", "x=1", "hot"), ("r2", "d2", "x=2", "hot")], {"d1": ("hot", "conflict"), "d2": ("hot", "conflict")}),
        S("Region loss", "Near-zero RTO", "eu-west-1 fails. EU users go to us-east-1 at once.", [("u1", "r2", "failover")], {"r1": ("down", "down"), "d1": ("down", ""), "d2": ("ok", "serving all")}),
    ])

SCENES[(23, 2)] = dict(
    nodes=[N("a", "server", 0, 2, "Node A"), N("b", "server", 4, 0, "Node B"), N("c", "server", 4, 4, "Node C")],
    links=[["a", "b"], ["a", "c"], ["b", "c"]],
    steps=[
        S("Election", "A asks for votes", "Node A starts an election for term 5.", [("a", "b", "vote?"), ("a", "c", "vote?"), ("b", "a", "yes"), ("c", "a", "yes")], {"a": ("active", "leader t5")}),
        S("Replicate", "Majority commit", "The leader appends x=7 and waits for a majority (2 of 3) before it commits.", [("a", "b", "append x=7"), ("b", "a", "ok")], {"b": ("ok", "x=7"), "a": ("ok", "committed")}),
        S("Leader fails", "New election", "A fails. B and C time out; C wins term 6 with B's vote.", [("c", "b", "vote?"), ("b", "c", "yes")], {"a": ("down", "down"), "c": ("active", "leader t6")}),
        S("Quorum", "2N+1 survives N", "3 nodes survive 1 failure; 5 survive 2. With only 1 of 3 alive, writes stop.", [], {"b": ("ok", "")}),
    ])

SCENES[(24, 1)] = dict(
    nodes=[N("c", "client", 0, 2, "Browser"), N("api", "service", 4, 0, "API"), N("s3", "storage", 4, 4, "S3"), N("fn", "fn", 8, 4, "Processor", "S3 event")],
    links=[["c", "api"], ["c", "s3"], ["s3", "fn"]],
    steps=[
        S("Ask for an upload URL", "API signs it", "The API checks the user and returns a presigned PUT URL that expires in 5 minutes.", [("c", "api", "want upload"), ("api", "c", "presigned URL")]),
        S("Upload direct", "Bypass your servers", "The browser uploads the 200 MB file straight to S3.", [("c", "s3", "PUT 200 MB")], {"s3": ("ok", "stored")}),
        S("Process", "Event-driven", "An S3 event starts the processor (thumbnail, virus scan, ingest).", [("s3", "fn", "ObjectCreated")], {"fn": ("ok", "done")}),
    ])

SCENES[(24, 2)] = dict(
    nodes=[N("d", "storage", 0, 2, "Documents"), N("ix", "vector", 4, 2, "Inverted index", "term → doc ids"), N("q", "client", 8, 2, "Query", "\"timeout error\"")],
    links=[["d", "ix"], ["q", "ix"]],
    steps=[
        S("Tokenize", "Split into terms", "Each document is split into terms and normalized (lowercase, stems).", [("d", "ix", "doc 1: timeout"), ("d", "ix", "doc 4: error")]),
        S("Postings", "Term → documents", "timeout → [1, 3]; error → [3, 4].", [], {"ix": ("ok", "postings")}),
        S("Query", "Intersect and score", "Find docs with both terms (doc 3) and rank them by BM25.", [("q", "ix", "timeout AND error"), ("ix", "q", "doc 3 (score 7.2)")], {"ix": ("active", "doc 3")}),
    ])

SCENES[(25, 1)] = dict(
    nodes=[N("q", "client", 0, 2, "Query vector"), N("r", "gateway", 3.5, 2, "Router", "filter: tenant"), N("s1", "vector", 7, 0, "Shard 1", "HNSW"), N("s2", "vector", 7, 2, "Shard 2", "HNSW"),
           N("s3", "vector", 7, 4, "Shard 3", "HNSW")],
    links=[["q", "r"], ["r", "s1"], ["r", "s2"], ["r", "s3"]],
    steps=[
        S("Scatter", "Search each shard", "The query goes to each shard (or only the tenant's shard).", [("q", "r", "embed(q)"), ("r", "s1", "top 10"), ("r", "s2", "top 10"), ("r", "s3", "top 10")]),
        S("ANN search", "Approximate, fast", "Each shard walks its HNSW graph and returns its best 10.", [], {"s1": ("ok", ""), "s2": ("ok", ""), "s3": ("ok", "")}),
        S("Gather", "Merge the results", "The router merges 30 candidates into a global top 10, then a reranker may refine them.", [("s1", "r", "10"), ("s2", "r", "10"), ("s3", "r", "10")], {"r": ("active", "top 10")}),
        S("Memory", "The main cost", "20M × 1,024 floats ≈ 80 GB. Quantization or smaller dimensions cut it a lot.", [], {"s2": ("hot", "RAM")}),
    ])

SCENES[(25, 2)] = dict(
    nodes=[N("t1", "service", 0, 0, "Team A app"), N("t2", "service", 0, 4, "Team B app"), N("gw", "gateway", 4, 2, "LLM gateway", "auth · quota · log"),
           N("m1", "llm", 8, 0, "Model provider 1"), N("m2", "llm", 8, 4, "Model provider 2")],
    links=[["t1", "gw"], ["t2", "gw"], ["gw", "m1"], ["gw", "m2"]],
    steps=[
        S("One entry point", "Teams call the gateway", "The gateway checks the team key, its quota, and masks PII.", [("t1", "gw", "chat"), ("gw", "m1", "chat")], {"gw": ("ok", "team A: 40% quota")}),
        S("Route", "Cheap model first", "Simple requests go to a small model; complex ones to a large model.", [("t2", "gw", "classify"), ("gw", "m2", "small model")]),
        S("Fallback", "Provider throttles", "Provider 1 returns 429. The gateway retries on provider 2.", [("t1", "gw", "chat"), ("gw", "m1", "429", "down"), ("gw", "m2", "retry")], {"m1": ("down", "throttled")}),
        S("Cost per team", "Logged centrally", "Every call is logged with tokens and cost per team.", [], {"gw": ("active", "$ by team")}),
    ])

SCENES[(26, 1)] = dict(
    nodes=[N("u", "user", 0, 2, "User"), N("app", "service", 3.5, 2, "App"), N("sc", "cache", 3.5, 5, "Semantic cache", "vector + answer"), N("llm", "llm", 8, 2, "LLM", "prompt cache")],
    links=[["u", "app"], ["app", "sc"], ["app", "llm"]],
    steps=[
        S("Miss", "New question", "No similar question in the cache. Call the model.", [("u", "app", "reset my password?"), ("app", "sc", "similar?"), ("sc", "app", "no"), ("app", "llm", "prompt")], {"sc": ("down", "miss")}),
        S("Store", "Save the answer", "Store the question embedding and the answer, per tenant, with a TTL.", [("app", "sc", "save")], {"sc": ("ok", "1 entry")}),
        S("Hit", "Similar question", "\"How do I reset my password\" is 0.97 similar. Return the cached answer — no model call.", [("u", "app", "how to reset password"), ("app", "sc", "similar?"), ("sc", "app", "0.97 hit", "ok")], {"sc": ("ok", "hit")}),
        S("Prompt cache", "Provider-side", "For model calls, a long fixed system prompt is cached by the provider: cheaper and faster.", [("app", "llm", "cached prefix")], {"llm": ("ok", "prefix hit")}),
    ])

SCENES[(26, 2)] = dict(
    nodes=[N("u", "user", 0, 2, "Operator"), N("ag", "llm", 4, 2, "Agent"), N("ck", "disk", 4, 5, "Checkpoint"), N("rt", "service", 8, 0, "Read tool"), N("wt", "lock", 8, 4, "Write tool", "delete_instance")],
    links=[["u", "ag"], ["ag", "ck"], ["ag", "rt"], ["ag", "wt"]],
    steps=[
        S("Read freely", "Low-risk tools", "The agent reads metrics and logs with no approval.", [("u", "ag", "fix high CPU"), ("ag", "rt", "get metrics"), ("rt", "ag", "data")]),
        S("Pause before writes", "Interrupt + checkpoint", "The agent wants delete_instance. It saves its state and stops.", [("ag", "ck", "save state")], {"ag": ("hot", "waiting"), "ck": ("ok", "saved")}),
        S("Human decides", "Approve or reject", "The operator sees the plan and approves.", [("ag", "u", "approve delete i-9?"), ("u", "ag", "approve", "ok")]),
        S("Resume", "From the checkpoint", "The agent resumes and runs the approved action only.", [("ck", "ag", "resume"), ("ag", "wt", "delete i-9")], {"wt": ("ok", "done"), "ag": ("ok", "")}),
    ])

SCENES[(27, 1)] = dict(
    nodes=[N("u", "client", 0, 2, "Client"), N("gw", "gateway", 3, 2, "Gateway", "trace 4bf9…"), N("a", "service", 6, 0, "Orders"), N("b", "service", 6, 4, "Payments"), N("db", "db", 9, 4, "DB", "slow 800 ms")],
    links=[["u", "gw"], ["gw", "a"], ["a", "b"], ["b", "db"]],
    steps=[
        S("Start a trace", "Trace ID at the edge", "The gateway creates trace ID 4bf9 and passes it in the traceparent header.", [("u", "gw", "GET /checkout"), ("gw", "a", "traceparent 4bf9")]),
        S("Propagate", "Every hop adds a span", "Each service passes the header on and records its own span.", [("a", "b", "4bf9"), ("b", "db", "4bf9")]),
        S("Find the slow part", "One trace, end to end", "The trace shows 900 ms total; 800 ms is the DB call in Payments.", [], {"db": ("hot", "800 ms span")}),
        S("Join with logs", "Same ID in logs", "Search logs for 4bf9 to see the exact query and error.", [], {"b": ("active", "logs: 4bf9")}),
    ])

SCENES[(27, 2)] = dict(
    nodes=[N("fis", "fn", 0, 2, "Chaos tool", "AWS FIS"), N("a1", "server", 4, 0, "AZ-a nodes"), N("a2", "server", 4, 2, "AZ-b nodes"), N("a3", "server", 4, 4, "AZ-c nodes"),
           N("mon", "monitor", 8, 2, "SLO dashboard")],
    links=[["fis", "a2"], ["a1", "mon"], ["a2", "mon"], ["a3", "mon"]],
    steps=[
        S("Hypothesis", "Say what should happen", "\"If AZ-b fails, error rate stays below 1%.\" Set a stop condition.", [], {"mon": ("ok", "errors 0.1%")}),
        S("Inject", "Break one AZ", "The tool stops the nodes in AZ-b, in staging first.", [("fis", "a2", "stop", "down")], {"a2": ("down", "AZ-b lost")}),
        S("Observe", "Watch the SLO", "Traffic moves to AZ-a and AZ-c. Errors rise to 0.4% for 30 s, then recover.", [("a1", "mon", "metrics"), ("a3", "mon", "metrics")], {"mon": ("hot", "0.4% peak")}),
        S("Learn", "Fix what you found", "Retries were too aggressive. Fix it and run the experiment again.", [], {"a2": ("ok", "restored"), "mon": ("ok", "")}),
    ])

SCENES[(28, 1)] = dict(
    nodes=[N("d", "service", 4, 2.5, "Your design"), N("p1", "region", 0, 0, "Operational excellence"), N("p2", "lock", 4, -0.5, "Security"), N("p3", "server", 8, 0, "Reliability"),
           N("p4", "fn", 8, 5, "Performance"), N("p5", "cache", 4, 5.5, "Cost"), N("p6", "region", 0, 5, "Sustainability")],
    links=[["d", "p1"], ["d", "p2"], ["d", "p3"], ["d", "p4"], ["d", "p5"], ["d", "p6"]],
    steps=[
        S("Review by pillar", "Six questions", "Check the design against each pillar.", [("d", "p1", "runbooks?"), ("d", "p2", "least privilege?")]),
        S("Reliability and performance", "Fail and scale", "Multi-AZ? Auto scaling? Load tested?", [("d", "p3", "multi-AZ?"), ("d", "p4", "p95?")], {"p3": ("ok", "✓"), "p4": ("hot", "test it")}),
        S("Cost and sustainability", "Spend and waste", "Rightsized? Idle resources off? Graviton?", [("d", "p5", "unit cost?"), ("d", "p6", "idle?")], {"p5": ("hot", "Savings Plan")}),
    ])

SCENES[(28, 2)] = dict(
    nodes=[N("ctx", "storage", 0, 2, "Context"), N("opt", "service", 3.5, 0, "Option A", "pgvector"), N("opt2", "service", 3.5, 4, "Option B", "OpenSearch"),
           N("dec", "lock", 7, 2, "Decision"), N("con", "monitor", 10.5, 2, "Consequences")],
    links=[["ctx", "opt"], ["ctx", "opt2"], ["opt", "dec"], ["opt2", "dec"], ["dec", "con"]],
    steps=[
        S("Context", "Why we need to decide", "We need vector search for 50k docs with SQL filters, on a small budget.", [("ctx", "opt", "fits?"), ("ctx", "opt2", "fits?")]),
        S("Options", "Compare trade-offs", "pgvector: reuse Postgres, simpler. OpenSearch: hybrid search at scale, more cost.", [], {"opt": ("ok", "cheaper"), "opt2": ("hot", "more ops")}),
        S("Decision", "Write it down", "We choose pgvector for now.", [("opt", "dec", "chosen")], {"dec": ("ok", "ADR-003"), "opt2": ("dim", "")}),
        S("Consequences", "What we accept", "Revisit at 5M vectors. Monitor p95 query time.", [("dec", "con", "revisit at 5M")], {"con": ("active", "review date")}),
    ])

SCENES[(29, 1)] = dict(
    nodes=[N("req", "user", 0, 2, "1,000 questions"), N("ret", "vector", 3.5, 0, "Retrieval", "$0.02"), N("gen", "llm", 3.5, 4, "Generation", "$0.90"),
           N("inf", "server", 7, 2, "Infra share", "$0.30"), N("tot", "monitor", 10.5, 2, "Unit cost", "$1.22 / 1k")],
    links=[["req", "ret"], ["req", "gen"], ["req", "inf"], ["ret", "tot"], ["gen", "tot"], ["inf", "tot"]],
    steps=[
        S("Break down the cost", "Per unit of value", "Measure cost per 1,000 answered questions, not just the monthly bill.", [("req", "ret", "embed+search"), ("req", "gen", "tokens"), ("req", "inf", "compute")]),
        S("Find the big part", "Generation dominates", "Generation is ~75% of the unit cost.", [("gen", "tot", "$0.90", "hot")], {"gen": ("hot", "75%")}),
        S("Act", "Design for the target", "Use a smaller model for easy questions and cache common answers.", [("gen", "tot", "$0.40", "ok")], {"gen": ("ok", "−55%"), "tot": ("ok", "$0.72 / 1k")}),
    ])

SCENES[(29, 2)] = dict(
    nodes=[N("app", "service", 0, 2, "App logs"), N("hot", "disk", 3.5, 2, "Hot", "CloudWatch 14 d"), N("warm", "storage", 7, 2, "Warm", "S3 Standard-IA"), N("cold", "storage", 10.5, 2, "Cold", "Glacier"), N("del", "lock", 14, 2, "Delete", "after 1 y")],
    links=[["app", "hot"], ["hot", "warm"], ["warm", "cold"], ["cold", "del"]],
    steps=[
        S("Hot", "Fast, expensive", "New logs go to the hot tier for search during incidents.", [("app", "hot", "logs")], {"hot": ("ok", "fast search")}),
        S("Warm", "Cheaper, still online", "After 14 days, export to S3 Standard-IA.", [("hot", "warm", "day 14")], {"warm": ("ok", "Athena")}),
        S("Cold", "Archive", "After 90 days, lifecycle rules move them to Glacier.", [("warm", "cold", "day 90")], {"cold": ("ok", "hours to restore")}),
        S("Delete", "By policy", "After 1 year, delete — retention is a compliance rule too.", [("cold", "del", "day 365")], {"del": ("active", "expired")}),
    ])

SCENES[(30, 1)] = dict(
    nodes=[N("q", "client", 0, 2, "Lookup", "key?"), N("bf", "vector", 4, 2, "Bloom filter", "bit array"), N("db", "db", 8, 2, "Database")],
    links=[["q", "bf"], ["bf", "db"]],
    steps=[
        S("Definitely not", "Skip the DB", "The key's hash bits are not all set: the key is surely absent. No DB read.", [("q", "bf", "user:999"), ("bf", "q", "NO", "ok")], {"bf": ("ok", "0 at bit 7")}),
        S("Maybe", "Check the DB", "All bits are set: the key may exist. Read the DB.", [("q", "bf", "user:42"), ("bf", "db", "maybe → read"), ("db", "q", "found")], {"bf": ("hot", "maybe")}),
        S("False positive", "Rare and cheap", "Sometimes all bits are set by other keys; the DB read finds nothing. Size the filter for the error rate you accept.", [("q", "bf", "user:7"), ("bf", "db", "maybe"), ("db", "q", "not found", "hot")]),
    ])

SCENES[(30, 2)] = dict(
    nodes=[N("c", "client", 0, 2, "Write"), N("wal", "stream", 4, 0, "WAL", "append-only"), N("data", "db", 4, 4, "Data files"), N("rep", "db", 8, 0, "Replica")],
    links=[["c", "wal"], ["wal", "data"], ["wal", "rep"]],
    steps=[
        S("Log first", "Append, then fsync", "The change is appended to the WAL and flushed to disk. Then the write is confirmed.", [("c", "wal", "UPDATE x=5"), ("wal", "c", "commit", "ok")], {"wal": ("ok", "LSN 1042")}),
        S("Apply later", "Data files catch up", "Data pages are written in the background (checkpoints).", [("wal", "data", "checkpoint")], {"data": ("ok", "")}),
        S("Crash", "Replay to recover", "After a crash, the DB replays the WAL from the last checkpoint. Nothing committed is lost.", [("wal", "data", "replay", "hot")], {"data": ("hot", "recovering")}),
        S("Replication", "Ship the log", "Replicas stream the same WAL. Lag is measured in log position (LSN).", [("wal", "rep", "stream LSN")], {"rep": ("ok", "LSN 1040"), "data": ("ok", "")}),
    ])
