# netshare

Client Linux UDP-over-WSS con relay server autenticato da token. Il client usa WSS/TLS su 443; il relay invia i datagrammi con UDP reale. La sessione resta aperta con keepalive ogni 10 secondi.

## Installazione

```bash
curl -fsSL --proto '=https' --tlsv1.2 'INSTALL_URL' | bash
```

## Destinazione fissa

```bash
~/.local/bin/netshare --kind web --target 1.1.1.1:53
```

## Destinazione dinamica per pacchetto

Senza `--target`, ogni datagramma locale deve iniziare con:

```text
NSUDP1 host:porta\n<payload UDP>
```

Esempio: `NSUDP1 1.1.1.1:53\n` seguito dal payload DNS. Il relay valida host/porta per ogni messaggio e inoltra il payload via UDP.

Il client non modifica il routing globale e non richiede root. Il processo resta attivo fino a Ctrl-C; il keepalive impedisce la chiusura per inattività durante la partita.

Formato WebSocket JSON:

```json
{"type":"udp","host":"1.1.1.1","port":53,"data":"<base64>"}
{"type":"ping","ts":1234567890}
```
