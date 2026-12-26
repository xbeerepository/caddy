# caddy

Pack XBee qui installe [Caddy](https://caddyserver.com) 2.11.9 et la commande
`caddy-proxy`. Elle publie en HTTPS une application qui écoute sur la même
machine ; le certificat est obtenu et renouvelé automatiquement.

## Utilisation

Dans le pack de l'application :

```yaml
require: ubuntu:24.04
dependency: caddy
in:
  domain: localhost
volume:
  - /var/lib/caddy
up: |
  # démarrer ici l'application sur 127.0.0.1:8080
  caddy-proxy start {{ .domain }} 8080
boot: caddy-proxy resume
health: caddy-proxy check
down: caddy-proxy stop
```

- **`/var/lib/caddy` doit être déclaré par le pack de l'application** : il contient
  le certificat et ses clés. Dans l'environnement, associez-le à un volume pour le
  garder après `xbee delete` ; Let's Encrypt limite le nombre de certificats.
- L'application doit écouter sur `127.0.0.1` et ne pas déclarer son `port`. Avec
  `expose-ports: true`, seuls les ports 80 et 443 de ce pack sont alors ouverts.
- `boot` est utilisé à la place de `up` quand la machine redémarre seule (XBee 0.1.12
  ou plus récent). `caddy-proxy resume` reprend la configuration enregistrée, sans
  avoir besoin du mot de passe. Ajoutez-y aussi le lancement de votre application.
- `health` permet à la machine de relancer une application en panne (XBee 0.1.15 ou plus
  récent ; retirez cette ligne avec une version antérieure). `caddy-proxy check` ne
  vérifie que Caddy : ajoutez-y une vérification de votre application.
- Les ports 80 et 443 doivent être ouverts à tous et le domaine doit désigner la
  machine. Utilisez une adresse fixe (`externalIp: reserved` sur Scaleway).
- `localhost` donne un certificat local, pour les essais avec Docker.

## Mot de passe

Le site entier est protégé si `CADDY_PROXY_USER` et `CADDY_PROXY_PASSWORD` sont
définis au lancement de `caddy-proxy start`. Passez le mot de passe par `secret-env`.
Seule son empreinte est enregistrée.

[`examples/notes`](examples/notes) contient une application complète, avec ses
données et un mot de passe. Il nécessite XBee 0.1.15 ou plus récent.

## Limites

- Ubuntu et Debian seulement.
- Un domaine par machine, HTTP/1.1 et HTTP/2.
- Avec Docker, `boot` et `health` ne sont pas utilisés : Caddy est relancé par `xbee up`.
- Pour changer de version, modifier `xbee.version` et les deux empreintes `sha256`.
- L'archive arm64 n'a pas été testée.
