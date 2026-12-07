What broke: normalize_city alias lookup and dedupe keys were case-sensitive; min_years used the last digit, so "0-2 yrs"/"1-3 years" were misread and freshers dropped from the feed.
Fixes: alias lookup via lowercased city; dedupe on lowercased company/title/city; min_years returns the smallest parsed number.
Backend: added search(jobs, city=None, role_contains=None, fresher_only=True) in jobfeed/feed.py (title substring, normalized city, newest-first) and FastAPI GET /jobs?city=&q=&fresher_only= in jobfeed/api.py.
Avoided: no Frontend/deploy; no DB or framework rewrite; no URL-based dedupe (keys stay company/title/city); search does not call fresher_feed/dedupe — filters in place and returns shallow copies.
