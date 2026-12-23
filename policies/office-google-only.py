# office-google-only: who may sign in to DOST NM Sign-in with Google.
# Bound to default-source-enrollment and default-source-authentication (mode ALL).
# - office accounts (@region10.dost.gov.ph) are allowed, except shared unit mailboxes;
# - a shared mailbox is allowed only if MIS made an SSO account for it (mis, clientcare);
# - a personal e-mail is allowed only for an active user in personal-email-approved.
DOMAIN = "region10.dost.gov.ph"
SHARED = {
    "accounting",
    "budget",
    "bukidnon",
    "camiguin",
    "cashier",
    "cest",
    "cestbukidnon",
    "cestcamiguin",
    "cestlanaodelnorte",
    "cestmisocc",
    "cestmisor",
    "clientcare",
    "consultancy",
    "consultancycamiguin",
    "consultancyldn",
    "consultancymisocc",
    "consultancymisor",
    "ctbukidnon",
    "drrm",
    "fobsec",
    "gates",
    "hr",
    "ifwdph",
    "info",
    "jobs",
    "kawayanihan_gwr",
    "lanaodelnorte",
    "mis",
    "misocc",
    "misor",
    "mmfpf",
    "normincieerd",
    "normincohrd",
    "normincohrd_rec",
    "oneexpert",
    "ord",
    "outgoing",
    "pmeq",
    "recordscustodian",
    "redihalal",
    "rrdicsecretariat",
    "rstl-cro",
    "rstl-met",
    "rstl-mic",
    "rstl-shl",
    "sarai.normin",
    "scholarship",
    "setup",
    "setupbukidnon",
    "setupcamiguin",
    "setuplanaodelnorte",
    "setupmisor",
    "sscp",
    "supply",
    "tsdemds",
    "zoom1",
    "zoom2",
}

info = request.context.get("oauth_userinfo") or {}
email = (info.get("email") or "").lower()
verified = info.get("verified_email") or info.get("email_verified")
if not verified or not email:
    ak_message("Your Google e-mail address is not verified.")
    return False

linked = request.context.get("pending_user")
if linked and (getattr(linked, "email", "") or "").lower() != email:
    ak_message("This Google account was linked to someone else. Please ask MIS to update your SSO account.")
    return False

local, _, domain = email.partition("@")
if info.get("hd") == DOMAIN and domain == DOMAIN:
    if local in SHARED:
        if ak_user_by(email__iexact=email, is_active=True):
            return True
        ak_message("This is a shared unit mailbox. Please sign in with your own @region10.dost.gov.ph Google account.")
        return False
    return True

user = ak_user_by(email__iexact=email, is_active=True)
if user and ak_is_group_member(user, name="personal-email-approved"):
    return True
ak_message("Please sign in with your @region10.dost.gov.ph Google account. No office account? Ask MIS.")
return False
