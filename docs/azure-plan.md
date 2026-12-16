# Azure plan for it-incident-analytics

How this project would run on Azure: who manages what, where it lives, and how it is organized.
Written for AZ-900 practice (tickets w1-az1 and w1-az2). The real Azure build comes in Week 6.

## A. Who manages what (shared responsibility)

| # | Piece of the project | Service model | Who patches the OS | Still mine |

 A1 : `incidents.db` on an Azure Virtual Machine running SQL | IaaS | Me | OS, database, data, access |
 A2 : The same data in Azure SQL Database | PaaS | Microsoft | Data, access |
 A3 : Sharing the dashboard through Power BI Service | SaaS | Microsoft | Data, who the report is shared with |

In every model, **my data and who can access it** stay my job.

## B. Where it lives

| # | Scenario | Answer |

 B1 : One Toronto datacentre loses power | **Availability zones** keep the app running. The other datacentres in the region carry on. |
 B2 : Data must stay in Canada | Primary: **Canada Central** (Toronto). Disaster recovery: **Canada East** (Quebec City). They are a region pair. |
 B3 : Someone deletes `rg-incident-analytics` | Everything inside it is deleted, including the database. This cannot be undone. |
 B4 : Payments and Mortgages need separate bills and admins | **Subscriptions**, because a subscription is where billing and admin access are separated. |
 B5 : "No resources outside Canada" across 40 subscriptions | **Azure Policy**, assigned at the **management group** level so it applies to every subscription below. |

### Hierarchy

```
Management group   → rules for many subscriptions (Azure Policy)
  Subscription      → billing + access boundary
    Resource group  → things that live and die together
      Resource      → VM, database, storage
```

## C. Naming

Resource group: **`rg-incident-analytics-dev`** (pattern `rg-<project>-<env>`)

## Interview answer: "Does Microsoft handle all security now that we use Azure SQL Database?"

> No, not all of it. Microsoft now handles the servers, OS patches and database updates. But our data and who can access it is still on us. For example, we'd still decide who gets read access to the incident table, keep the database off the public internet, and review access when someone changes teams.

## Sources
- Microsoft Learn, AZ-900: *Describe cloud concepts* and *Describe the core architectural components of Azure*
