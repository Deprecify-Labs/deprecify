"""`deprecify ui`: a dashboard on your own machine, for one repository.

* `report`: the page's data, the same JSON as `scan --json` and `check --json`, plus a
  summary per API
* `state`:  the latest scan, run again in the background when the page asks for it
* `server`: the web app: token check, security headers, and the page's few routes
* `serve`:  picks a port on 127.0.0.1, starts the server and opens the browser
* `static`: the page itself, plain HTML, CSS and JavaScript, with no build step and
  nothing fetched from the web

Needs the `ui` extra (deprecify/extras.py says how to add it).
"""
