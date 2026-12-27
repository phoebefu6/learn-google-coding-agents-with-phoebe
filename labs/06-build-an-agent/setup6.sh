#!/usr/bin/env bash
# Session 6: Agents CLI, a small project on Google Cloud, a budget alert, and an exam. Safe to run again: your results stay.
set -uo pipefail
LAB="$HOME/pellworth-check"
LOG="$LAB/setup6.log"
VERSION=1.19.0
export UV_CACHE_DIR=/tmp/pellworth-uv CLOUDSDK_CORE_DISABLE_PROMPTS=1
say()  { echo; echo "== $1"; }
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
# try TIMES COMMAND...: a new project or product can take a minute to exist everywhere, so ask again.
try() {
  local times=$1 i; shift
  for i in $(seq "$times"); do
    "$@" >> "$LOG" 2>&1 && return 0
    [ "$i" -lt "$times" ] && sleep 10
  done
  return 1
}
[ -d "$LAB/old/.git" ] && [ -f "$LAB/env.sh" ] || { echo "STOPPED: the folder from session 1 is missing. Do session 1 first"; exit 1; }
for f in desk.py exam.py; do [ -s "$LAB/$f" ] || stop "$f is missing. Copy it from the page first"; done
cd "$LAB" || exit 1
unset PROJECT_ID BILLING_ACCOUNT
touch cloud.sh && source ./cloud.sh

say "1 of 5  Who and what pays"
echo "Signed in as $(gcloud config get-value account 2>/dev/null)"
read -r -p "Is that your personal account? Type y or n: " yes
[ "$yes" = "y" ] || stop "Switch to a browser profile with your personal account"
if [ -z "${BILLING_ACCOUNT:-}" ]; then
  ids=(); names=()
  while IFS=$'\t' read -r id name; do
    [ -n "$id" ] && ids+=("${id#billingAccounts/}") && names+=("$name")
  done < <(gcloud billing accounts list --filter=open=true --format='value(name,displayName)' 2>> "$LOG")
  [ "${#ids[@]}" -gt 0 ] || stop "No open billing account found. Create one in the billing console"
  for i in "${!ids[@]}"; do echo "  $((i + 1))) ${names[$i]}"; done
  read -r -p "Which billing account is your personal one? Type its number: " n
  [[ "$n" =~ ^[1-9][0-9]*$ ]] && [ "$n" -le "${#ids[@]}" ] || stop "That number is not on the list"
  BILLING_ACCOUNT="${ids[$((n - 1))]}"
fi

say "2 of 5  Agents CLI $VERSION (1 to 3 minutes)"
installed() { [ "$(tools/bin/agents-cli --version 2>> "$LOG" | grep -o '[0-9][0-9.]*' | tail -1)" = "$VERSION" ]; }
if ! installed; then
  free=$(df -Pm "$HOME" | awk 'NR==2 {print $4}')
  if [ "$free" -lt 1900 ]; then
    echo "Only $free MB are free in your home folder, and this session needs about 1900. Your biggest folders:"
    du -sm "$HOME"/* "$HOME"/.[!.]* 2>/dev/null | sort -rn | head -5
    stop "Make some room first"
  fi
  get_tools() { python3 -m venv tools && tools/bin/pip install -q --no-cache-dir "google-agents-cli==$VERSION" uv && installed; }
  try 2 get_tools || stop "Agents CLI was not installed. It needs Python 3.11 or newer"
fi
mkdir -p "$HOME/.local/bin" build/.agents/skills exam
for t in agents-cli uv uvx; do ln -sf "$LAB/tools/bin/$t" "$HOME/.local/bin/$t"; done
# Its skills come inside the same package, so skills and commands have the same version. They work only in this folder.
skills=$(tools/bin/python -c 'import google.agents.cli as g; print(list(g.__path__)[0] + "/skills/data")' 2>> "$LOG")
[ -d "$skills" ] || stop "The skills of Agents CLI were not found"
cp -R "$skills"/google-agents-cli-* build/.agents/skills/ || stop "The skills were not copied"
echo "Ready, with $(ls build/.agents/skills | wc -l | tr -d ' ') skills for Antigravity"

say "3 of 5  Project, billing and a budget alert (1 to 3 minutes)"
state=""
[ -n "${PROJECT_ID:-}" ] && state=$(gcloud projects describe "$PROJECT_ID" --format='value(lifecycleState)' 2>> "$LOG")
if [ -z "${PROJECT_ID:-}" ] || [ "$state" = "DELETE_REQUESTED" ]; then
  PROJECT_ID="pellworth-check-$(openssl rand -hex 3)"; state=""
fi
cat > cloud.sh <<EOF
export PROJECT_ID=$PROJECT_ID
export REGION=us-central1
export BILLING_ACCOUNT=$BILLING_ACCOUNT
EOF
source ./cloud.sh
[ "$state" = "ACTIVE" ] || try 1 gcloud projects create "$PROJECT_ID" --name="Pellworth Check" || stop "The project was not created"
try 1 gcloud config set project "$PROJECT_ID" || stop "The project was not selected"
try 3 gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ACCOUNT" || stop "Billing was not linked"
try 3 gcloud services enable aiplatform.googleapis.com billingbudgets.googleapis.com cloudresourcemanager.googleapis.com \
  run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com iam.googleapis.com storage.googleapis.com \
  telemetry.googleapis.com cloudtrace.googleapis.com logging.googleapis.com || stop "The products were not switched on"
have_alert() {
  gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" --format='value(displayName)' 2>> "$LOG" | grep -qx "$PROJECT_ID-alert"
}
# 10 is in your billing currency. Credits are left out, so they cannot hide the spending.
make_alert() {
  have_alert || gcloud billing budgets create --billing-account="$BILLING_ACCOUNT" \
    --display-name="$PROJECT_ID-alert" --budget-amount=10 --calendar-period=month \
    --filter-projects="projects/$PROJECT_ID" --credit-types-treatment=exclude-all-credits \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0,basis=forecasted-spend
}
try 12 make_alert || stop "The budget alert was not created"
echo "The project is ready, with an alert at 10"

say "4 of 5  Two identities: one builds, one answers"
at="$PROJECT_ID.iam.gserviceaccount.com"
desk_account() { gcloud iam service-accounts describe "order-desk@$at" || gcloud iam service-accounts create order-desk --display-name="Order desk"; }
try 6 desk_account || stop "The identity of the order desk was not created"
role() {
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$1" --role="roles/$2" --condition=None --format=none
}
# The desk may ask Gemini and write its own records. Nothing else.
for r in aiplatform.user telemetry.tracesWriter logging.logWriter monitoring.metricWriter serviceusage.serviceUsageConsumer; do
  try 12 role "order-desk@$at" "$r" || stop "The order desk did not get the role $r"
done
number=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)' 2>> "$LOG")
try 12 role "$number-compute@developer.gserviceaccount.com" run.builder || stop "The builder did not get its role"
echo "Ready"

say "5 of 5  300 orders, a wish list and an exam"
python3 -B desk.py prepare || stop "The files for the order desk were not written"
echo
echo "READY"
