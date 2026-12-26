#!/bin/bash
# The first run builds the bench, then the site. Later runs only start it.
# A run that stops halfway continues from the last finished stage.
set -euo pipefail

FRAPPE_TAG=v15.132.1
FRAPPE_COMMIT=bbf0eab21ae92782fca79434a4aea45627759115
HELPDESK_TAG=v15.3.1
HELPDESK_COMMIT=4d85375e4ef6835b54c064d2e5ecef2ab6aa644b
# Telephony has no release tags, so it is pinned by commit only.
TELEPHONY_COMMIT=ce3eed5283b4145c4d9fd9e79f3fc24aff0a5896

SITE=helpdesk.localhost
DATA=/home/frappe/data
BENCH=$DATA/frappe-bench
BENCH_READY=$DATA/.bench-ready
SITE_READY=$DATA/.site-ready

check_commit() {
    local actual
    actual=$(git -C "apps/$1" rev-parse HEAD)
    if [ "$actual" != "$2" ]; then
        echo "$1 is at $actual but $2 was expected" >&2
        exit 1
    fi
}

build_bench() {
    rm -rf "$BENCH"
    cd "$DATA"
    bench init --skip-redis-config-generation --frappe-branch "$FRAPPE_TAG" frappe-bench
    cd "$BENCH"
    check_commit frappe "$FRAPPE_COMMIT"

    bench set-mariadb-host mariadb
    bench set-redis-cache-host redis://redis:6379
    bench set-redis-queue-host redis://redis:6379
    bench set-redis-socketio-host redis://redis:6379

    # Redis runs in its own container. The asset watcher is not needed.
    sed -i '/redis/d; /watch/d' Procfile

    # bench can only clone a branch or tag, so give the pinned commit a branch name.
    rm -rf /tmp/telephony
    git clone https://github.com/frappe/telephony /tmp/telephony
    git -C /tmp/telephony checkout -B pinned "$TELEPHONY_COMMIT"
    bench get-app --branch pinned /tmp/telephony
    check_commit telephony "$TELEPHONY_COMMIT"

    bench get-app --branch "$HELPDESK_TAG" https://github.com/frappe/helpdesk
    check_commit helpdesk "$HELPDESK_COMMIT"

    # Our own app is used straight from this repository.
    ln -sfn /workspace/campus_helpdesk apps/campus_helpdesk
    bench pip install -e apps/campus_helpdesk
    printf '\ncampus_helpdesk\n' >> sites/apps.txt
    sed -i '/^$/d' sites/apps.txt
}

build_site() {
    # --force replaces a site left behind by a run that stopped halfway.
    bench new-site "$SITE" \
        --force \
        --mariadb-root-password "$DB_ROOT_PASSWORD" \
        --admin-password "$ADMIN_PASSWORD" \
        --mariadb-user-host-login-scope='%'

    bench --site "$SITE" install-app telephony
    bench --site "$SITE" install-app helpdesk
    bench --site "$SITE" install-app campus_helpdesk
    bench --site "$SITE" set-config mute_emails 1
    # Needed only for the check that makes a history write fail on purpose.
    bench set-config -g server_script_enabled 1
    bench --site "$SITE" clear-cache
    bench use "$SITE"
}

# The database client asks for TLS, which this local database does not offer.
printf '[client]\nskip-ssl\n' > ~/.my.cnf

sudo chown frappe:frappe "$DATA"
if [ ! -f "$BENCH_READY" ]; then
    build_bench
    touch "$BENCH_READY"
fi

cd "$BENCH"
if [ ! -f "$SITE_READY" ]; then
    build_site
    touch "$SITE_READY"
fi

exec bench start
