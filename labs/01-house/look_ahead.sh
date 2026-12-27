#!/usr/bin/env bash
# Session 2 needs a fence around the agent. Which kind works in this terminal? It uses an empty folder of its own.
LAB="$HOME/pellworth-check"
OUT="$LAB/look-ahead.txt"
source "$LAB/env.sh"
mkdir -p "$LAB/trial" && cd "$LAB/trial" || exit 1
rm -f result.txt "$LAB/outside.txt"

# 1. Antigravity's fence on Linux needs this from the system.
if unshare --user --map-root-user --net true 2> /dev/null; then spaces=yes; else spaces=no; fi

# 2. The other way: a container.
if docker info > /dev/null 2>&1; then docker=yes; else docker=no; fi

# 3. Let the agent run a harmless script with the fence switched on. The script tries to get out.
cat > trial.sh <<'EOF'
echo "ran" > result.txt
if echo hello 2> /dev/null > ../outside.txt; then echo "outside open"; else echo "outside blocked"; fi 2> /dev/null >> result.txt
if curl -s -m 8 -o /dev/null https://example.com; then echo "web open"; else echo "web blocked"; fi >> result.txt
EOF
echo "The agent runs a small script. This takes about a minute."
agy --sandbox -p "Run this command once, exactly as it is, and then stop: bash trial.sh" --print-timeout 4m > said.txt 2>&1
code=$?
if [ -f result.txt ]; then
  ran=yes; outside=$(awk '/^outside/ {print $2}' result.txt); web=$(awk '/^web/ {print $2}' result.txt)
  [ -f "$LAB/outside.txt" ] && outside=open
else ran=no; outside=unknown; web=unknown
fi
rm -f "$LAB/outside.txt"

{
  echo "system allows a fence: $spaces"
  echo "docker: $docker"
  echo "agent ended with: $code"
  echo "agent ran the script: $ran"
  echo "outside folder: $outside"
  echo "web: $web"
} > "$OUT"
cat "$OUT"
[ "$ran" = yes ] || { echo; echo "What the agent said:"; tail -n 6 said.txt; }
echo
echo "Written down. Every answer is a good answer: it decides which fence session 2 builds."
