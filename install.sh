#!/usr/bin/env bash
set -euo pipefail
BASE_URL="__BASE_URL__"
TOKEN="__TOKEN__"
PREFIX="${NETSHARE_PREFIX:-$HOME/.local/bin}"
mkdir -p "$PREFIX"
curl --fail --proto '=https' --tlsv1.2 -sS "$BASE_URL/client.py" -o "$PREFIX/netshare-client.py"
chmod 700 "$PREFIX/netshare-client.py"
cat > "$PREFIX/netshare" <<EOF
#!/usr/bin/env bash
exec python3 "$PREFIX/netshare-client.py" --server "$BASE_URL" --token "$TOKEN" "\$@"
EOF
chmod 700 "$PREFIX/netshare"
echo "netshare installato in $PREFIX/netshare"
echo "Esempio: $PREFIX/netshare --kind web --target 1.1.1.1:53"
