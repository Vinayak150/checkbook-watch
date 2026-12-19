# Checkbook Watch

A 30-day public-data observation exercise for [Open Checkbook BR](https://data.brla.gov/d/7qhq-wwsg), published by City-Parish Finance, Baton Rouge.

Each daily snapshot stores a timestamp, source metadata and sorted SHA-256 fingerprints of publicly reported invoice identities, line details and statuses. The collector does not publish the underlying rows. Hashes can be matched against the public dataset and are not a guarantee of anonymity.

Day 0 checks collection. Days 1–30 each have a six-hour sampling window, starting December 19, 2026 at 20:45:50 UTC. Retries cannot replace existing files. The last window closes January 18, 2027 at 02:45:50 UTC. Missed windows remain missing. Changes indicate observed reporting differences, without establishing when a transaction occurred.
