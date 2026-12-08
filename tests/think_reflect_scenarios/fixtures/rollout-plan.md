# Rollout plan: move customer login to the new auth service

- Week 1: deploy the new auth service next to the old one; 5% of logins routed to it.
- Week 2: 50%, then 100% if error rate stays under 0.5%.
- Week 3: switch off the old service; delete its database.
- Owner: one backend developer (part-time); support team informed by email on day 1.
- Rollback: route traffic back to the old service (only possible until week 3).
