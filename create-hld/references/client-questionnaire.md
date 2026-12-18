# Standard client questionnaire - asked of every new client

Ask these at the start of every engagement (send as a sheet or go through them in a call). In the HLD,
Appendix C shows each question as **Answered** (answer + source), **Assumed** (value used, listed in G.5) or
**Open** (raised in G.3). IDs are fixed so answers can be reused across documents.

## Q-HOST Hosting and infrastructure
- **Q-HOST-01** Where should the system be hosted: the client's cloud account (which provider), the vendor's account, or the client's own servers?
- **Q-HOST-02** Which region or data-centre location? Must data stay in the country?
- **Q-HOST-03** Who pays for and owns the cloud account or servers, and who operates them after go-live?
- **Q-HOST-04** Should the system be reachable from the internet, or only from the client's network / VPN?
- **Q-HOST-05** Are there standard images, operating systems, database products or tools the client requires?

## Q-ENV Environments
- **Q-ENV-01** Which environments are needed (development, test / UAT, production, training)? Who may access each?
- **Q-ENV-02** May production data be copied into test environments (masked or not)?

## Q-IAM Identity and sign-in
- **Q-IAM-01** Does the client have an identity provider for single sign-on (product, SAML 2.0 / OIDC)? Should external users (dealers, partners) use it too?
- **Q-IAM-02** Password policy, multi-factor authentication, and session time-out requirements.
- **Q-IAM-03** How are users added and removed (by the client's admin, self-registration, HR feed)?

## Q-SEC Security and compliance
- **Q-SEC-01** Which security standards apply (OWASP Top 10 edition, ISO 27001, client policy)? Is a VAPT required before go-live, and who arranges it?
- **Q-SEC-02** Which data-protection laws apply (for example DPDP Act 2023, GDPR)? Is any personal or sensitive data stored?
- **Q-SEC-03** Encryption, key-management and audit-log requirements; who may read the audit log?

## Q-INT Integrations
- **Q-INT-01** List every system to connect to: purpose, direction, owner, technology (API, file, database), test system available?
- **Q-INT-02** Network route to each (internet, VPN, private link) and who sets it up.
- **Q-INT-03** E-mail, SMS, WhatsApp or other channels: provider, account owner, sender IDs and template approval.
- **Q-INT-04** Is any data to be migrated from an existing system? Volume, format, one-time or ongoing?

## Q-VOL Users, volumes and performance
- **Q-VOL-01** Number of named users and users at the same time; peak periods (day of week, month end).
- **Q-VOL-02** Data volumes: records per day / month, file sizes, growth per year.
- **Q-VOL-03** Response-time expectations for screens, reports and batch jobs.

## Q-AVL Availability, backup and recovery
- **Q-AVL-01** Required availability and support hours (for example 99.5% in business hours).
- **Q-AVL-02** Maximum data loss (RPO) and time to restore (RTO) the client accepts; is a disaster-recovery site needed?
- **Q-AVL-03** Retention periods for business records, documents, logs and backups.

## Q-DEV DevOps and hand-over
- **Q-DEV-01** Where should the source code live (client's Git, vendor's Git) and when is it handed over?
- **Q-DEV-02** Required CI/CD tool or none (Jenkins, GitHub Actions, Azure DevOps, GitLab)?
- **Q-DEV-03** Release windows, change-approval process and who approves production releases.

## Q-OPS Support and operations
- **Q-OPS-01** Support model after go-live: hypercare length, service levels, who receives alerts.
- **Q-OPS-02** Monitoring tools the client already uses; should the system feed them?

## Q-UX Branding, devices and accessibility
- **Q-UX-01** Brand guidelines or design system to follow; logo and colours.
- **Q-UX-02** Devices and browsers to support (desktop, tablet, phone; browser versions).
- **Q-UX-03** Accessibility or government guidelines that apply (WCAG 2.1 AA, GIGW).
- **Q-UX-04** Languages needed on screens and in messages.
