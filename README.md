# sso: DOST Northern Mindanao single sign-on

One Google sign-in for all office systems, at **https://sso.region10.dost.gov.ph**
(office network and VPN only).

Built on [Authentik](https://goauthentik.io) 2026.11.1, an open-source identity provider,
running in Docker Compose on dostx-sv2 under `/srv/sso`.

## How it fits together

```
Staff browser ──► office system (DTS, HRMIS, …) ──"Sign in with DOST NM"──► sso.region10.dost.gov.ph
                                                                              │
                                                                "Sign in with Google" (office account)
                                                                              │
                     office system ◄── user's e-mail, name, groups (OIDC) ◄───┘
```

- Google only proves who the person is. Authentik decides who may open which system.
- Systems keep their own accounts; on first SSO sign-in an account is matched **by e-mail only**
  (never by name), or created if the system allows it.
- Each system keeps one local break-glass admin that does not depend on SSO.
- The public DNS name exists for the HTTPS certificate and because Google only returns
  browsers to HTTPS addresses on a public domain. The page itself refuses visitors from
  outside the office and VPN (403).

## Who can sign in

| Who | How |
|---|---|
| Staff with `@region10.dost.gov.ph` | Automatic account on first sign-in |
| Staff without an office e-mail | Personal Gmail, only after an admin approves it |
| Shared unit mailboxes | Refused |
| Anyone else | Refused |

Access per system is set by groups in the Authentik admin
(DTS and HRMIS: everyone; ISPMS and CSS: admin pages only, for named admins).

## Files

| Path | What |
|---|---|
| `compose.yaml` | Authentik server, worker and PostgreSQL 16 |
| `.env.example` | Settings template (real `.env` lives only on the server) |
| `nginx/` | Host Nginx site for `sso.region10.dost.gov.ph` |
| `dnsmasq/sso.conf` | Office DNS entry pointing the name at 172.16.0.2 |
| `scripts/db-dump.sh` | Nightly database dump for restic |
| `custom-templates/` | Optional e-mail/page templates |
| `DEPLOYMENT.md` | Install, upgrade, backup and restore steps |

Not in Git: `.env`, `data/` (uploaded logos, media), `certs/`, `backups/`.

## Where things are

- Admin: https://sso.region10.dost.gov.ph/if/admin/ (break-glass account `akadmin`, password in the office vault)
- Port: 127.0.0.1:8143 (behind host Nginx)
- E-mail: through mailgw as system `sso`, sent from `mis@region10.dost.gov.ph`
- Google sign-in client: Cloud project `wired-benefit-396708` (owner `mis@region10.dost.gov.ph`),
  redirect URI `https://sso.region10.dost.gov.ph/source/oauth/callback/google/`
