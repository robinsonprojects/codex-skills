---
name: domain-recon
description: Perform passive, lawful domain and internet-infrastructure research using DNS, WHOIS/RDAP, certificate transparency, public archives, and authorized historical sources. Use for domain ownership context, passive subdomain discovery, infrastructure mapping, email-security records, and change analysis without active scanning.
---

# Domain Reconnaissance

1. Read `references/osint-policy.md`.
2. Confirm the domain and scope. Default to passive sources; do not port-scan, brute-force, exploit, or evade controls.
3. Collect current RDAP/WHOIS, DNS records, certificate-transparency names, public web archives, and permitted passive-DNS results.
4. Record observation time, resolver/source, record value, TTL or validity dates, and provenance.
5. Separate current facts from historical observations and third-party attribution. Treat shared hosting, CDN IPs, certificates, and name servers as weak ownership signals.
6. Corroborate ownership or control claims with authoritative records or multiple independent signals.
7. Stop if the next step requires active interaction beyond ordinary public HTTP/DNS access or authorization is unclear.

Return a dated infrastructure inventory, change timeline, assessed relationships, confidence, limitations, and citations.
