#!/bin/bash
# Runs a function of the campus_helpdesk app: bash /workspace/bench.sh api_user.create
set -euo pipefail
cd /home/frappe/data/frappe-bench
exec bench --site helpdesk.localhost execute "campus_helpdesk.$1"
